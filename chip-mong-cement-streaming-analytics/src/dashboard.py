"""Refresh a consistent database snapshot every five seconds."""

import pandas as pd
import streamlit as st
from report import brief, commercial, operations, snapshot
from storage import connection

st.set_page_config(page_title="Cement | Commercial review", layout="wide")
st.title("Cement • weekly commercial review")
st.caption(
    "Training data only   /   Cambodia sales dates   /   Updates every 5 seconds"
)


@st.fragment(run_every=5)
def refresh():
    db = connection()
    try:
        r, s, n = snapshot(db)
    finally:
        db.close()
    if r.empty and s.empty:
        st.info("Waiting for data. Run the offline demo or the Kafka consumer.")
        return
    if len(s):
        st.subheader("Sales performance")
        region = st.selectbox("Region", ["All", "Central", "East", "West"])
        week = st.selectbox("Week starting Monday", ["All", "2025-09-29", "2025-10-06"])
        view = s.copy() if region == "All" else s[s.region == region].copy()
        if week != "All":
            d = pd.to_datetime(view.day) - pd.Timestamp(week)
            view = view[d.dt.days.between(0, 6)]
        if len(view):
            a, b, c = st.columns(3)
            a.metric("Sold", f"{view.sold_t.sum():,} t")
            b.metric("Net sales", f"USD {view.net_usd.sum():,.0f}")
            c.metric(
                "Realized price", f"USD {view.net_usd.sum() / view.sold_t.sum():.2f}/t"
            )
            st.line_chart(
                view.pivot_table(
                    index="day", columns="region", values="net_usd", aggfunc="sum"
                ),
                y_label="USD",
            )
            st.dataframe(commercial(view).round(2))
            st.download_button(
                "Download filtered invoices", view.to_csv(index=False), "invoices.csv"
            )
        else:
            st.info("No invoices for these filters.")
    if len(r):
        st.subheader("Production • separate hourly readings in UTC")
        lines = st.multiselect(
            "Lines", ["Line-A", "Line-B"], default=["Line-A", "Line-B"]
        )
        data = r[r.line.isin(lines)]
        if len(data):
            g, flags = operations(data)
            st.dataframe(g.round(2))
            st.line_chart(
                data.assign(
                    rate=data.energy_kwh / data.tonnes.where(data.tonnes > 0)
                ).pivot(index="event_ts", columns="line", values="rate"),
                y_label="kWh/t",
            )
            st.write("Review hours above 80 kWh/t or with no output")
            st.dataframe(flags[["event_id", "line", "event_ts", "tonnes", "rate"]])
        else:
            st.info("Select a line with observations.")
    st.divider()
    st.caption(
        "Full brief • all regions, weeks and lines, independent of the chart filters"
    )
    memo = brief(r, s, n)
    st.markdown(memo)
    st.download_button("Save management brief", memo, "manager_brief.md")


refresh()
