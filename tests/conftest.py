"""A small hand-made copy of the source CSV, so unit tests need no download."""
import pandas as pd
import pytest

from churn_analysis import transform

COLUMNS = list(transform.RENAME)


def row(cid, *, senior="0", partner="No", dependents="No", tenure="12", phone="Yes", lines="No",
        internet="DSL", security="No", backup="No", protection="No", support="No", tv="No", movies="No",
        contract="Month-to-month", paperless="Yes", payment="Electronic check", monthly="50.00",
        total="600.00", churn="No", gender="Female"):
    if internet == "No":
        security = backup = protection = support = tv = movies = "No internet service"
    if phone == "No":
        lines = "No phone service"
    return [cid, gender, senior, partner, dependents, tenure, phone, lines, internet, security, backup,
            protection, support, tv, movies, contract, paperless, payment, monthly, total, churn]


@pytest.fixture
def raw() -> pd.DataFrame:
    rows = [
        # new customer: tenure 0, TotalCharges is a blank space (as in the real file)
        row("0001-A", tenure="0", total=" ", churn="No", monthly="20.00", internet="No"),
        row("0002-B", tenure="2", internet="Fiber optic", monthly="95.50", total="190.00", churn="Yes"),
        row("0003-C", tenure="5", internet="Fiber optic", monthly="80.00", total="400.00", churn="Yes"),
        row("0004-D", tenure="30", contract="One year", payment="Credit card (automatic)",
            security="Yes", support="Yes", monthly="60.00", total="1800.00", churn="No"),
        row("0005-E", tenure="70", contract="Two year", payment="Bank transfer (automatic)",
            security="Yes", backup="Yes", protection="Yes", support="Yes", tv="Yes", movies="Yes",
            monthly="105.00", total="7350.00", churn="No", senior="1", partner="Yes", dependents="Yes"),
        row("0006-F", tenure="10", phone="No", internet="DSL", monthly="30.00", total="300.00",
            payment="Mailed check", churn="Yes", gender="Male"),
        row("0007-G", tenure="50", contract="Two year", internet="No", monthly="25.00", total="1250.00",
            payment="Mailed check", churn="No", gender="Male"),
        row("0008-H", tenure="15", contract="One year", internet="Fiber optic", tv="Yes", movies="Yes",
            monthly="99.00", total="1485.00", churn="Yes", gender="Male", senior="1"),
    ]
    return pd.DataFrame(rows, columns=COLUMNS).astype(str)


@pytest.fixture
def customers(raw) -> pd.DataFrame:
    return transform.clean(raw)
