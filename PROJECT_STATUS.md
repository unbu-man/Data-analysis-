# Verification and boundaries

| Area | Evidence |
|---|---|
| Notebook walkthroughs | Four notebooks, 106 cells. Executed the Python cells in order in a fresh process per notebook with a noninteractive plotting backend. Validated notebook format and saved results and charts. |
| Automated checks | 26 pytest tests passed in Python 3.12. Includes bad joins, missing months, changed GL balances, future-data leakage, replays, stale revisions, local dates, zero output, database failures and a dashboard filter check. |
| Live transport | Ran a local Apache Kafka 3.9.1 broker in KRaft mode, two topics, a producer and two consumer groups. The 147-message batch and replay left 60 readings, 84 invoices, 145 accepted versions and one distinct quarantined payload. |
| Dashboard | Streamlit AppTest checked empty state, all-region sales and East week two. It did not check browser rendering or timed refresh behavior. |
| Limits | The Docker Compose wrapper, an interactive Jupyter kernel, macOS hardware and optional Power BI work were not tested in this environment. The broker test used the Apache distribution directly. |
| Data | All scenarios use deterministic, invented data. No company system, real sales, internal approvals or live market data were used. |

See the [setup](README.md), [Kafka reproduction steps](chip-mong-cement-streaming-analytics/README.md), [finance tests](chip-mong-group-financial-analysis/tests/test_finance.py) and [pipeline tests](chip-mong-cement-streaming-analytics/tests/test_pipeline.py). Results in the examples folders are saved snapshots. Recreate them with the provided commands after any change.
