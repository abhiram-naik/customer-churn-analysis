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

1. **Options > Current file > Regional settings > Locale for import: English (United States)**, so
   decimals like `29.85` load as numbers.
2. **Get data > Text/CSV**: load `customers.csv` and `customer_scores.csv`.
3. Types: `monthly_charges`, `total_charges`, `churn_probability` = Decimal number;
   `tenure_months`, `churned`, `num_addons`, `risk_decile` = Whole number; everything else Text.
4. Relationship: `customers[customer_id]` 1 to 1 `customer_scores[customer_id]`, both directions.
5. `customers[tenure_band]` and `monthly_charge_band` already sort correctly as text
   (`00-06 months` ... `49-72 months`). For `monthly_charge_band`, sort by a helper column if needed.
6. Add the measures from `measures.dax` to a `_Measures` table. Format `%` measures as Percentage
   (1 decimal) and revenue measures as Currency (0 decimals).
7. **View > Themes > Browse for themes** > `powerbi/theme.json`.

## 2. Pages

Canvas 1280 x 720. Same slicer row on every page (sync slicers): `contract`, `internet_service`,
`payment_method`, `senior_citizen`.

### Page 1: Overview
| Visual | Fields |
|---|---|
| 5 cards | Customers, Churned Customers, Churn Rate %, Churned Monthly Revenue, Revenue Churn % |
| Column chart | X: contract, Y: Churn Rate % (bar colour = Churn Colour) |
| Column chart | X: tenure_band, Y: Churn Rate % |
| Donut or bar | Lost Revenue Share % by internet_service |

### Page 2: Churn drivers
| Visual | Fields |
|---|---|
| Matrix heatmap | Rows: contract, Columns: tenure_band, Values: Churn Rate % (background colour scale white to blue) |
| Bar chart | Y: payment_method, X: Churn Rate % |
| Clustered bar | Add-on services (one bar chart per add-on, or a field parameter): Churn Rate % with vs without, internet customers only |
| Column chart | X: num_addons (filter internet_service <> "No"), Y: Churn Rate % |

### Page 3: Risk and retention
| Visual | Fields |
|---|---|
| Cards | High Risk Active Customers, High Risk Active Revenue, Avg Predicted Risk % |
| Column + line (one axis, both %) | X: risk_decile, columns: Churn Rate %, line: Cumulative Churner Capture % |
| Table (call list) | customer_id, contract, internet_service, tenure_months, monthly_charges, churn_probability. Filters: churned = 0, risk_decile <= 2. Sorted by churn_probability descending |

## 3. Checks (no slicers applied)

| Check | Expected (from `reports/FINDINGS.md`) |
|---|---|
| Customers | 7,043 |
| Churned Customers | 1,869 |
| Churn Rate % | 26.5% |
| Churned Monthly Revenue | $139,131 |
| Churn Rate %, contract = Month-to-month | 42.7% |
| High Risk Active Customers | 465 |

If a number differs, the usual cause is the locale (decimals read as text) or a wrong data type.
