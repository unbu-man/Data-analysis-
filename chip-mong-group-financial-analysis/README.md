# Project 1 — Financial Performance and Budget Variance

**Use case:** hypothetical multi-division management reporting, mapped to finance analyst responsibilities. All metrics below are **simulated**, not actual Chip Mong results.

## End-to-end business workflow
1. [First meeting and requirements](docs/01_kickoff_and_requirements.md): manager's questions, financial control owners, acceptance tests.
2. Obtain approved source extracts. For this portfolio, `src/generate_data.py` produces deterministic synthetic **actuals and budgets**.
3. Preserve originals, profile dates, keys, completeness and duplicate records. Report exceptions.
4. Calculate gross profit, GP%, operating profit, profit-center P&L and variance.
5. Test a **last-observation forecast** against a 3-month moving-average baseline on the held-out last three months.
6. Draft a management memo with evidence, caveats, owner and next action.

## Run locally
```bash
cd chip-mong-group-financial-analysis
python -m pip install -r requirements.txt
jupyter lab notebooks/01_financial_analysis_end_to_end.ipynb
```
Notebook generates its own synthetic files and writes `outputs/monthly_finance.csv`, `outputs/variance.csv` and `outputs/manager_brief.md`. Run notebook with working directory **this project folder**.

## Learning references
[EDA TP style](https://github.com/unbu-man/domain-knowledge-ams/blob/main/TP_STYLE.md) | [Data quality notes](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/eda/03-preprocessing.md) | [Time-series baselines](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/time-series/05-differencing-and-arima.md)

**Interview:** Explain why positive expense variance is favorable but positive revenue variance is favorable; which assumptions might invalidate the interpretation?
