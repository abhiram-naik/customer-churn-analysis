# Customer Churn Analysis

![CI](https://github.com/abhiram-naik/customer-churn-analysis/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![scikit-learn](https://img.shields.io/badge/scikit--learn-logistic%20regression-F7931E?logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)

An end-to-end analysis of **7,043 telecom customers, 26.5% of whom churned**, taking
**$139.1K of monthly revenue (30.5%)** with them. The questions: **who leaves, what goes with
leaving, and who should the retention team call first?**

**Headline:** churn is concentrated in **month-to-month contracts** (42.7% churn vs 2.8% on two-year
contracts; 89% of all churners), in the **first 6 months** (52.9%), and among **fiber optic**
customers (41.9%). One segment, month-to-month fiber customers who pay manually, is 21% of
customers but **55% of lost revenue**. A simple logistic regression (test ROC AUC 0.842) puts
**51% of churners in the riskiest 20% of customers**.

> Stack: Python (pandas) for cleaning, **SQL (DuckDB)** for analysis, **scikit-learn** for an
> interpretable churn model, matplotlib for charts, **Power BI** for the dashboard, pytest + GitHub
> Actions for tests and a reproducibility check.

---

## Key findings

All numbers below are computed by the code in this repo. The full, auto-generated write-up is in
[`reports/FINDINGS.md`](reports/FINDINGS.md).

| # | Finding | Evidence |
|---|---|---|
| 1 | **26.5% of customers churned**, taking **30.5% of monthly revenue**: churners paid more ($74.44 vs $61.27 a month) | `sql/analysis/01` |
| 2 | **Month-to-month: 42.7% churn**, one-year 11.3%, two-year 2.8%. Month-to-month is 55% of customers but 89% of churners | `sql/analysis/02` |
| 3 | **52.9% churn in the first 6 months**, 9.5% after 4+ years. The tenure effect is a month-to-month effect: one- and two-year contracts stay low at every tenure | `sql/analysis/03`, `09` |
| 4 | **Fiber optic: 41.9% churn** vs 19.0% DSL, and 82% of lost revenue. The model still links fiber to churn after holding price and contract fixed (odds ratio 2.60) | `sql/analysis/04`, model |
| 5 | **Electronic-check payers churn at 45.3%** vs 16.0% on automatic payment; the gap holds within month-to-month (53.7% vs 33-34%) | `sql/analysis/05` |
| 6 | Internet customers **without online security churn at 41.8% vs 14.6% with it** (tech support: 41.6% vs 15.2%). Streaming add-ons barely matter | `sql/analysis/06`, `10` |
| 7 | **Month-to-month + fiber + manual payment = 21% of customers, 55% of lost revenue** | `sql/analysis/11` |
| 8 | Logistic regression: **test ROC AUC 0.842**; riskiest 10% churn at 75% (2.8x average); **465 still-active customers** in the riskiest 20% pay $38.2K a month | `sql/analysis/12`, `13`, `churn_analysis/model.py` |

**Recommendations (hypotheses to test, not proven causes):** offer month-to-month fiber customers
an incentive to move to annual contracts, focus onboarding on the first 6 months, nudge
electronic-check payers to auto-pay, trial bundling online security + tech support, and use the
model's ranking as a weekly retention call list. Each should be A/B tested.

## Charts

| | |
|---|---|
| ![Contract](reports/figures/01_churn_by_contract.png) | ![Tenure](reports/figures/02_churn_by_tenure.png) |
| ![Contract x tenure](reports/figures/03_contract_x_tenure.png) | ![Add-ons](reports/figures/04_addon_services.png) |
| ![Payment](reports/figures/05_churn_by_payment.png) | ![Lost revenue](reports/figures/06_lost_revenue_segments.png) |
| ![Odds ratios](reports/figures/07_model_odds_ratios.png) | ![Gains](reports/figures/08_model_gains.png) |

## The churn model

A **logistic regression** was chosen on purpose: every coefficient turns into an odds ratio a
business person can read ("month-to-month customers have 3.7x the churn odds of two-year
customers, other things equal").

| Metric (held-out 20% test set, 1,409 customers) | Value |
|---|---|
| ROC AUC | **0.842** (5-fold CV on training data: 0.843 ± 0.017) |
| Accuracy | 79.8% vs 73.5% for "predict nobody churns" |
| Precision / recall at 0.5 | 64.7% / 52.4% |
| Churners found in the riskiest 20% | 50.3% |

Accuracy is only 6 points above the trivial baseline because the classes are imbalanced, so the
model is judged on **ranking** (AUC, lift), which is how a retention team would use it. Risk
scores for every customer are **out-of-fold** (5-fold cross-validation), so no customer is scored
by a model that trained on them. Coefficients are associations, not causes.

## Power BI dashboard

[`powerbi/CustomerChurn.pbix`](powerbi/CustomerChurn.pbix) has three pages built on the two CSVs in
`data/processed/`. Red bars are above the 26.5% average churn rate, blue bars are at or below it.
Every number matches `reports/FINDINGS.md` (see the check table in the spec).

**Overview**: who leaves and how much revenue goes with them.
![Overview page](powerbi/screenshots/01_overview.png)

**Churn drivers**: contract x tenure heatmap, payment method, add-on services and bill size.
![Churn drivers page](powerbi/screenshots/02_churn_drivers.png)

**Risk and retention**: the model's risk deciles and a call list of the 465 active customers in
the riskiest 20%.
![Risk and retention page](powerbi/screenshots/03_risk_and_retention.png)

[`powerbi/DASHBOARD_SPEC.md`](powerbi/DASHBOARD_SPEC.md) has the data model, layout and check
table, [`powerbi/measures.dax`](powerbi/measures.dax) the DAX measures (churn rate, revenue churn,
churner share, lift vs average, cumulative capture by risk decile) and
[`powerbi/theme.json`](powerbi/theme.json) the colour theme.

## How it works

```
Telco-Customer-Churn.csv  (IBM sample, Apache 2.0, checksum-verified)
          │  extract.py     download + verify SHA-256
          ▼
     transform.py           types, blank TotalCharges → 0 for new customers, bands and flags,
          │                 32 data-quality checks
          ▼
      model.py              logistic regression: held-out test metrics, odds ratios,
          │                 out-of-fold risk score + decile for every customer
          ▼
     load.py ──► data/processed/*.csv   (customers + customer_scores, used by Power BI)
          │  └─► DuckDB warehouse + views (sql/views.sql)
          ▼
     queries.py             runs the 13 business-question SQL files in sql/analysis/
          │                 → reports/tables/*.csv
          ▼
  charts.py + report.py     → reports/figures/*.png and reports/FINDINGS.md
```

`FINDINGS.md` is generated from the results, so the write-up can never drift from the numbers.
CI re-runs the whole pipeline from the original source and fails if any table or finding changes.

### SQL techniques used
`UNPIVOT` (six add-on columns into long format), window functions (`SUM(SUM(x)) OVER ()` for share
of total, running totals for cumulative share and gains, `ROW_NUMBER` for ranking), CTEs,
`FILTER (WHERE ...)` for conditional aggregation, `UNION ALL` to stack attributes, and
`GROUP BY ALL`.

## Project structure

```
churn_analysis/         Python package: extract, transform, model, load, queries, charts, report, pipeline
sql/views.sql           v_addon_services (unpivoted add-ons), v_customer_risk (customers + scores)
sql/analysis/01..13     one file per business question, each with a header comment
data/processed/         clean customer table and model scores (CSV)
reports/                FINDINGS.md, figures/, tables/
notebooks/              analysis_walkthrough.ipynb (executed, with outputs)
powerbi/                dashboard spec, DAX measures, theme
tests/                  42 tests: cleaning, validation, SQL on a hand-made fixture, model, real-data checks
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m churn_analysis.pipeline                     # downloads the source once (~1 MB)
pytest
```

Offline? `python -m churn_analysis.pipeline --from-processed` uses the committed CSV.

## Data

**Telco Customer Churn** sample from
[IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d)
(Apache License 2.0), pinned to a commit and checksum-verified. It describes a fictional telecom
company, so the data is realistic but synthetic. Details and cleaning steps:
[`data/README.md`](data/README.md).

**Caveats:** one snapshot with no dates, so there is no cohort or time-to-churn analysis; long-tenure
customers are survivors, which exaggerates the tenure pattern; every finding is an association.

## License
Code: MIT. Data: Apache License 2.0, IBM.
