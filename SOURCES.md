# Learn from public work

These readings informed the exercises. Read the first three before you code. Find the named sections with your browser's Find command. The cases, amounts, dialogue, deadlines, thresholds and software choices are independent teaching examples. The job pages are evidence of role themes and may expire. They do not establish current openings or the employers' internal workflows.

## How teams work

| Public source | Look for | Practice it here |
|---|---|---|
| [GitLab FP&A handbook](https://handbook.gitlab.com/handbook/finance/financial-planning-and-analysis/) | Variance and Flux Analysis, materiality, budget owner discussions | Rank profit gaps in Finance 01. Ask for specific supporting details rather than guessing a cause. |
| [GitLab corporate finance](https://handbook.gitlab.com/handbook/finance/financial-planning-and-analysis/corporate-finance/) | How finance work is organized around planning and review | Keep an approved budget and updated outlook separate. |
| [GitLab data incident management](https://handbook.gitlab.com/handbook/enterprise-data/data-governance/incident-management/) | Ownership, communication and recovery | Trace the USD 267 discrepancy in Cement 02, check downstream numbers and issue a correction. |
| [GitLab product analysis team processes](https://handbook.gitlab.com/handbook/product/groups/product-analysis/team-processes/) | Intake, working with stakeholders and communicating results | Write a scoped request and record whether the requester accepts the answer. |
| [GitLab data quality](https://handbook.gitlab.com/handbook/enterprise-data/data-governance/data-quality/) | Expectations for trusted data | Define completeness, duplicates and failure handling before calculating KPIs. |
| [UK government AQuA Book](https://www.gov.uk/guidance/the-aqua-book) | Analytical assurance, proportional review and documentation | Use the release checklist in the working papers. Name assumptions that can change the decision. |

**Reading exercise.** Pick one published process. Write down its goal, what evidence it leaves, what can go wrong and how you would adapt it for a small team. For a variance review, a spreadsheet of material exceptions with an owner and response date can be enough.

## Why these assignments

| Public job evidence | Skills to demonstrate | Evidence in this repository |
|---|---|---|
| [Assistant Supervisor, Financial Analysis · third-party listing](https://cambodia.mimusjobs.com/job/assistant-supervisor-financial-analysis-a1564db6a807d78f/) | Actual versus plan, investigating variances, account and center controls, BI | Finance 01, Day 4 allocation case, Day 5 pivot, supervisor review |
| [Officer, Data Analytics · Chip Mong Insee Cement](https://kh.linkedin.com/jobs/view/officer-data-analytics-at-chip-mong-insee-cement-corporation-4304873484) | Market research, sales tracking and dashboards | Cement 02 product and region breakdown, dealer study design and interactive filters |
| [Officer, Data Analytics · additional listing](https://kh.linkedin.com/jobs/view/officer-data-analytics-at-chip-mong-insee-cement-corporation-4296890780) | Quality and governance | Event contract, approval gates, late corrections and replay tests |

The financial analyst exercises use related finance responsibilities as a guide. The supervisor practice adds reviewing somebody else's numbers and deciding whether to release them. Kafka is an optional engineering extension chosen for this portfolio. There is no claim that either employer operates this stack.

## Methods and documentation

| Reference | Apply it |
|---|---|
| [OpenStax · flexible budgets](https://openstax.org/books/principles-managerial-accounting/pages/7-4-prepare-flexible-budgets) | Distinguish activity changes from rates. Compare the December proxy in Finance 01 with the quantity bridge in Finance 02. |
| [Hyndman and Athanasopoulos · forecasting toolbox](https://otexts.com/fpp3/toolbox.html) | Compare simple benchmarks, use chronological tests and report forecast errors in dollars. |
| [pandas merge](https://pandas.pydata.org/docs/reference/api/pandas.merge.html) | Compare keys with an outer join, confirm cardinality and inspect unmatched rows. |
| [US Department of Energy · energy intensity](https://www.energy.gov/cmei/energy-intensity-indicators-terminology-and-definitions) | Define activity and energy boundaries before dividing. The exercise threshold is invented. |
| [Kafka 3.9 quickstart](https://kafka.apache.org/39/getting-started/quickstart/) and [design](https://kafka.apache.org/39/design/design/) | Understand partitions, consumer positions, retries and the gap between a database commit and an offset commit. |
| [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html) | Inspect the update condition on event revision. |
| [Streamlit fragments](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment) | Refresh the dashboard on an interval while a session is active. |
| [Microsoft Power BI star schema](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema) | Model different grains deliberately. Avoid multiplying invoice values by joining them to hourly readings. |

## Connections to the study repositories

- [TP style guide](https://github.com/unbu-man/domain-knowledge-ams/blob/main/TP_STYLE.md) · short steps, formulas, examples, outputs and interpretation.
- [Univariate](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/eda/01-univariate.md), [bivariate](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/eda/02-bivariate.md) and [preprocessing](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/eda/03-preprocessing.md) · inspect one variable, compare groups and document changes to raw inputs.
- [Time series](https://github.com/unbu-man/domain-knowledge-ams/blob/main/courses/time-series/05-differencing-and-arima.md) and [market forecasting](https://github.com/unbu-man/TSA-Market-Forecasting) · establish a simple benchmark before attempting a complex model.
- [Study plan](https://github.com/unbu-man/Roadmap/blob/main/plan.md) and [engineering path](https://github.com/unbu-man/Roadmap/blob/main/paths/engineering.md) · normal runs, failure cases, event time, replay and a concise handover.

Some course links may require repository access. All practice data and calculations can be reproduced locally without these links.
