"""Clean the raw CSV into one tidy row per customer, and validate it."""
from __future__ import annotations

import pandas as pd

RENAME = {
    "customerID": "customer_id",
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "tenure": "tenure_months",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
    "Churn": "churn_label",
}

# The six optional services that only exist for customers with internet.
ADDON_SERVICES = ["online_security", "online_backup", "device_protection",
                  "tech_support", "streaming_tv", "streaming_movies"]

YES_NO = {"Yes", "No"}
ALLOWED = {
    "gender": {"Female", "Male"},
    "senior_citizen": YES_NO,
    "partner": YES_NO,
    "dependents": YES_NO,
    "phone_service": YES_NO,
    "multiple_lines": {"Yes", "No", "No phone service"},
    "internet_service": {"DSL", "Fiber optic", "No"},
    **{s: {"Yes", "No", "No internet service"} for s in ADDON_SERVICES},
    "contract": {"Month-to-month", "One year", "Two year"},
    "paperless_billing": YES_NO,
    "payment_method": {"Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"},
    "churn_label": YES_NO,
}

# Tenure bands used everywhere (SQL, charts, Power BI). Upper bounds are inclusive.
TENURE_BANDS = [(0, 6, "00-06 months"), (7, 12, "07-12 months"), (13, 24, "13-24 months"),
                (25, 48, "25-48 months"), (49, 72, "49-72 months")]
CHARGE_BANDS = [(0, 35, "Under $35"), (35, 70, "$35-70"), (70, 95, "$70-95"), (95, 10_000, "$95+")]


def tenure_band(months: int) -> str:
    for low, high, label in TENURE_BANDS:
        if low <= months <= high:
            return label
    raise ValueError(f"tenure out of range: {months}")


def charge_band(charges: float) -> str:
    for low, high, label in CHARGE_BANDS:
        if low <= charges < high:
            return label
    raise ValueError(f"monthly charges out of range: {charges}")


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.rename(columns=RENAME)[list(RENAME.values())].copy()
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    df["senior_citizen"] = df["senior_citizen"].map({"1": "Yes", "0": "No"})
    df["tenure_months"] = df["tenure_months"].astype(int)
    df["monthly_charges"] = df["monthly_charges"].astype(float)
    # TotalCharges is blank only for brand-new customers (tenure 0) who have not been billed yet.
    blank = df["total_charges"] == ""
    df["total_charges"] = pd.to_numeric(df["total_charges"].where(~blank, "0")).astype(float)

    df["churned"] = (df["churn_label"] == "Yes").astype(int)
    df["tenure_band"] = df["tenure_months"].map(tenure_band)
    df["monthly_charge_band"] = df["monthly_charges"].map(charge_band)
    df["auto_pay"] = df["payment_method"].str.contains("automatic").map({True: "Yes", False: "No"})
    df["has_internet"] = (df["internet_service"] != "No").map({True: "Yes", False: "No"})
    df["num_addons"] = (df[ADDON_SERVICES] == "Yes").sum(axis=1).astype(int)
    return df.sort_values("customer_id").reset_index(drop=True)


def validate(df: pd.DataFrame) -> list[str]:
    """Return a list of problems; empty means the data is good."""
    problems = []

    def check(ok: bool, msg: str) -> None:
        if not ok:
            problems.append(msg)

    check(df["customer_id"].is_unique, "customer_id is not unique")
    check(not df.isna().any().any(), "there are missing values after cleaning")
    for col, allowed in ALLOWED.items():
        bad = set(df[col].unique()) - allowed
        check(not bad, f"{col} has unexpected values {sorted(bad)}")
    check(df["tenure_months"].between(0, 72).all(), "tenure_months outside 0..72")
    check((df["monthly_charges"] > 0).all(), "monthly_charges must be positive")
    check((df["total_charges"] >= 0).all(), "total_charges is negative")
    check(((df["tenure_months"] == 0) == (df["total_charges"] == 0)).all(),
          "total_charges is 0 exactly when tenure is 0 (new customers) and never otherwise")
    no_net = df["internet_service"] == "No"
    for s in ADDON_SERVICES:
        check(((df[s] == "No internet service") == no_net).all(),
              f"{s} says 'No internet service' on rows that do have internet (or the reverse)")
    check(((df["multiple_lines"] == "No phone service") == (df["phone_service"] == "No")).all(),
          "multiple_lines / phone_service disagree")
    check(((df["phone_service"] == "Yes") | (df["internet_service"] != "No")).all(),
          "a customer has neither phone nor internet")
    check(set(df["churned"].unique()) <= {0, 1}, "churned is not 0/1")
    return problems
