"""
Configuration settings and constants for FinPulse.
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent

if os.getenv("VERCEL"):
    DATA_DIR = Path("/tmp")
    DB_PATH = DATA_DIR / "finpulse.db"
else:
    DATA_DIR = Path(os.getenv("FINPULSE_DATA_DIR", BASE_DIR / "data"))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH = Path(os.getenv("FINPULSE_DB_PATH", DATA_DIR / "finpulse.db"))

# Application Metadata
APP_NAME = "FinPulse — Personal Finance & Budget Analytics"
DEFAULT_CURRENCY = os.getenv("FINPULSE_CURRENCY", "USD")

# Financial Standard Categories
INCOME_CATEGORIES = [
    "Salary",
    "Freelance & Consulting",
    "Investments & Dividends",
    "Rental Income",
    "Business Revenue",
    "Gifts & Grants",
    "Other Income",
]

EXPENSE_CATEGORIES = [
    "Housing & Rent",
    "Groceries & Food",
    "Utilities & Bills",
    "Transportation & Fuel",
    "Healthcare & Medical",
    "Education & Upskilling",
    "Entertainment & Leisure",
    "Shopping & Lifestyle",
    "Debt & Loan Repayment",
    "Savings & Investments",
    "Miscellaneous",
]

PAYMENT_METHODS = [
    "Bank Transfer",
    "Credit Card",
    "Debit Card",
    "UPI / Instant Pay",
    "Cash",
    "Digital Wallet",
]

# Statistical Anomaly Detection Thresholds (Pure Statistics, No ML)
Z_SCORE_THRESHOLD = 2.5
IQR_MULTIPLIER = 1.5
MIN_SAMPLES_FOR_OUTLIER_AUDIT = 4
