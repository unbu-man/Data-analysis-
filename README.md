# Analyst practice · Finance and cement sales

Two portfolio projects inspired by public Chip Mong Group finance and Chip Mong Insee Cement analytics roles. All companies in the data, figures, conversations and approval tickets are fictional. These cases are independent study, with no employer affiliation.

**[Start the seven-day guide](PROFESSIONAL_WORKFLOW.md)** · [Copy the working papers](WORKING_PAPERS.md) · [Read professional examples and role sources](SOURCES.md) · [Check tested features](PROJECT_STATUS.md)

## Your first 20 minutes

1. Read the Finance meeting on Day 1. Write down which decision the manager needs and which version of the budget to use.
2. Open [Finance 01](chip-mong-group-financial-analysis/notebooks/01_financial_analysis_end_to_end.ipynb) on GitHub. Read through the missing-budget exercise. Predict what happens if an inner join drops a row.
3. Write a three-sentence update for the manager. Compare it with the [controller brief](chip-mong-group-financial-analysis/examples/manager_brief.md). Save the other case for your next session.

The notebooks include executed results and charts. Read them online without installing anything. Run them locally to change assumptions and practice debugging.

## Pick a decision

| Assignment | Notebook | Deliverable |
|---|---|---|
| Which two budget owners should Finance meet? | [01 · Close and variance review](chip-mong-group-financial-analysis/notebooks/01_financial_analysis_end_to_end.ipynb) | [Center P&L](chip-mong-group-financial-analysis/examples/centers.csv) |
| Can price increases recover lost retail margin? | [02 · Retail drivers and forecasting](chip-mong-group-financial-analysis/notebooks/02_retail_drivers.ipynb) | [Retail recommendation](chip-mong-group-financial-analysis/examples/retail_brief.md) |
| Which line readings warrant investigation? | [01 · Hourly analytics and Kafka](chip-mong-cement-streaming-analytics/notebooks/01_cement_analytics_end_to_end.ipynb) | [Line summary](chip-mong-cement-streaming-analytics/examples/line_kpis.csv) |
| Should East renew the discount? | [02 · Invoice correction and sales review](chip-mong-cement-streaming-analytics/notebooks/02_commercial_review.ipynb) | [Sales and operations update](chip-mong-cement-streaming-analytics/examples/manager_brief.md) |

## Run the notebooks on macOS or Linux

Use Python 3.11 or 3.12. Open Terminal in the folder where you want the repository. If you already have a clone, open it and skip the first two lines.

```bash
git clone https://github.com/unbu-man/Data-analysis-.git
cd Data-analysis-
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r chip-mong-group-financial-analysis/requirements.txt -r chip-mong-cement-streaming-analytics/requirements.txt
python -m pytest -q
python -m jupyter lab
```

Open one project's `notebooks` folder. Choose the Python kernel from this environment. Run a cell with Shift+Enter. Start a fresh kernel for each notebook. Use Kernel → Restart Kernel and Run All Cells to verify your changes. In a new Terminal, activate the same environment again from the repository folder.

**On a laptop with limited memory**, start with one notebook at a time and the in-memory replay. Close Jupyter before running the optional broker and dashboard together.

- [Finance setup and export guide](chip-mong-group-financial-analysis/README.md)
- [Cement setup, dashboard and real Kafka lab](chip-mong-cement-streaming-analytics/README.md)

## What to show at interview

Choose one number you can recreate without notes. Explain its source, grain, calculation, check, limitation and decision. Demonstrate a failure and recovery. Describe these as simulations and distinguish them from your real ERP or store work. An interviewer can ask you to change a filter, price assumption or cutoff on the spot.
