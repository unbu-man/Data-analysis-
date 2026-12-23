# Kickoff meeting — Cement Analytics (SIMULATION)

**Participants:** Operations Director, Production, Maintenance, Energy, IT/Data, Analyst.

**Director:** "We receive machine and dispatch readings from multiple systems. I need trustworthy hourly production KPIs, early exceptions, and a morning explanation — not just a chart."

## Interview the users
1. What operational decision will change based on this dashboard?
2. What exactly is a "tonne": good output, gross output, dispatched tonnes?
3. Which time zone, shift boundaries and definitions of downtime/availability?
4. Who owns sensors, ERP sales, MES/SCADA and production logs?
5. How frequently do events arrive? How late can events arrive? How to replay?
6. What constitutes an abnormal energy rate? Do we need a baseline by product/line?
7. Which errors must stop the pipeline? Who responds to quality alerts?
8. Who will confirm root causes and approve escalation to managers?

## Simulated acceptance tests
- Schema rejects invalid identifiers, timestamps, negative tonnes, impossible energy.
- Duplicate event IDs leave KPI totals unchanged.
- Every event is stored with event time and ingestion time.
- Summary is grouped by line with tonnes, kWh/tonne, downtime and exception counts.
- Flags are described as **investigation triggers**, not known failures.
- One daily memo includes evidence, owner and priority.

## Operational handover
Data owner: IT / operational systems; metric owner: operations; incident owner: maintenance; business decision: director. For real systems, agree a formal security/access and data retention plan.

**These are hypothetical meeting notes, not actual Chip Mong requirements.**
