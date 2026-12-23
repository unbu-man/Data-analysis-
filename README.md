# Finance and Cement Analytics — Two End-to-End Portfolio Projects

**Independent learning projects using 100% synthetic data. Not affiliated with, endorsed by, or based on internal data from Chip Mong Group or Chip Mong Cement.** The company names identify the target career paths, not real employer results.

## Projects and starting points

| Project | Goal | Open first |
|---|---|---|
| [Financial Performance & Budget Variance](chip-mong-group-financial-analysis/README.md) | Financial Analyst / Assistant Supervisor: month-end reconciliation, budget variance, monthly profit-center report, forecasts, decisions | [Finance notebook](chip-mong-group-financial-analysis/notebooks/01_financial_analysis_end_to_end.ipynb) |
| [Cement Streaming Operations Analytics](chip-mong-cement-streaming-analytics/README.md) | Officer, Data Analytics: Kafka ingestion, quality controls, idempotent SQL storage, KPI reporting, alerts, manager dashboard | [Cement notebook](chip-mong-cement-streaming-analytics/notebooks/01_cement_analytics_end_to_end.ipynb) |

## How you should study
1. Read each project's **kickoff meeting**, stakeholder requirements and acceptance criteria.
2. Run cells top-to-bottom. Each cell explains the method before the code.
3. Examine invalid/late/duplicate data rather than silently deleting or hiding it.
4. Compare the reported outputs to a manual check; interpret what the numbers mean.
5. Explain to a mock manager: **What happened? Why might it have happened? What decision do you recommend? What must be verified?**

### Grounded in your own GitHub materials
- [AMS course knowledge](https://github.com/unbu-man/domain-knowledge-ams) — EDA descriptive analysis, preprocessing, time-series forecasting; [preferred TP style](https://github.com/unbu-man/domain-knowledge-ams/blob/main/TP_STYLE.md).
- [Career Roadmap](https://github.com/unbu-man/Roadmap) — data analyst/engineering portfolio checks, reproducibility, data-grain and reprocessing tests.
- [TSA forecasting project](https://github.com/unbu-man/TSA-Market-Forecasting) — compare forecasts with simple baselines.

The projects use fabricated data and assumptions so they can be published safely. Real-world use requires authorized data, company-approved metrics, access controls, privacy review and finance sign-off.

### Suggested repository structure
```text
Data-analysis-/
  chip-mong-group-financial-analysis/
    docs/ notebooks/ src/ tests/ README.md
  chip-mong-cement-streaming-analytics/
    docs/ notebooks/ src/ tests/ README.md docker-compose.yml
```
