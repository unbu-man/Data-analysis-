"""Manager-ready operational summary; anomalies are hypotheses only."""
from pathlib import Path
import pandas as pd
from storage import connection, ROOT

def generate_report(db=None):
    own=db is None
    if own:db=connection()
    df=pd.read_sql_query("SELECT * FROM readings",db)
    rejected=db.execute("SELECT COUNT(*) FROM rejected_events").fetchone()[0]
    if df.empty:
        if own:db.close()
        return "No readings yet. Run offline_demo.py or the Kafka producer + consumer."
    df["energy_per_tonne"]=df.energy_kwh/df.tonnes.where(df.tonnes>0)
    summary=df.groupby("line",as_index=False).agg(events=("event_id","count"),tonnes=("tonnes","sum"),
      energy_kwh=("energy_kwh","sum"),downtime_min=("downtime_min","sum"))
    summary["kwh_per_tonne"]=summary.energy_kwh/summary.tonnes.where(summary.tonnes>0)
    # Hypothetical screening rule, not company operational standard.
    alerts=df.loc[df.energy_per_tonne>80,["event_id","event_ts","line","energy_per_tonne"]]
    out=ROOT/"outputs";out.mkdir(parents=True,exist_ok=True)
    summary.to_csv(out/"line_kpis.csv",index=False)
    alerts.to_csv(out/"investigate_events.csv",index=False)
    worst=summary.loc[summary.kwh_per_tonne.idxmax()]
    memo=(f"# Morning operations brief — SYNTHETIC\n\n"
      f"Total production: {summary.tonnes.sum():,.1f} tonnes across {len(df)} unique hourly readings.\n\n"
      f"Highest energy intensity: {worst.line} ({worst.kwh_per_tonne:.1f} kWh/tonne).\n\n"
      f"Screening alerts (>80 kWh/tonne): {len(alerts)}; rejected events recorded: {rejected}.\n\n"
      "**Recommendation:** Maintenance and energy teams should verify high-intensity readings against calibrated meters, product mix, operating load and downtime logs. **Do not assert causation from this sample.**\n\n"
      "**Owner:** Operations Director; **follow-up:** compare line-specific historical baselines and review data-quality exceptions.\n\n"
      "**Caution:** Fabricated readings and demonstration thresholds, not company standards or verified incidents.\n")
    (out/"manager_brief.md").write_text(memo,encoding="utf-8")
    if own:db.close()
    return memo
if __name__=="__main__":print(generate_report())
