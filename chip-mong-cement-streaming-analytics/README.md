# Cement · Sales review and streaming analytics

**Decision** — Should Sales repeat a discount, and which hourly readings should Operations investigate? These are independent questions with different time periods. The data is fictional.

[Meeting brief](docs/01_kickoff_and_requirements.md) · [Data contract](docs/02_event_contract.md) · [Hourly notebook](notebooks/01_cement_analytics_end_to_end.ipynb) · [Commercial notebook](notebooks/02_commercial_review.ipynb) · [Worked report](examples/manager_brief.md)

## 1 · Run without a broker first

After [installing the environment](../README.md), run these commands from the repository root. Each notebook uses a separate in-memory database. These commands create a persistent database for the dashboard.

```bash
cd chip-mong-cement-streaming-analytics
python src/offline_demo.py
python src/report.py
python -m pytest -q
python -m streamlit run src/dashboard.py
```

Open the local address Streamlit prints. Select East and week 2025-10-06. Check **875 t, USD 63,854 and USD 72.98/t**. Download the filtered rows and sum net_usd. Select one production line and inspect the flagged hours. The management note always covers the full snapshot. Stop Streamlit with Ctrl+C.

The default database is `data/stream_v2.db`. Replaying the same feed preserves totals. Set `DEMO_DB` to an unused path to practice from a clean database. The offline path exercises the same validations and SQL but bypasses Kafka transport.

## 2 · Understand the path

- [Producer](src/producer.py) creates two kinds of event and sends JSON bytes keyed by event ID.
- Kafka retains records in two topics. The consumer tracks each partition separately.
- [Consumer](src/consumer.py) saves one event through [storage](src/storage.py) and commits its next offset only after persistence. Invalid input goes to quarantine. An unexpected database failure stops the acknowledgement.
- [Report](src/report.py) and [dashboard](src/dashboard.py) share metric definitions. The dashboard refreshes every five seconds during an active session. A refresh does not guarantee the source has sent its latest data.
- The analyst checks completeness, pending corrections and the exception list, then submits the [management update](examples/manager_brief.md) for review. The program does not send messages.

## 3 · Run Apache Kafka locally

Use Docker with the Compose plugin for the supplied single-node lab, or use a local Apache Kafka 3.9.1 broker listening on 127.0.0.1 port 9092. Skip the Docker commands if you already run your own local training broker. Use a clean lab broker and two empty topics for the exact first-run counts. Keep this plaintext teaching service on localhost.

**Terminal A** · From the cement folder with the environment activated, start the broker and create the topics. Wait for health before continuing.

```bash
docker compose up -d --wait
python src/topics.py
export DEMO_DB="$PWD/data/kafka-practice.db"
python src/consumer.py --group first-lab
```

Leave this consumer running. It waits for new messages. The consumer group identifies a saved reading position.

**Terminal B** · In a new Terminal, begin in the repository root. Use the same database path as Terminal A.

```bash
source .venv/bin/activate
cd chip-mong-cement-streaming-analytics
export DEMO_DB="$PWD/data/kafka-practice.db"
python -m streamlit run src/dashboard.py
```

**Terminal C** · Begin in the repository root. Send events slowly to watch the dashboard change.

```bash
source .venv/bin/activate
cd chip-mong-cement-streaming-analytics
export DEMO_DB="$PWD/data/kafka-practice.db"
python src/producer.py --delay 0.15
```

Wait for the producer to acknowledge 147 messages and the dashboard to show 60 line hours, 84 invoices and one distinct rejected payload. Check that the revision has posted and the total is USD 382,673. Stop Terminal A with Ctrl+C to see its counters. For a bounded consumer you can instead run `python src/consumer.py --group first-lab --limit 147` after producing on a fresh group. This version times out on an idle feed.

## 4 · Prove replay safety

In Terminal C, with the same database and one original batch still retained on the broker, run the following. Use a fresh group name each time you want to start at the earliest retained offset.

```bash
python src/report.py
python src/consumer.py --group audit-replay-01 --limit 147
python src/report.py
```

| Observation | First batch | Same bytes again |
|---|---:|---:|
| Inserted current rows | 144 | 0 |
| Duplicate messages | 1 | 146 |
| Corrected current rows | 1 | 0 |
| Rejected deliveries | 1 | 1 |
| Distinct quarantined payloads in database | 1 | 1 |
| Latest net sales USD | 382,673 | 382,673 |

Compare [weekly sales](examples/sales_by_week.csv) and [line KPIs](examples/line_kpis.csv) against `outputs`. Also inspect `invoices.csv`, `investigate_events.csv` and `manager_brief.md` generated there. If totals differ, capture the group, database path, topic history and filters before rerunning. Do not reset a real consumer group for a classroom exercise.

Stop the dashboard with Ctrl+C. If you started the disposable Compose broker, `docker compose stop` stops it. For another practice run send one new batch with a new database and use the original group after it has consumed its previous batch. A fresh group will read retained history, so its message count can exceed 147.

## 5 · Diagnose common issues

| Symptom | First check |
|---|---|
| No broker connection | Check `docker compose ps` and `docker compose logs kafka`. Confirm 9092 is free and Kafka is ready. |
| Consumer is idle | Has this group already committed the last offset? Use an unused group for replay, or send a new batch. |
| Dashboard empty | Confirm every Terminal uses the same absolute DEMO_DB and that the consumer is running. |
| All duplicates | The database has already seen these IDs. Check the totals before assuming failure. |
| Week comparison held | Confirm the full business-day grid and the corrected Central invoice. Review the quarantine. |
| Memory pressure | Stop the broker and use the offline path. The notebooks need no background services. |

This is a learning system. It uses a single broker, a local SQLite sink, a fixed practice calendar, one-message acknowledgements and a finite synthetic producer. A production design needs access controls, encryption, replication, monitoring, backup, retention, an agreed schema change process and measured capacity.
