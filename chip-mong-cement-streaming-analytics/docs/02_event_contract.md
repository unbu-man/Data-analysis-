# Practice event contract · version 1

**Shared envelope** — JSON object with `event_id` (1–80 characters, first alphanumeric, then letters, numbers, underscore or hyphen), timezone-aware ISO `event_ts`, integer `schema_version` of 1 and integer `revision` between 1 and 1,000,000. Missing revision defaults to 1. Kafka keys are the event IDs. Unknown fields are rejected. Timestamps normalize to UTC. Ingestion time records local processing in UTC.

## cement.production.v1

One reading per plant, line and hourly boundary. Demo-Plant-1 has Line-A and Line-B. Numeric values are nonnegative. Downtime lies between 0 and 60 minutes. An hour with 60 minutes down cannot have positive output.

```json
{"event_id":"demo-00000","event_ts":"2025-10-01T00:00:00+00:00","schema_version":1,"plant":"Demo-Plant-1","line":"Line-A","tonnes":68.98,"energy_kwh":6924.18,"downtime_min":5}
```

Energy intensity is total kWh divided by total good tonnes. Report zero output as missing intensity and flag it. The 80 kWh/t rule is only a practice screen. Availability assumes 60 scheduled minutes per observed hour. Missing observations require a separate calendar check.

## cement.sales.v1

One version of one invoice. Regions are Central, East and West. Products are Bag and Bulk. Integer sold_t must be positive. List, discount and freight are nonnegative integer US cents per tonne. List must exceed discount. Credit notes are outside the contract.

```json
{"event_id":"illustrative-1","schema_version":1,"revision":1,"event_ts":"2025-10-06T03:00:00Z","region":"East","product":"Bag","sold_t":45,"list_cents":9100,"discount_cents":900,"freight_cents":600}
```

For the illustrative record, net sales are 45 × (91 − 9) = USD 3,690. Freight is USD 270, leaving USD 3,420 before manufacturing and other costs. Cambodia business date uses UTC+7. Weeks start on Monday.

## Recovery rules

| Arrival | Result |
|---|---|
| First valid version | Store history and current record together. |
| Identical normalized event, same topic, ID and revision | Duplicate. Preserve totals. |
| Changed payload with a previously seen revision | Quarantine the conflict. |
| Higher revision | Preserve history and replace current values. |
| Previously unseen lower revision | Retain as stale history without changing current totals. |
| Bad bytes, invalid values or duplicate plant-line-hour under another ID | Preserve a quarantine record keyed by topic and raw bytes. Different encodings may count separately. |
| Database or offset failure | Stop processing. Restart and verify the affected partition. Repeated accepted records are safe to process again. |

This is at-least-once delivery with duplicate-safe writes. Kafka offsets and SQLite commits are separate operations. There is no end-to-end exactly-once guarantee. A valid sender could still provide an incorrect business value. Business owners must verify the report before action.
