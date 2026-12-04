import numpy as np
import pandas as pd

from churn_analysis import model


def test_features_are_numeric_and_drop_reference_levels(customers):
    X = model.build_features(customers)
    assert len(X) == len(customers)
    assert all(dtype.kind in "if" for dtype in X.dtypes)
    assert "contract=Two year" not in X.columns  # reference level
    assert "contract=Month-to-month" in X.columns
    assert "gender" not in " ".join(X.columns)  # deliberately excluded
    c = X.set_index(customers["customer_id"])
    assert c.loc["0005-E", "tenure_years"] == 70 / 12
    assert c.loc["0002-B", "monthly_charges_10"] == 9.55
    # 'No internet service' counts as not having the add-on
    assert c.loc["0007-G", "online_security"] == 0


def _synthetic(n=600, seed=0) -> pd.DataFrame:
    """Customers where month-to-month and fiber really do raise churn, to check the model finds it."""
    rng = np.random.default_rng(seed)
    contract = rng.choice(["Month-to-month", "One year", "Two year"], n)
    internet = rng.choice(["DSL", "Fiber optic", "No"], n)
    logit = -2 + 2.0 * (contract == "Month-to-month") + 1.0 * (internet == "Fiber optic")
    churned = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    addon = np.where(internet == "No", "No internet service", "No")
    return pd.DataFrame({
        "customer_id": [f"C{i:04d}" for i in range(n)],
        "tenure_months": rng.integers(0, 73, n), "monthly_charges": rng.uniform(20, 110, n).round(2),
        "senior_citizen": "No", "partner": "No", "dependents": "No", "paperless_billing": "Yes",
        "phone_service": "Yes", "multiple_lines": "No",
        "online_security": addon, "online_backup": addon, "device_protection": addon,
        "tech_support": addon, "streaming_tv": addon, "streaming_movies": addon,
        "contract": contract, "internet_service": internet,
        "payment_method": rng.choice(["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"], n), "churned": churned,
    })


def test_model_recovers_known_effects():
    tables = model.evaluate(_synthetic())
    coef = tables["model_coefficients"].set_index("feature")["coefficient"]
    assert coef["contract=Month-to-month"] > 1.0
    assert coef["internet_service=Fiber optic"] > 0.4
    metrics = tables["model_metrics"].set_index("metric")["value"]
    assert 0.6 < metrics["test_roc_auc"] <= 1.0


def test_scores_are_probabilities_with_equal_deciles():
    df = _synthetic(n=500)
    scores = model.score_customers(df)
    assert scores["churn_probability"].between(0, 1).all()
    assert scores["risk_decile"].value_counts().sort_index().tolist() == [50] * 10
    # decile 1 holds the highest scores
    by_decile = scores.groupby("risk_decile")["churn_probability"].mean()
    assert by_decile.is_monotonic_decreasing


def test_scores_are_deterministic():
    df = _synthetic(n=300)
    pd.testing.assert_frame_equal(model.score_customers(df), model.score_customers(df))
