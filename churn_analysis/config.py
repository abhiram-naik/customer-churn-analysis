"""Paths and dataset source. Everything is relative to the repo root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
WAREHOUSE_PATH = DATA_DIR / "warehouse.duckdb"

SQL_DIR = ROOT / "sql"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"

# Source: IBM "telco-customer-churn-on-icp4d" repository (Apache License 2.0).
# Pinned to one commit so the numbers in this repo are reproducible.
SOURCE_COMMIT = "d5371f5d83a446ad5673cbcca3b814b926491f8a"
SOURCE_URL = (
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
    f"{SOURCE_COMMIT}/data/Telco-Customer-Churn.csv"
)
SOURCE_SHA256 = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"
RAW_FILE = RAW_DIR / "Telco-Customer-Churn.csv"

# Model settings (fixed so results are reproducible).
RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5
