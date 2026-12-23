"""Shared business definitions for the local brief and dashboard."""

import pandas as pd
from storage import ROOT, connection


def operations(df):
    x = df.copy()
    x["rate"] = x.energy_kwh / x.tonnes.where(x.tonnes > 0)
    x["flag"] = x.rate.gt(80) | x.tonnes.eq(0)
    g = x.groupby("line").agg(
        hours=("event_id", "size"),
        tonnes=("tonnes", "sum"),
        kwh=("energy_kwh", "sum"),
        down_min=("downtime_min", "sum"),
        flags=("flag", "sum"),
    )
    g["kwh_per_t"] = g.kwh / g.tonnes.where(g.tonnes > 0)
    g["available_pct"] = 100 * (1 - g.down_min / (60 * g.hours))
    return g, x.loc[x.flag].sort_values("event_ts")


def commercial(sales):
    s = sales.copy()
    dates = pd.to_datetime(s.day)
    s["week"] = (dates - pd.to_timedelta(dates.dt.dayofweek, unit="D")).dt.strftime(
        "%Y-%m-%d"
    )
    g = s.groupby(["region", "week"]).agg(
        tonnes=("sold_t", "sum"),
        sales=("net_usd", "sum"),
        freight=("freight_usd", "sum"),
        days=("day", "nunique"),
    )
    g["net_per_t"] = g.sales / g.tonnes
    g["after_freight"] = g.sales - g.freight
    return g


def snapshot(db):
    with db:
        db.execute("BEGIN")
        readings = pd.read_sql("SELECT * FROM readings ORDER BY event_ts,line", db)
        sales = pd.read_sql("SELECT * FROM commercial ORDER BY event_ts,event_id", db)
        rejects = db.execute("SELECT COUNT(*) FROM rejected_events").fetchone()[0]
    return readings, sales, rejects


def brief(readings, sales, rejects):
    parts = [
        "# Management update · simulation only",
        f"Current snapshot has {len(readings)} line hours and {len(sales)} invoices. Distinct rejected payloads across the database = {rejects}.",
    ]
    if len(sales):
        parts.append(
            f"Sales dates {sales.day.min()} to {sales.day.max()} (Cambodia). Net sales USD {sales.net_usd.sum():,.2f}."
        )
        counts = sales.groupby(["day", "region", "product"]).size()
        ready = (
            len(counts) == 84
            and counts.eq(1).all()
            and sales.day.min() == "2025-09-29"
            and sales.day.max() == "2025-10-12"
            and len(
                sales[sales.event_id.eq("sale-0-Central-Bag") & sales.revision.ge(2)]
            )
            == 1
        )
        if ready:
            east = commercial(sales).loc["East"]
            a, b = east.iloc[0], east.iloc[1]
            parts.append(
                f"**East, second week versus first** — {b.tonnes - a.tonnes:+,.0f} t, realized price USD {b.net_per_t - a.net_per_t:+.2f}/t and sales USD {b.sales - a.sales:+,.2f}. After freight the change was USD {b.after_freight - a.after_freight:+,.2f}."
            )
            parts.append(
                "**Sales lead** — Request product costs and compare similar dealers before renewing discounts. Sales after freight still exclude manufacturing cost. Review with Finance on Monday."
            )
        else:
            parts.append(
                "**Hold the week comparison.** Verify expected region/product days and correction receipt with Sales Operations."
            )
    if len(readings):
        g, alerts = operations(readings)
        valid = g.kwh_per_t.dropna()
        parts.append(
            f"**Production** — {readings.tonnes.sum():,.2f} t with {len(alerts)} hourly flags (over 80 kWh/t or zero output)."
        )
        if len(valid):
            parts.append(
                f"Highest observed intensity was {valid.idxmax()} at {valid.max():.2f} kWh/t."
            )
        else:
            parts.append("Intensity unavailable because output is zero.")
        if len(alerts):
            parts.append(
                "**Shift lead** — Check meter intervals, product grade and stoppage logs before the next shift. These are screening flags only."
            )
    if rejects:
        parts.append(
            "**Data owner** — Review quarantine before release. The negative test invoice should stay excluded."
        )
    parts.append(
        "Provisional until business owners reconcile the extracts. Sales and production cover different time windows and have different units of observation."
    )
    return "\n\n".join(parts) + "\n"


def generate_report(db=None, out=ROOT / "outputs"):
    own = db is None
    if own:
        db = connection()
    try:
        r, s, n = snapshot(db)
    finally:
        if own:
            db.close()
    out.mkdir(exist_ok=True, parents=True)
    g, alerts = operations(r)
    g.round(3).to_csv(out / "line_kpis.csv")
    alerts.to_csv(out / "investigate_events.csv", index=False)
    commercial(s).round(3).to_csv(out / "sales_by_week.csv")
    s.to_csv(out / "invoices.csv", index=False)
    memo = brief(r, s, n)
    (out / "manager_brief.md").write_text(memo)
    return memo


if __name__ == "__main__":
    print(generate_report())
