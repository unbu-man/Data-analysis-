# Finance · From month-end close to a management decision

**First question** — Which profit centers deserve the manager's attention, and what evidence do we need before changing prices or spending?

Read the [meeting brief](docs/01_kickoff_and_requirements.md) and [professional workflow](../PROFESSIONAL_WORKFLOW.md). Use [Finance 01](notebooks/01_financial_analysis_end_to_end.ipynb) for the close. [Finance 02](notebooks/02_retail_drivers.ipynb) teaches a second case where quantity and price detail are available. All training inputs are synthetic. The retail business in 02 is separate from the Retail center in 01.

## Reproduce the reports

After [installing the environment](../README.md), run from the repository root.

```bash
cd chip-mong-group-financial-analysis
python src/generate_data.py
python src/analyze.py
python src/detail.py
python -m pytest -q
```

The first command after changing directory writes classroom exports in `data/raw`. The close script generates the same deterministic inputs in memory when called without arguments. To read the CSVs and inspect the join step by step, run Finance 01. Within Python, `analyze(actual, budget)` accepts a pair of DataFrames. Editing a generated CSV does not change the standalone demonstration. Do not store original company files under these training filenames.

## Data and checks

| Input | Grain and units | Control |
|---|---|---|
| Synthetic ERP and approved budget | 36 month-center rows each, FY2025, USD | Outer join, unique keys, full calendar, no missing balances, amounts agree to each export |
| Retail summary | 48 months × 3 branches × 3 categories, quantities and integer cents | 433 raw records including a retry, one missing unit cost, 432 final keys |
| FIN-041 and GL controls | Approved cost and 48 monthly account summaries | Replace only the missing key. Compare sales, COGS and OPEX in cents. |

The ledger in this simulation shares the generator with the detail. Real financial assurance needs separately sourced balances and review of journal entries, cutoff, allocations and account mappings.

## Output guide

| Generated file under `outputs` | What to check |
|---|---|
| `monthly_finance.csv` and `variance.csv` | The three signed effects sum to the operating profit change on every row. |
| [centers.csv](examples/centers.csv) and [manager_brief.md](examples/manager_brief.md) | FY2025 operating profit USD 1,015,883.57, variance −93,013.26. Positive effects help profit. |
| `retail/source_cents.csv`, `ticket_cents.csv`, `ledger_cents.csv` and `clean_cents.csv` in the retail folder | The exact duplicate and missing cost remain visible in the source. |
| [drivers_usd.csv](examples/drivers_usd.csv) | Price, volume, unit cost and expense explain the retail gap of −37,773.10. |
| `retail/forecast_usd.csv` | Earlier blank predictions mean insufficient history. Choose on 2024, evaluate on 2025. |
| [scenarios_usd.csv](examples/scenarios_usd.csv) and [retail brief](examples/retail_brief.md) | Demand assumptions can reverse the pricing decision. |

## Assistant supervisor practice

Review a colleague's claim that lower Manufacturing COGS in December proves cost control improved. Ask for the revenue-adjusted comparison from notebook 01, then request product-level quantities and fixed versus variable costs. Check materiality, evidence and sign-off before approving a note. Complete the expense allocation exercise on [Day 4](../PROFESSIONAL_WORKFLOW.md).
