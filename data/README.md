# Data

## Source
**Telco Customer Churn** sample, from IBM's
[telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d) repository,
file `data/Telco-Customer-Churn.csv`, pinned to commit
`d5371f5d83a446ad5673cbcca3b814b926491f8a`.

- **License:** Apache License 2.0 (see the source repository's `LICENSE`).
- **What it is:** IBM's sample dataset for a *fictional* telecom company: 7,043 customers, one row each,
  with their services, contract, billing and whether they left in the last month. It is realistic but
  not a real company's data. It is the same data as the popular Kaggle "Telco Customer Churn" dataset.
- **SHA-256 of the CSV:** `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`
  (the pipeline refuses to run if the downloaded file does not match).

## Folders
| Folder | Content | In git? |
|---|---|---|
| `raw/` | The original CSV, downloaded by `python -m churn_analysis.pipeline` | No |
| `processed/` | Clean tables as CSV (input for SQL and Power BI) | Yes |
| `warehouse.duckdb` | DuckDB database rebuilt on every run | No |

## Processed tables
| Table | Rows | Grain |
|---|---|---|
| `customers` | 7,043 | one customer |
| `customer_scores` | 7,043 | one customer: out-of-fold churn probability and risk decile (1 = riskiest 10%) |

## Cleaning applied (`churn_analysis/transform.py`)
| Raw issue | What the code does |
|---|---|
| `TotalCharges` is text, and a blank space for 11 customers | Those 11 all have tenure 0 (signed up, not billed yet), so blank becomes 0.0; the rest is converted to a number |
| `SeniorCitizen` is 0/1 while every other flag is Yes/No | Mapped to Yes/No for consistency |
| Column names in CamelCase | Renamed to snake_case (`MonthlyCharges` to `monthly_charges`) |
| No grouping columns | Added `tenure_band`, `monthly_charge_band`, `auto_pay`, `has_internet`, `num_addons`, and `churned` (1/0) |

`validate()` then runs 32 checks: unique customer IDs, no missing values, every category in its allowed
set, value ranges, "No internet service" appearing exactly for customers without internet, and
"No phone service" exactly for customers without phone.
