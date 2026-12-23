"""Run: streamlit run src/dashboard.py"""
import streamlit as st
import pandas as pd
from storage import connection
from report import generate_report

st.set_page_config(page_title="Synthetic Cement Operations",layout="wide")
st.title("Cement operations — training dashboard")
st.caption("Synthetic data only. Not Chip Mong Cement operational information.")
db=connection()
df=pd.read_sql_query("SELECT * FROM readings",db)
if df.empty:
    st.info("First run python src/offline_demo.py or start the Kafka producer and consumer.")
else:
    lines=sorted(df["line"].unique())
    selected=st.multiselect("Production lines",lines,default=lines)
    view=df[df.line.isin(selected)].copy()
    total_tons=view.tonnes.sum();total_energy=view.energy_kwh.sum()
    a,b,c=st.columns(3)
    a.metric("Output (tonnes)",f"{total_tons:,.1f}")
    b.metric("Energy intensity (kWh/tonne)",f"{total_energy/total_tons:.1f}" if total_tons else "N/A")
    c.metric("Downtime (minutes)",f"{view.downtime_min.sum():,.0f}")
    st.subheader("Energy intensity by line")
    by_line=view.groupby("line")[["tonnes","energy_kwh"]].sum()
    by_line["kwh_per_tonne"]=by_line.energy_kwh/by_line.tonnes.where(by_line.tonnes>0)
    st.bar_chart(by_line["kwh_per_tonne"])
    view["energy_per_tonne"]=view.energy_kwh/view.tonnes.where(view.tonnes>0)
    st.subheader("Events to investigate — demonstration threshold >80 kWh/tonne")
    st.dataframe(view.loc[view.energy_per_tonne>80,["event_id","event_ts","line","energy_per_tonne"]])
    st.subheader("Manager recommendation")
    st.markdown(generate_report(db))
db.close()
