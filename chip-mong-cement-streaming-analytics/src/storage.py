"""Both Kafka and offline replay use the same durable sink. Use a local file per run."""

import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.getenv("DEMO_DB", ROOT / "data" / "stream_v2.db"))
PROD = "cement.production.v1"
SALES = "cement.sales.v1"
BASE = ["event_id", "event_ts", "schema_version", "revision"]
FIELDS = {
    PROD: ["plant", "line", "tonnes", "energy_kwh", "downtime_min"],
    SALES: [
        "region",
        "product",
        "sold_t",
        "list_cents",
        "discount_cents",
        "freight_cents",
    ],
}


def connection(path=DB):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(path, timeout=10)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS readings(
    event_id TEXT PRIMARY KEY,event_ts TEXT, schema_version INTEGER, revision INTEGER,
    plant TEXT,line TEXT,tonnes REAL,energy_kwh REAL,downtime_min REAL,ingested_ts TEXT,
    UNIQUE(plant,line,event_ts));
    CREATE TABLE IF NOT EXISTS sales(
    event_id TEXT PRIMARY KEY,event_ts TEXT,schema_version INTEGER,revision INTEGER,
    region TEXT,product TEXT,sold_t INTEGER,list_cents INTEGER,discount_cents INTEGER,
    freight_cents INTEGER,ingested_ts TEXT);
    CREATE TABLE IF NOT EXISTS rejected_events(
    id TEXT PRIMARY KEY,payload TEXT,reason TEXT,ingested_ts TEXT);
    CREATE TABLE IF NOT EXISTS history(
    topic TEXT,event_id TEXT,revision INTEGER,payload TEXT,received TEXT,
    PRIMARY KEY(topic,event_id,revision));
    CREATE VIEW IF NOT EXISTS commercial AS
    SELECT *, date(event_ts,'+7 hours') as day,
    sold_t*(list_cents-discount_cents)/100.0 AS net_usd,
    sold_t*freight_cents/100.0 AS freight_usd FROM sales;
    """)
    return db


def validate(event, topic=PROD):
    if not isinstance(event, dict):
        raise ValueError("Expected an object")
    e = dict(event)
    e.setdefault("revision", 1)
    if topic not in FIELDS or set(e) != set(BASE + FIELDS[topic]):
        raise ValueError("Unexpected schema fields")
    if type(e["schema_version"]) != int or e["schema_version"] != 1:
        raise ValueError("Unknown version")
    if type(e["revision"]) != int or not 1 <= e["revision"] <= 10**6:
        raise ValueError("Invalid revision")
    if not isinstance(e["event_id"], str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", e["event_id"]
    ):
        raise ValueError("Invalid ID")
    if not isinstance(e["event_ts"], str):
        raise ValueError("Invalid timestamp")
    dt = datetime.fromisoformat(e["event_ts"].replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Missing timezone")
    dt = dt.astimezone(timezone.utc)
    e["event_ts"] = dt.isoformat()
    if topic == PROD:
        if e["line"] not in ("Line-A", "Line-B") or e["plant"] != "Demo-Plant-1":
            raise ValueError("Unknown plant or line")
        if dt.minute or dt.second or dt.microsecond:
            raise ValueError("Expected hourly boundary")
        for k in FIELDS[PROD][2:]:
            if type(e[k]) not in (int, float) or not 0 <= e[k] < 1e9:
                raise ValueError("Invalid " + k)
            e[k] = float(e[k])
        if e["downtime_min"] > 60 or (e["downtime_min"] == 60 and e["tonnes"] > 0):
            raise ValueError("Inconsistent downtime")
    else:
        if e["region"] not in ("Central", "East", "West") or e["product"] not in (
            "Bag",
            "Bulk",
        ):
            raise ValueError("Unknown sales category")
        for k in FIELDS[SALES][2:]:
            if type(e[k]) != int or not 0 <= e[k] < 10**6:
                raise ValueError("Invalid " + k)
        if not e["sold_t"] or e["list_cents"] <= e["discount_cents"]:
            raise ValueError("Check price and quantity")
    return e


def ingest(db, event, topic=PROD):
    now = datetime.now(timezone.utc).isoformat()
    raw = (
        event
        if isinstance(event, bytes)
        else json.dumps(event, sort_keys=True).encode()
    )
    table = "readings" if topic == PROD else "sales"
    try:
        e = validate(json.loads(raw), topic)
        key = (topic, e["event_id"], e["revision"])
        payload = json.dumps(e, sort_keys=True)
        with db:
            db.execute("BEGIN IMMEDIATE")
            known = db.execute(
                "SELECT payload FROM history WHERE topic=? AND event_id=? AND revision=?",
                key,
            ).fetchone()
            if known:
                if known[0] != payload:
                    raise ValueError("Conflicting revision")
                return "duplicate"
            previous = db.execute(
                f"SELECT revision FROM {table} WHERE event_id=?", (e["event_id"],)
            ).fetchone()
            db.execute("INSERT INTO history VALUES (?,?,?,?,?)", (*key, payload, now))
            if previous and previous[0] > e["revision"]:
                return "stale"
            cols = BASE + FIELDS[topic] + ["ingested_ts"]
            values = [e[k] for k in cols[:-1]] + [now]
            updates = ",".join(f"{k}=excluded.{k}" for k in cols[1:])
            db.execute(
                f"""INSERT INTO {table} ({",".join(cols)}) VALUES ({",".join("?" for k in cols)})
                         ON CONFLICT(event_id) DO UPDATE SET {updates}
                         WHERE excluded.revision>{table}.revision""",
                values,
            )
            return "corrected" if previous else "inserted"
    except (ValueError, OverflowError, sqlite3.IntegrityError) as exc:
        ident = hashlib.sha256(topic.encode() + b"|" + raw).hexdigest()
        with db:
            db.execute(
                "INSERT OR IGNORE INTO rejected_events VALUES (?,?,?,?)",
                (ident, raw.decode(errors="replace"), str(exc), now),
            )
        return "rejected"
