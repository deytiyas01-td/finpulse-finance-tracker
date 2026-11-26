"""
Database schema definitions and DDL initialization for SQLite.
"""

SCHEMA_DDL = """
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date TEXT NOT NULL,
    transaction_type TEXT NOT NULL CHECK(transaction_type IN ('INCOME', 'EXPENSE')),
    category TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount >= 0),
    description TEXT DEFAULT '',
    payment_method TEXT DEFAULT 'Bank Transfer',
    tags TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_tx_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_tx_type ON transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_tx_category ON transactions(category);

CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    month TEXT NOT NULL,
    monthly_limit REAL NOT NULL CHECK(monthly_limit >= 0),
    created_at TEXT NOT NULL,
    UNIQUE(category, month)
);

CREATE TABLE IF NOT EXISTS savings_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    goal_name TEXT NOT NULL,
    target_amount REAL NOT NULL CHECK(target_amount >= 0),
    current_amount REAL NOT NULL DEFAULT 0.0 CHECK(current_amount >= 0),
    target_date TEXT DEFAULT '',
    category TEXT DEFAULT 'General Savings',
    notes TEXT DEFAULT ''
);
"""
