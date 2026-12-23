"""Validating and storing simulated production events. Repeated events are safe."""
from pathlib import Path
from datetime import datetime
import json, sqlite3

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data"/"warehouse.db"

def connection(path=DB):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS readings(
      event_id TEXT PRIMARY KEY, event_ts TEXT NOT NULL, ingested_ts TEXT NOT NULL,
      plant TEXT NOT NULL, line TEXT NOT NULL, tonnes REAL NOT NULL,
      energy_kwh REAL NOT NULL, downtime_min REAL NOT NULL, schema_version INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS rejected_events(
      id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT, reason TEXT, ingested_ts TEXT)""")
    db.commit()
    return db

def validate(e):
    if not isinstance(e,dict): raise ValueError("Event must be a JSON object")
    for k in ("event_id","event_ts","plant","line","tonnes","energy_kwh","downtime_min","schema_version"):
        if k not in e:raise ValueError("missing "+k)
    if not all(isinstance(e[k],str) and e[k].strip() for k in ("event_id","event_ts","plant","line")):
        raise ValueError("blank identifier")
    try: dt=datetime.fromisoformat(e["event_ts"].replace("Z","+00:00"))
    except Exception as exc:raise ValueError("invalid event timestamp") from exc
    if dt.tzinfo is None:raise ValueError("event_ts must have timezone")
    if e["line"] not in ("Line-A","Line-B"):raise ValueError("unknown line")
    if type(e["schema_version"]) is not int or e["schema_version"]!=1:raise ValueError("unknown schema version")
    for k in ("tonnes","energy_kwh","downtime_min"):
        if type(e[k]) not in (int,float) or not (e[k] == e[k]) or not (abs(e[k])<1e12):raise ValueError("invalid number: "+k)
        if e[k]<0:raise ValueError("negative "+k)
    if e["downtime_min"]>60:raise ValueError("downtime over 60 minutes")
    return e

def ingest(db,e):
    ingested=datetime.now().astimezone().isoformat()
    try:
        e=validate(e)
    except ValueError as err:
        db.execute("INSERT INTO rejected_events(payload,reason,ingested_ts) VALUES(?,?,?)",
            (json.dumps(e,default=str),str(err),ingested));db.commit()
        return "rejected"
    cur=db.execute("""INSERT OR IGNORE INTO readings(event_id,event_ts,ingested_ts,plant,line,tonnes,energy_kwh,downtime_min,schema_version)
      VALUES(?,?,?,?,?,?,?,?,?)""",
      (e["event_id"],e["event_ts"],ingested,e["plant"],e["line"],e["tonnes"],e["energy_kwh"],e["downtime_min"],e["schema_version"]))
    db.commit()
    return "inserted" if cur.rowcount else "duplicate"
