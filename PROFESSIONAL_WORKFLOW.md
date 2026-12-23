# An analyst's first week

You have 30 minutes before a meeting. Your manager asks, **“Can I trust this number, and what should I do about it?”** Start by writing a decision in one sentence. Open the data after you know which decision it will inform.

These are fictional assignments for independent study. The examples draw on [public professional practices](SOURCES.md). The deadlines, sign-offs and figures below belong to the exercises. No access to an employer's private process is implied.

## Day 1 · Turn a request into an assignment

Choose either case for your first week. Keep a copy of the [working papers](WORKING_PAPERS.md). Write your answers there before checking the worked responses.

| Minute | Ask this | Why it changes the work |
|---|---|---|
| 0–3 | “What will you decide after seeing this?” | A pricing decision needs costs and volume. A sales tally alone cannot answer it. |
| 3–7 | “Which period, unit, version and comparison should I use?” | Original budget and latest forecast answer different questions. |
| 7–11 | “Which system is authoritative? Can we trace one row together?” | Find the owner, correction path and unique key. |
| 11–15 | “What would make you hold the report? Who can approve an exception?” | Agree release conditions while there is still time to resolve problems. |
| 15–18 | “Who needs the result, in what format and by when?” | Plan the review before the distribution deadline. |
| 18–20 | Read back your decision, scope, exclusions and next checkpoint. | Give the stakeholder a chance to correct your understanding. |

### Practice conversation · Finance

**Manager** — “Manufacturing is over budget. Find out why.”

**Analyst** — “Are we concerned about dollars spent or profit against plan? Costs can fall when volume falls.”

**Manager** — “Profit. Compare all three centers with the approved FY2025 budget. I can meet two owners this week.”

**Analyst** — “I'll reconcile the 12 months, rank the shortfalls and show the effect of sales, cost of goods and operating expenses. Can Accounting confirm the closed ledger and any late journals by Tuesday morning? I'll need quantities and product detail to investigate causes.”

**Your assignment FIN-01.** Produce a one-page recommendation for Thursday's review. Flag annual shortfalls of USD 10,000 or more. Give each discussion a specific question and bring a table that accounts for the entire change.

### Practice conversation · Cement

**Sales lead** — “East moved more tonnes. Should we repeat the offer?”

**Analyst** — “Can we agree on the decision measure? Did the promotion change realized price, delivery cost or customers' order timing?”

**Sales lead** — “Start with two complete weeks. Finance says our total is wrong.”

**Analyst** — “I'll reconcile the invoices first and separate changes in volume, mix, price and freight. Please send product costs and rebates. Until then I can estimate sales after freight and explain what would change the decision.”

**Your assignment COM-01.** Give the sales lead a corrected scorecard by 11:00 Monday. Produce a separate exception list for the shift lead. Do not mix plant hours into the invoice totals. Escalate unresolved figures at 10:30.

## Day 2 · Ask for data and prove you understood it

Use a small approved sample first. Request only fields required for the decision. Keep identifiable dealer and employee data out of personal repositories. Use the included synthetic generators for every public demonstration.

> **Subject — FY2025 close review, export request**
>
> Could you provide the closed monthly balances and frozen budget by profit center in USD, together with the version date, account mapping and a separate trial-balance total? Please confirm the sign convention, treatment of returns, allocations and any adjustments posted after close. I will return a reconciliation and exception list before Thursday’s review.

> **Subject — Dispatch comparison, 29 September to 12 October 2025**
>
> Could you confirm posted invoice totals by Cambodia business day, revision history, product, tonnes, list price, discounts, freight, rebates and applicable cost per tonne? Please identify voids, credit notes and the final posting cutoff. I only need anonymized identifiers. I will flag any difference before circulating the weekly summary.

**Pair exercise.** Explain one row to a colleague. Use the fields below to spot a common reporting mistake.

| Input | One row means | Independent check to request | What can go wrong |
|---|---|---|---|
| Group close | One month and profit center | Accountant's trial balance and approved budget | A missing month disappears in a join |
| Retail drill | One month, branch and category | Control totals by month, signed correction | Cents treated as dollars or total OPEX multiplied by units |
| Commercial | One accepted invoice at its latest revision | Posted dispatch register and cutoff | A replacement gets added to the original |
| Production | One hour for one plant and line | Scheduled hours and meter register | Average of ratios distorts the plant rate |

The exercises generate their own control data. In a live close, someone independent of your transformation should supply the control totals. If unavailable, record that limitation alongside the figure.

## Day 3 · Investigate before publishing

[GitLab's published data incident process](https://handbook.gitlab.com/handbook/enterprise-data/data-governance/incident-management/) is a useful example of assigning ownership through resolution. Practice with a discrepancy that looks small enough to ignore.

**09:00.** Sales has USD 382,406. Finance has USD 382,673. Each has 84 invoices. Do you publish? Write your response, then follow this investigation.

1. Pause the affected comparison. Capture report versions, filters, time zone, cutoff and the dollar difference. Ask which report the decision maker has already seen.
2. Compare daily regional totals, then product and invoice IDs. Check counts and amounts separately. Inspect versions before editing any row.
3. Trace `sale-0-Central-Bag` in [Cement notebook 02](chip-mong-cement-streaming-analytics/notebooks/02_commercial_review.ipynb). The second version adds three tonnes at USD 89. The difference is USD 267. Confirm the correction with the owner.
4. Rebuild the scorecard. Verify 84 latest invoices, USD 382,673 and a single distinct invalid test payload. Replay. Confirm the database, filtered export and management note reflect the same cut.
5. Tell recipients which version replaces the earlier one. Record confirmation and the prevention measure. A code fix alone does not tell you whether users are seeing corrected data.

**09:15 update to practice**

> Please hold the weekly sales comparison. Both extracts show 84 invoices, but net sales differ by USD 267. I am checking the Central dispatch revision with Sales Operations. I'll update you at 10:00 even if the source confirmation is still pending.

**10:00 update, if confirmed**

> The dispatch owner confirmed three additional tonnes at USD 89 on the Central Bag invoice. The corrected total is USD 382,673 across 84 invoices. Please use revision 2 of the report. Future checks will compare invoice amounts and pending revisions as well as counts.

**Finance alternative.** Open [Finance notebook 02](chip-mong-group-financial-analysis/notebooks/02_retail_drivers.ipynb). North Home has a missing October unit cost. Draft an issue with the key, affected amount, evidence needed and release status. Check FIN-041. Restore 839 cents per unit, then tie all 48 months to the provided controls. Reject a one-cent unauthorized ledger change. Preserve the original row.

## Day 4 · Explain a result to the person responsible

[GitLab's FP&A handbook](https://handbook.gitlab.com/handbook/finance/financial-planning-and-analysis/) illustrates the role of budget owners in discussing performance. Bring one question they can answer, rather than a long table without a decision.

### Finance review

| Your evidence | Question to ask | Evidence that could change your conclusion |
|---|---|---|
| Manufacturing profit missed by USD 78,109.24 | “Can we split the revenue shortfall between realized price and units?” | Invoice quantities, price adjustments and product mix |
| December COGS was USD 32,278.67 below plan | “Did cost fall enough for the lower level of sales?” | Standard cost by product, actual output and inventory movements |
| Distribution OPEX exceeded plan by USD 9,981.64 | “Which accounts moved? Is any of it a timing difference?” | Journal support, accrual reversals and service periods |

**Challenge.** The controller asks you to move a cost to another center to improve a result. Check the approved allocation rule, source document, account, cost center, internal order and effective date. Request a reviewed journal through Accounting if the original allocation is wrong. Keep the original export and document the approved adjustment.

**Mini case.** A shared delivery expense of USD 12,000 is split by verified shipment counts of 300, 500 and 200. Compute the allocation, name the approver and demonstrate what happens to company profit.

<details>
<summary>Worked answer</summary>

Total shipments = 1,000. Multiply the expense by 30%, 50% and 20% for USD 3,600, 6,000 and 2,400. The shares sum to USD 12,000. Replace the original unallocated expense in the management view exactly once. Company expense and profit stay unchanged. Ask the controller to approve the allocation basis and check account and center mappings. If long routes drive cost, compare tonne-kilometers before accepting shipment count as the basis.
</details>

### Sales review

**Director** — “East sold 81 more tonnes, so the offer worked.”

**Analyst** — “Volume improved. Lower prices and extra freight left USD 80 more before product cost. At just USD 1 of additional cost per extra tonne, that becomes a USD 1 decline under a constant-cost assumption. Can Finance confirm costs for Bag and Bulk before you renew the offer?”

**Follow-up.** Two weeks cannot isolate the effect of the discount. Plan the matched-dealer trial in Cement 02. Ask whether volume was borrowed from the next week or lost by nearby dealers. Set a review date and define the minimum contribution that matters before running a pilot.

## Day 5 · Reproduce the number outside Python

A reviewer should be able to arrive at the same figure from the exported rows. These exercises work in a spreadsheet, with optional Power BI practice. No paid BI tool is required.

1. Import `outputs/monthly_finance.csv` after running [Finance](chip-mong-group-financial-analysis/README.md). Keep month as text. Insert a PivotTable, place profit_center in Rows and sum operating_profit, operating_profit_budget and operating_profit_variance. Check the grand total against the controller brief.
2. In [Cement](chip-mong-cement-streaming-analytics/README.md), import `outputs/invoices.csv`. Filter East, dates 6–12 October inclusive. Sum sold_t and net_usd. Divide the totals and round only for display. Check 875 t, USD 63,854 and USD 72.98/t.
3. Cross-check with the dashboard. Change one filter at a time. Confirm that the download follows the chart and that the full management brief remains clearly labeled.
4. Optional Power BI exercise. Import the invoices as Invoices. Create a Calendar with one row per day and a one-to-many relationship to the day column converted to Date. Use region and product as slicers. Keep readings separate. See [Microsoft's model guidance](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema).

```dax
Net Sales = SUM(Invoices[net_usd])
Tonnes = SUM(Invoices[sold_t])
Realized USD per t = DIVIDE([Net Sales], [Tonnes])
After Freight = [Net Sales] - SUM(Invoices[freight_usd])
```

Create each measure separately. The four formulas are a practice specification. They have not been validated inside Power BI. Test the East week before styling a page.

## Day 6 · Present a recommendation and take questions

Prepare a 60-second briefing. Start with the decision. Give one comparison with units, state what is unknown and request one action with an owner and deadline. Attach your reconciliation separately.

**Model finance briefing**

> I recommend reviewing Manufacturing first. Group operating profit was USD 1.016 million, about USD 93,000 below budget. Manufacturing accounts for USD 78,109 of that gap. Lower revenue contributed USD 46,176 and the balance came from higher costs and expenses. The summaries do not separate volume from price. Could the controller bring the product-level reconciliation to Thursday's meeting?

**Model operations briefing**

> Four of 60 hourly readings merit review. Line-B used 64.17 kWh per tonne against 59.47 on Line-A. Differences in grade or stoppages could affect the comparison. Please have the shift lead check the four timestamps against the meter and maintenance records before handover.

**Practice questions**

- “Are you certain the discount caused growth?” Explain the missing comparison group and the potential for order timing to shift.
- “Why use Kafka here?” Explain replay and independent consumers. For a single weekly file, a scheduled import may meet the need with less operating work. Kafka is a learning choice here.
- “Have you done this in a job?” Describe your actual ERP support, POS reporting and stock checks. Call this a self-directed simulation. Mention only steps you can rerun yourself.

## Day 7 · Release, follow up and improve

[The AQuA Book](https://www.gov.uk/guidance/the-aqua-book) provides a broader perspective on assurance. Match the review effort to the consequences of an error. For practice, re-run from scratch, recalculate one figure independently and have another reader challenge your conclusion if available. If you worked alone, record self-review honestly.

| Before release | Evidence to keep |
|---|---|
| Scope and controls | Approved definitions, cutoff, counts, reconciled amounts, unresolved exceptions |
| Repeatability | Input version, code revision, run command and test result |
| Challenge | A worked calculation, alternative explanation and reviewer comment |
| Decision | Owner, due date, action and condition for changing it |
| Follow-up | Corrected outputs, distribution list, confirmation and actual outcome when available |

**Final assessment, 10 points.** Award two points each for a clear decision, reliable inputs, correct calculations, defensible interpretation and actionable handover. Award one for partial evidence. If totals fail to reconcile, keep your report on hold regardless of score. Repeat the other case with the answers hidden.

[Start the first notebook](chip-mong-group-financial-analysis/notebooks/01_financial_analysis_end_to_end.ipynb) · [Open the working papers](WORKING_PAPERS.md) · [Read the original sources](SOURCES.md)
