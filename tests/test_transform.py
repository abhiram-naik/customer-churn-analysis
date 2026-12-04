import pytest

from churn_analysis import transform


def test_clean_shapes_and_types(customers):
    assert len(customers) == 8
    assert customers["customer_id"].is_unique
    assert customers["tenure_months"].dtype.kind == "i"
    assert customers["monthly_charges"].dtype.kind == "f"
    assert customers["total_charges"].dtype.kind == "f"
    assert set(customers["churned"]) == {0, 1}


def test_blank_total_charges_become_zero_for_new_customers(customers):
    new = customers.set_index("customer_id").loc["0001-A"]
    assert new["tenure_months"] == 0
    assert new["total_charges"] == 0.0


def test_senior_citizen_is_yes_no(customers):
    assert set(customers["senior_citizen"]) == {"Yes", "No"}


def test_derived_columns(customers):
    c = customers.set_index("customer_id")
    assert c.loc["0002-B", "tenure_band"] == "00-06 months"
    assert c.loc["0005-E", "tenure_band"] == "49-72 months"
    assert c.loc["0005-E", "num_addons"] == 6
    assert c.loc["0007-G", "num_addons"] == 0
    assert c.loc["0004-D", "auto_pay"] == "Yes"
    assert c.loc["0002-B", "auto_pay"] == "No"
    assert c.loc["0002-B", "monthly_charge_band"] == "$95+"
    assert c.loc["0001-A", "monthly_charge_band"] == "Under $35"
    assert c.loc["0007-G", "has_internet"] == "No"


@pytest.mark.parametrize("months,band", [(0, "00-06 months"), (6, "00-06 months"), (7, "07-12 months"),
                                         (24, "13-24 months"), (25, "25-48 months"), (72, "49-72 months")])
def test_tenure_band_edges(months, band):
    assert transform.tenure_band(months) == band


@pytest.mark.parametrize("charges,band", [(18.25, "Under $35"), (35.0, "$35-70"), (69.95, "$35-70"),
                                          (70.0, "$70-95"), (95.0, "$95+")])
def test_charge_band_edges(charges, band):
    assert transform.charge_band(charges) == band


def test_validate_passes_on_clean_data(customers):
    assert transform.validate(customers) == []


def test_validate_catches_duplicates(customers):
    bad = customers.copy()
    bad.loc[1, "customer_id"] = bad.loc[0, "customer_id"]
    assert any("not unique" in p for p in transform.validate(bad))


def test_validate_catches_inconsistent_internet_flags(customers):
    bad = customers.copy()
    i = bad.index[bad["internet_service"] == "No"][0]
    bad.loc[i, "online_security"] = "No"
    assert any("online_security" in p for p in transform.validate(bad))


def test_validate_catches_unknown_category(customers):
    bad = customers.copy()
    bad.loc[0, "contract"] = "Three year"
    assert any("contract" in p for p in transform.validate(bad))
