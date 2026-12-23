# First meeting — Finance Analytics (SIMULATION)

**Participants:** Finance Manager, GL Accountant, FP&A, Sales Operations, Analyst.

**Manager's question:** "Which profit centers missed budget, what drove the difference, and what should we do before next month's management meeting?"

## What to ask before requesting data
- Which month is officially closed? Which budget version is approved?
- What is the grain: transactions, GL postings or monthly management totals?
- Which GL codes represent sales, COGS, and OPEX? How are refunds and discounts recorded?
- What counts as a profit center and cost center? Does a cost allocation need approval?
- How will we reconcile extracts to the trial balance? Who signs off?
- What threshold is material? What decisions will management make?
- Do costs include VAT, depreciation, overhead, transfer pricing? Are units all USD?
- Can extracts be anonymized, stored and used by this project? (This portfolio uses only synthetic data.)

## Acceptance criteria
1. No duplicate `month + profit_center` keys in the cleaned source.
2. Unexpected missing or negative values are flagged for manual investigation.
3. Total revenue and expenses reconcile from source to final P&L.
4. Profit and expense favorability definitions are explicit.
5. Forecast scores use future holdout dates, not random rows.
6. Boss receives one page: findings, evidence, recommendation, owner, risk.

## Stakeholder checkpoints
- Day 1 requirements approval; Day 2 data and mapping review; Day 3 data-quality sign-off; Day 4 analysis and variance workshop; Day 5 budget forecast; Day 6 manager presentation; Day 7 corrections and handover.

**Not a record of an actual Chip Mong meeting.**
