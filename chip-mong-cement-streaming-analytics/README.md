# Project 2 — Real-Time Cement Operations Analytics (Kafka)

**Independent simulated manufacturing example, not Chip Mong Cement internal data.**

## First business question
A hypothetical operations director wants to know: "Which production line has a rising energy cost per tonne, which sensors or dispatch events need investigation, and what action should my team take today?"

## Architecture
```text
Simulated production system (src/producer.py)
           | JSON events; event_id, event_ts, plant, line, tons, energy_kwh, downtime_min
           v
      Kafka / Redpanda topic 'cement.production.v1'
           |
           v
      Python consumer (src/consumer.py)
           | schema validation + duplicate event_id protection + rejected event log
           v
      SQLite warehouse (data/warehouse.db)
           | SQL group-by KPIs
           +------> Streamlit boss dashboard (src/dashboard.py)
           +------> scheduled manager summary (src/report.py)
```

**Why Kafka?** It buffers events across systems and lets independent producers and consumers work without direct coupling. It does **not** replace schema validation, durable storage, idempotency or management review.

## Workflow from zero
1. [Kickoff / requirements](docs/01_kickoff_and_requirements.md): business KPI definitions, data ownership, latency and escalation.
2. [Event contract](docs/02_event_contract.md): schema, keys, event time, timestamps, consumer responsibilities, failure paths.
3. **Offline learning first:** run the notebook; it generates and loads deterministic synthetic events with no Kafka installation.
4. **Streaming deployment:** run Redpanda, send the same schema to Kafka, consume it into SQLite.
5. SQL KPIs: tonnes, energy per tonne, downtime, availability and shift/line trends.
6. Flag outliers; verify sensor and process context before reporting operational causes.
7. Boss-facing report: evidence, recommendations, operations owner and data limitation.

## Quick start offline — no Kafka
```bash
cd chip-mong-cement-streaming-analytics
python -m pip install -r requirements.txt
python src/offline_demo.py
python src/report.py
streamlit run src/dashboard.py
jupyter lab notebooks/01_cement_analytics_end_to_end.ipynb
```

## Kafka demo with Docker
```bash
docker compose up -d
python src/consumer.py
# In another terminal:
python src/producer.py --count 60
# Then:
python src/report.py
streamlit run src/dashboard.py
```
The broker is a local Redpanda container using Kafka protocol on `localhost:9092`. **Use only synthetic data.** The consumer is long-running, so stop it with Ctrl+C.

## Resilience / ethics
- Duplicate `event_id` entries do **not** double-count (`PRIMARY KEY`, `INSERT OR IGNORE`).
- Invalid events go to `rejected_events` with reasons.
- Kafka offsets are committed only after successful database ingest (at-least-once delivery + idempotent sink). A real deployment would add dead-letter topics, managed schemas, monitoring, security/TLS, retention policies, backups and access controls.
- This local design is educational and is **not** a production-grade industrial monitoring/SCADA replacement.

## Notebook style
Built using [your EDA TP style](https://github.com/unbu-man/domain-knowledge-ams/blob/main/TP_STYLE.md) and [data engineering portfolio checklist](https://github.com/unbu-man/Roadmap/blob/main/paths/engineering.md).
