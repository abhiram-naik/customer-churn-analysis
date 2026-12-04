"""An interpretable churn model: logistic regression on a small, readable feature set.

Two outputs:
1. Honest evaluation on a held-out 20% test set that the model never saw while training.
2. Out-of-fold churn probabilities for every customer (5-fold cross-validation), so each
   customer's score comes from a model that did not train on that customer. These feed
   the SQL lift analysis and the Power BI risk page.

The coefficients describe associations in this dataset, not causes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

from . import config
from .transform import ADDON_SERVICES

# Categorical features and the reference level each one is compared against.
# The reference is the "default" customer, so every odds ratio reads as
# "compared with <reference>".
CATEGORICAL_REFERENCE = {
    "contract": "Two year",
    "internet_service": "DSL",
    "payment_method": "Credit card (automatic)",
}
BINARY_FEATURES = ["senior_citizen", "partner", "dependents", "paperless_billing",
                   "phone_service", "multiple_lines", *ADDON_SERVICES]
FEATURE_LABELS = {
    "tenure_years": "Tenure (per extra year)",
    "monthly_charges_10": "Monthly charges (per extra $10)",
}


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn the clean customer table into a numeric feature matrix (one row per customer)."""
    X = pd.DataFrame(index=df.index)
    # Numeric features in readable units, so coefficients are easy to explain.
    X["tenure_years"] = df["tenure_months"] / 12
    X["monthly_charges_10"] = df["monthly_charges"] / 10
    # Yes/No columns become 1/0. "No internet service" / "No phone service" count as 0;
    # the internet_service and phone_service columns already capture those customers.
    for col in BINARY_FEATURES:
        X[col] = (df[col] == "Yes").astype(int)
    # One-hot encode, dropping the reference level.
    for col, ref in CATEGORICAL_REFERENCE.items():
        for level in sorted(df[col].unique()):
            if level != ref:
                X[f"{col}={level}"] = (df[col] == level).astype(int)
    return X


def make_model() -> LogisticRegression:
    # Default L2 regularisation (C=1.0) keeps coefficients stable; lbfgs is deterministic.
    return LogisticRegression(C=1.0, max_iter=5000)


NICE_NAMES = {"streaming_tv": "Streaming TV", "tech_support": "Tech support",
              "internet_service": "Internet", "payment_method": "Payment"}


def _nice(col: str) -> str:
    return NICE_NAMES.get(col, col.replace("_", " ").capitalize())


def _label(feature: str) -> str:
    if feature in FEATURE_LABELS:
        return FEATURE_LABELS[feature]
    if "=" in feature:
        col, level = feature.split("=", 1)
        return f"{_nice(col)}: {level} (vs {CATEGORICAL_REFERENCE[col]})"
    return f"{_nice(feature)}: Yes (vs No)"


def evaluate(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    X, y = build_features(df), df["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.TEST_SIZE, stratify=y, random_state=config.RANDOM_STATE)

    model = make_model().fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)

    # Top 20% riskiest test customers: how many of all test churners do they contain?
    k = int(round(len(y_test) * 0.2))
    top = np.argsort(-proba, kind="stable")[:k]
    capture_top20 = y_test.to_numpy()[top].sum() / y_test.sum()

    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    cv_auc = []
    for tr, va in cv.split(X_train, y_train):
        m = make_model().fit(X_train.iloc[tr], y_train.iloc[tr])
        cv_auc.append(roc_auc_score(y_train.iloc[va], m.predict_proba(X_train.iloc[va])[:, 1]))

    metrics = pd.DataFrame([
        ("train_customers", len(y_train)),
        ("test_customers", len(y_test)),
        ("test_churn_rate_pct", y_test.mean() * 100),
        ("cv_roc_auc_mean", float(np.mean(cv_auc))),
        ("cv_roc_auc_std", float(np.std(cv_auc))),
        ("test_roc_auc", roc_auc_score(y_test, proba)),
        ("test_accuracy", accuracy_score(y_test, pred)),
        ("baseline_accuracy_predict_no_churn", 1 - y_test.mean()),
        ("test_precision_at_0_5", precision_score(y_test, pred)),
        ("test_recall_at_0_5", recall_score(y_test, pred)),
        ("test_f1_at_0_5", f1_score(y_test, pred)),
        ("test_churner_capture_top20pct", capture_top20),
    ], columns=["metric", "value"])
    metrics["value"] = metrics["value"].astype(float).round(4)

    # Coefficients from a model fitted on all data (for explanation, not for scoring).
    full = make_model().fit(X, y)
    coefs = pd.DataFrame({"feature": X.columns, "coefficient": full.coef_[0]})
    coefs["odds_ratio"] = np.exp(coefs["coefficient"])
    coefs["label"] = coefs["feature"].map(_label)
    coefs = coefs.sort_values("coefficient", ascending=False, kind="stable").reset_index(drop=True)
    coefs["coefficient"] = coefs["coefficient"].round(3)
    coefs["odds_ratio"] = coefs["odds_ratio"].round(3)
    coefs = coefs[["feature", "label", "coefficient", "odds_ratio"]]
    return {"model_metrics": metrics, "model_coefficients": coefs}


def score_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Out-of-fold churn probability and risk decile (1 = riskiest 10%) for every customer."""
    X, y = build_features(df), df["churned"]
    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_STATE)
    proba = cross_val_predict(make_model(), X, y, cv=cv, method="predict_proba")[:, 1]
    scores = pd.DataFrame({"customer_id": df["customer_id"].to_numpy(), "churn_probability": proba.round(4)})
    # Rank by rounded probability, ties broken by customer_id, so deciles are stable across machines.
    order = scores.sort_values(["churn_probability", "customer_id"], ascending=[False, True], kind="stable").index
    rank = pd.Series(np.arange(len(scores)), index=order).sort_index()
    scores["risk_decile"] = (rank * 10 // len(scores) + 1).astype(int)
    return scores
