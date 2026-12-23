# Event contract (synthetic, schema version 1)

| Field | Type | Rule |
|---|---|---|
| event_id | string | non-empty unique event identifier, stable on retries |
| event_ts | ISO 8601 UTC string | parseable time; event time, not receipt time |
| plant | string | non-empty simulated plant identifier |
| line | string | Line-A or Line-B |
| tonnes | number | >= 0 (0 allowed during stopped lines) |
| energy_kwh | number | >= 0 |
| downtime_min | number | 0 to 60 per hourly reading |
| schema_version | integer | exactly 1 |

One record = **one hourly production reading for one line**. Do not join this to sales invoices as if grains matched; aggregate and align event time and master data.

**Kafka:** topic `cement.production.v1`, message key `event_id` for easy tracing. For strict per-line order, production systems might instead key by plant/line; this demo uses the unique ID and does not require partition ordering.

**DLQ:** invalid events stored in SQLite `rejected_events` with reason; production design should use a dedicated Kafka dead-letter topic and operational review.

**Delivery:** consumer at-least-once and idempotent SQL sink via event_id. Commit offsets **after** successful insert. Duplicates are safe to replay.
