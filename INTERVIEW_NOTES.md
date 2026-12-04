# Interview notes: Customer Churn Analysis

Use these to explain the project in an interview. Numbers come from `reports/FINDINGS.md`.

## 30-second pitch
"I analysed 7,000 customers of a telecom company, where 26.5% churned and took 30% of monthly
revenue with them. I built a Python pipeline that cleans and validates the data, answered 13
business questions in SQL, and trained a logistic regression to rank customers by churn risk.
The main finding is that churn is concentrated in month-to-month contracts, the first six months,
and fiber customers: one segment, month-to-month fiber customers who pay manually, is 21% of
customers but 55% of lost revenue. The model has a test AUC of 0.84 and puts half of all
churners in the riskiest 20% of customers, which gives a retention team a call list. Everything is
tested, and CI re-runs the pipeline to prove the numbers are reproducible."

## Why this dataset?
- Clear license (Apache 2.0, IBM), pinned to a commit and checksum-verified, so anyone gets the same numbers.
- Churn is one of the most common analyst problems (telecom, SaaS, banking, subscriptions).
- It has revenue (monthly charges), so I can talk about **revenue lost**, not just customer counts.
- Honest caveat: it is IBM sample data for a fictional company. Say so if asked.

## Design decisions (and why)
| Decision | Why |
|---|---|
| Logistic regression, not XGBoost | Interpretable: each coefficient is an odds ratio a manager can read. AUC 0.84 is already in the usual range for this dataset, so a black box would add little |
| Judge the model on AUC and lift, not accuracy | 73.5% of customers stay, so "predict nobody churns" already scores 73.5%. Ranking quality is what a retention team uses |
| Held-out test set + 5-fold CV | Test set gives an honest number; CV shows it is stable (± 0.017) |
| Out-of-fold scores for Power BI | Every customer's score comes from a model that never saw them, so the lift table is not inflated |
| Readable feature units (tenure per year, charges per $10) | Odds ratios make sense without explaining scaling |
| Gender left out of the model | It shows no difference (26.9% vs 26.2%), and using it would raise fairness questions for no gain |
| `UNPIVOT` view for add-ons | One query compares all six services instead of six copy-pasted queries |
| FINDINGS.md generated from results | The write-up cannot drift from the data; no hand-typed numbers |
| CI re-runs the pipeline and `git diff`s results | Proves reproducibility, catches accidental logic changes |

## Data cleaning I did (good to mention: shows attention to detail)
1. **`TotalCharges` is text** and is a blank space for 11 customers. I checked: all 11 have tenure 0,
   so they are new customers who have not been billed yet. I set them to 0 instead of dropping them
   or filling with an average.
2. **`SeniorCitizen` is 0/1** while every other flag is Yes/No. I made it consistent.
3. **"No internet service" is not "No".** For customers without internet, every add-on says
   "No internet service". I excluded them from the add-on comparison; otherwise "without online
   security" would mix people who declined it with people who could not buy it.
4. **32 validation checks**, for example "No internet service appears exactly when internet_service
   is No". The pipeline stops if any fail.

## SQL you should be able to explain
- **Share of total:** `SUM(churned) * 100.0 / SUM(SUM(churned)) OVER ()`: the window runs *after* GROUP BY, over the grouped rows.
- **Cumulative share:** `SUM(SUM(churned)) OVER (ORDER BY tenure_band)`.
- **UNPIVOT:** turns six columns into rows (`service`, `has_service`) so one GROUP BY covers all add-ons.
- **FILTER:** `AVG(churned) FILTER (WHERE has_service = 'Yes')`: conditional aggregation without CASE.
- **Churn rate as an average:** `AVG(churned)` works because churned is 0/1.

## Model you should be able to explain
- **Logistic regression** predicts log-odds = a weighted sum of features. `exp(coefficient)` = odds ratio.
- **Odds ratio 3.69 for month-to-month** = 3.7x the churn odds of a two-year customer, other features fixed.
- **ROC AUC 0.84** = if you pick one churner and one non-churner at random, the model gives the churner
  a higher score 84% of the time.
- **Precision 64.7% / recall 52.4% at 0.5**: of customers flagged, 65% really churn; it catches 52% of
  churners. Lowering the threshold catches more churners but with more false alarms; the right
  threshold depends on the cost of a retention offer vs the value of a customer.
- **Why streaming has a positive coefficient but almost no gap in the raw data:** monthly charges is
  roughly the sum of services, so the features overlap (multicollinearity). Small coefficients should
  not be over-read; the big ones (contract, fiber, tenure, payment) are stable.

## DAX you should be able to explain
- `Churn Rate % = DIVIDE([Churned Customers], [Customers])`: `DIVIDE` avoids divide-by-zero errors.
- `Churner Share % = DIVIDE([Churned Customers], CALCULATE([Churned Customers], ALL(customers)))`:
  `ALL` removes filters for the denominator.
- `Cumulative Churner Capture %` uses `MAX(risk_decile)` and `<=` to build a running total by decile.

## Likely questions
**Q: Does a two-year contract cause lower churn?** Not proven. Customers who sign two-year contracts
may already be more loyal (self-selection). I would test it: offer a random half of month-to-month
customers an annual-contract discount and compare churn.

**Q: Why is fiber churn so high?** The data cannot say. The model shows it is not only the higher
price. I would look at outage and complaint data, and competitor fiber prices in the same areas.

**Q: Is the tenure finding real?** Partly. In a snapshot, long-tenure customers are survivors. A
proper answer needs a cohort table (sign-up month by months survived), which needs dates this
dataset does not have.

**Q: How would you use the model?** Score active customers weekly, give the retention team the
riskiest 20% (465 active customers here, $38.2K monthly revenue), and measure whether contacted
customers churn less than a held-out control group.

**Q: What would you add with more time?** Survival analysis (Kaplan-Meier) with real dates, a
cost-based threshold (offer cost vs customer lifetime value), and comparing a tree model's AUC
to check how much the linear model leaves on the table.

## Numbers to remember
- 7,043 customers, 1,869 churned (26.5%), $139.1K monthly revenue lost (30.5%)
- Month-to-month 42.7% churn, two-year 2.8%; month-to-month = 89% of churners
- First 6 months: 52.9% churn
- Fiber 41.9% vs DSL 19.0%; electronic check 45.3% vs auto-pay 16.0%
- No online security 41.8% vs 14.6% with it
- Model: AUC 0.842, riskiest 20% hold 51% of churners
