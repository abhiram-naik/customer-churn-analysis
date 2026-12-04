"""Checks on the committed outputs, so a bad change to the data or logic is caught in CI."""
import pandas as pd
import pytest

from churn_analysis import config, load, transform


@pytest.fixture(scope="module")
def customers():
    return load.read_customers()


def test_customer_table_passes_validation(customers):
    assert transform.validate(customers) == []


def test_known_dataset_totals(customers):
    # Published facts about the IBM Telco Customer Churn sample
    assert len(customers) == 7043
    assert customers["churned"].sum() == 1869
    assert (customers["tenure_months"] == 0).sum() == 11


def test_scores_cover_every_customer():
    scores = pd.read_csv(config.PROCESSED_DIR / "customer_scores.csv")
    customers = load.read_customers()
    assert set(scores["customer_id"]) == set(customers["customer_id"])
    assert scores["churn_probability"].between(0, 1).all()
    assert scores["risk_decile"].between(1, 10).all()


def test_model_is_better_than_chance():
    m = pd.read_csv(config.TABLES_DIR / "model_metrics.csv").set_index("metric")["value"]
    assert m["test_roc_auc"] > 0.8
    assert m["test_accuracy"] > m["baseline_accuracy_predict_no_churn"]


def test_findings_mention_headline_numbers():
    text = (config.REPORTS_DIR / "FINDINGS.md").read_text(encoding="utf-8")
    assert "7,043 customers" in text
    assert "1,869 churned" in text
