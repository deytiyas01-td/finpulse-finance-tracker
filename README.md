# FinPulse — Automated Personal Finance Intelligence & Budget Analytics System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: 13 Passed](https://img.shields.io/badge/Tests-13%20Passed-brightgreen.svg)]()
[![Pure Python](https://img.shields.io/badge/Architecture-Pure%20Python%20(No%20ML)-informational.svg)]()

> A modular, deterministic personal finance intelligence platform built entirely in **pure Python**. Features envelope budgeting, automated ledger auditing, non-ML statistical anomaly detection (IQR & Z-score), compound actuarial wealth projections, and ACID-compliant SQLite persistence.

---

## 🌟 Key Highlights

- **Pure Python & Zero Black-Box ML**: All mathematical operations, envelope budget calculations, actuarial wealth projections, and outlier anomaly audits use transparent, deterministic algorithms (Interquartile Range and Z-Score Standard Deviation).
- **Decoupled Modular Architecture**: Clean separation of concerns with segregated layers for data models, persistence repositories, business calculations, orchestration services, and presentation.
- **ACID-Compliant Data Layer**: SQLite transactional engine with indexed queries, constraints, and data integrity guarantees.
- **Automated Statistical Outlier Audit**: Flags abnormal expense spikes, potential billing anomalies, or duplicate charges without requiring heavy machine learning models or GPU resources.
- **Comprehensive Test Suite**: Full suite of automated unit and integration tests covering domain logic, actuarial models, and data persistence.
- **Interactive Web Interface**: Streamlit dashboard with real-time metrics, budget progress gauges, expense breakdowns, and RFC 4180 CSV / structured JSON export.

---

## 🏗️ Project Architecture & Directory Layout

```
finpulse-finance-tracker/
├── finpulse/                      # Core application package
│   ├── __init__.py                # Package metadata and versioning
│   ├── config.py                  # Global settings, thresholds, and category definitions
│   ├── database/                  # Data persistence and storage layer
│   │   ├── __init__.py
│   │   ├── schema.py              # SQLite DDL schema and index definitions
│   │   └── repository.py          # CRUD operations & parameterized query execution
│   ├── core/                      # Pure Python domain logic & mathematical engines
│   │   ├── __init__.py
│   │   ├── models.py              # Domain entities (Transaction, Budget, SavingsGoal)
│   │   ├── budget_engine.py       # Envelope budget tracking & variance calculations
│   │   ├── statistical_audit.py   # Statistical anomaly detection (IQR & Z-score, No ML)
│   │   └── financial_math.py      # Actuarial math (Compound interest, savings rates, runway)
│   └── services/                  # Application services & orchestration
│       ├── __init__.py
│       ├── finance_service.py     # Main service façade coordinating DB and business logic
│       └── exporter.py            # RFC 4180 CSV and JSON data export utilities
├── tests/                         # Automated test suite
│   ├── __init__.py
│   ├── test_budget_engine.py      # Unit tests for envelope budgeting & variance
│   ├── test_financial_math.py     # Unit tests for compound interest & financial formulas
│   ├── test_statistical_audit.py  # Unit tests for IQR and Z-Score outlier algorithms
│   └── test_repository.py        # Integration tests for database transactions
├── data/                          # Data directory (SQLite database and exports)
├── app.py                         # Streamlit interactive web dashboard
├── requirements.txt               # Lightweight runtime dependencies
├── .env.example                   # Environment variable template
├── .gitignore                     # Git ignore rules for artifacts & caches
└── README.md                      # Comprehensive project documentation
```

---

## 🚀 Quick Start & Local Development Setup

### 1. Prerequisites
- Python 3.10, 3.11, or 3.12
- Git

### 2. Clone the Repository
```bash
git clone https://github.com/deytiyas01-td/finpulse-finance-tracker.git
cd finpulse-finance-tracker
```

### 3. Create & Activate a Virtual Environment
```bash
# On Linux / macOS
python -m venv venv
source venv/bin/activate

# On Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Automated Test Suite
```bash
python -m unittest discover -s tests
```
*Expected result: 13 tests passed with 0 failures.*

### 6. Launch the Functional Web Prototype
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501` to view and interact with the application.

---

## 🔍 Non-ML Statistical Anomaly Engine Details

FinPulse avoids opaque machine learning models in favor of verifiable statistical methods:

1. **Interquartile Range (IQR) Audit**:
   $$\text{IQR} = Q_3 - Q_1$$
   $$\text{Upper Bound} = Q_3 + (1.5 \times \text{IQR})$$
   Flags transactions where $\text{Amount} > \text{Upper Bound}$.

2. **Z-Score Deviation Audit**:
   $$Z = \frac{x - \mu}{\sigma}$$
   Flags transactions where $Z \ge 2.5$, alerting users to severe statistical deviations from historical spending habits.

---

## 🌐 Live Deployment Guide

### Deploy to Vercel (Instant 1-Click Serverless)
FinPulse is pre-configured with `vercel.json` and `api/index.py` for direct deployment on Vercel's Python Serverless runtime:

1. Import the repository `https://github.com/deytiyas01-td/finpulse-finance-tracker` in your [Vercel Dashboard](https://vercel.com/new).
2. Keep the default settings (Framework Preset: **Other**, Root Directory: `./`).
3. Click **Deploy**.
4. Live Application URL: `https://finpulse-finance-tracker.vercel.app`

Or deploy via Vercel CLI:
```bash
vercel --prod
```

### Alternative: Deploy to Streamlit Community Cloud
1. Push code to your GitHub repository: `https://github.com/deytiyas01-td/finpulse-finance-tracker`.
2. Connect your GitHub account to [share.streamlit.io](https://share.streamlit.io).
3. Select the repository, branch `main`, and main file `app.py`. Click **Deploy**.

---

## 📄 License
This project is open-source under the [MIT License](LICENSE).
