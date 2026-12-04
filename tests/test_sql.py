import pandas as pd
import pytest

from churn_analysis import load, queries


@pytest.fixture
def results(customers):
    # Fake scores: churners plus one active customer (0004-D) in decile 1, everyone else in decile 10.
    top = (customers["churned"] == 1) | (customers["customer_id"] == "0004-D")
    scores = pd.DataFrame({
        "customer_id": customers["customer_id"],
        "churn_probability": [0.9 if t else 0.1 for t in top],
        "risk_decile": [1 if t else 10 for t in top],
    })
    con = load.build_warehouse({"customers": customers, "customer_scores": scores}, ":memory:")
    out = queries.run_all(con, out_dir=None)
    con.close()
    return out


def test_every_query_runs_and_returns_rows(results):
    assert len(results) == len(queries.query_files()) == 13
    for name, df in results.items():
        assert len(df) > 0, name


def test_overall_kpis(results):
    k = results["01_overall_kpis"].iloc[0]
    assert k["customers"] == 8
    assert k["churned_customers"] == 4
    assert k["churn_rate_pct"] == 50.0
    # churners: 95.50 + 80 + 30 + 99 = 304.50 out of 514.50 total
    assert k["churned_monthly_revenue"] == pytest.approx(304.5)
    assert k["monthly_revenue"] == pytest.approx(514.5)


def test_contract_shares_add_up(results):
    df = results["02_churn_by_contract"]
    assert df["customers"].sum() == 8
    assert df["customer_share_pct"].sum() == pytest.approx(100, abs=0.05)
    assert df["churner_share_pct"].sum() == pytest.approx(100, abs=0.05)
    m2m = df.set_index("contract").loc["Month-to-month"]
    assert m2m["churned_customers"] == 3 and m2m["customers"] == 4


def test_tenure_cumulative_share_ends_at_100(results):
    df = results["03_churn_by_tenure"]
    assert df["cumulative_churner_share_pct"].iloc[-1] == pytest.approx(100)
    assert list(df["tenure_band"]) == sorted(df["tenure_band"])


def test_addons_exclude_no_internet_customers(results):
    df = results["06_addon_services"]
    # 6 of the 8 customers have internet
    assert ((df["customers_with"] + df["customers_without"]) == 6).all()
    assert len(df) == 6


def test_demographics_cover_everyone(results):
    df = results["07_demographics"]
    assert (df.groupby("attribute")["customers"].sum() == 8).all()


def test_lost_revenue_segments_ranked(results):
    df = results["11_lost_revenue_segments"]
    assert df["churned_monthly_revenue"].is_monotonic_decreasing
    assert df["cumulative_share_pct"].iloc[-1] == pytest.approx(100)
    assert list(df["rank"]) == list(range(1, len(df) + 1))


def test_lift_capture_reaches_100(results):
    df = results["12_model_lift_by_decile"]
    assert df["cumulative_churner_capture_pct"].iloc[-1] == pytest.approx(100)
    assert df.set_index("risk_decile").loc[1, "actual_churn_rate_pct"] == 80  # 4 churners of 5
    assert df.set_index("risk_decile").loc[1, "lift"] == 1.6  # 80% / 50%


def test_retention_targets_only_active_high_risk_customers(results):
    df = results["13_retention_targets"]
    assert len(df) == 1
    r = df.iloc[0]
    assert (r["contract"], r["internet_service"]) == ("One year", "DSL")
    assert r["active_high_risk_customers"] == 1 and r["monthly_revenue"] == 60.0
