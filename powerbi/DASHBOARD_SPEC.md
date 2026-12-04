# Power BI dashboard: spec

The dashboard is built in Power BI Desktop from the two CSVs in `data/processed/`. This file is the
blueprint: data model, pages, and a check table so the dashboard numbers match the Python results.

Files used:
- `data/processed/customers.csv`: one row per customer (cleaned, with bands and flags)
- `data/processed/customer_scores.csv`: model risk score and risk decile per customer
- `powerbi/measures.dax`: every measure, ready to paste
- `powerbi/theme.json`: colours and fonts

Save the report as `powerbi/CustomerChurn.pbix` and put one screenshot per page in `powerbi/screenshots/`.

## 1. Load and model

1. **Options > Current file > Regional settings**: set both "Locale for import" and "Default format
   string locale" to English (United States), so decimals like `29.85` load as numbers and totals use
   US digit grouping.
2. **Get data > Text/CSV**: load `customers.csv` and `customer_scores.csv`.
3. Types: `monthly_charges`, `total_charges`, `churn_probability` = Decimal number;
   `tenure_months`, `churned`, `num_addons`, `risk_decile` = Whole number; everything else Text.
4. Relationship: `customers[customer_id]` 1 to 1 `customer_scores[customer_id]`, both directions.
5. `customers[tenure_band]` and `monthly_charge_band` already sort correctly as text
   (`00-06 months` ... `49-72 months`). For `monthly_charge_band`, sort by a helper column if needed.
6. Open DAX query view, paste all of `measures.dax`, click Run, then "Update model: Add new measures". Format `%` measures as Percentage
   (1 decimal) and revenue measures as Currency (0 decimals).
7. **View > Themes > Browse for themes** > `powerbi/theme.json`.

## 2. Pages

Canvas 1920 x 1080 (Format page > Canvas settings > Custom). Each page has a title text box and
uses red for "above the 26.5% average" and blue for "at or below" (bar colour: Conditional
formatting > Field value > `Churn Colour`). KPI cards use the `(KPI)` text measures so they show
full numbers. Screenshots of the finished pages are in `powerbi/screenshots/`.

### Page 1: Overview
| Visual | Fields |
|---|---|
| Card (5 values) | Customers (KPI), Churned (KPI), Churn Rate %, Monthly Revenue Lost (KPI), Revenue Churn % |
| Column chart | X: contract, Y: Churn Rate % |
| Column chart | X: tenure_band, Y: Churn Rate % |
| Column chart | X: internet_service, Y: Lost Revenue Share % |

### Page 2: Churn drivers
| Visual | Fields |
|---|---|
| Matrix heatmap | Rows: contract, Columns: tenure_band, Values: Churn Rate % (background gradient white to red) |
| Column chart | X: payment_method, Y: Churn Rate % |
| Column chart | X: online_security, Y: Churn Rate % |
| Column chart | X: tech_support, Y: Churn Rate % |
| Column chart | X: monthly_charge_band, Y: Churn Rate % |

### Page 3: Risk and retention
| Visual | Fields |
|---|---|
| Card (4 values) | High Risk Active (KPI), High Risk Revenue (KPI), Top 20% Churner Capture %, Avg Predicted Risk % |
| Column chart | X: risk_decile (X-axis type Categorical), Y: Churn Rate % |
| Table (call list) | customer_id, contract, internet_service, tenure_months, monthly_charges, churn_probability (Percentage, 1 decimal). Visual filters: churned < 1, risk_decile < 3. Sorted by churn_probability descending, totals off |

## 3. Checks (no slicers applied)

| Check | Expected (from `reports/FINDINGS.md`) |
|---|---|
| Total Customers | 7,043 |
| Churned Customers | 1,869 |
| Churn Rate % | 26.5% |
| Churned Monthly Revenue | $139,131 |
| Churn Rate %, contract = Month-to-month | 42.7% |
| High Risk Active Customers | 465 |
| High Risk Active Revenue | $38,194 |
| Top 20% Churner Capture % | 50.5% (FINDINGS.md rounds to 51%) |
| Avg Predicted Risk % | 26.5% |

If a number differs, the usual cause is the locale (decimals read as text) or a wrong data type.
