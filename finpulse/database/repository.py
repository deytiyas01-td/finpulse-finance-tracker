"""
Database repository handling SQLite persistence and ACID transactions.
"""

import sqlite3
from typing import List, Optional, Dict, Any
from pathlib import Path
from finpulse.core.models import Transaction, Budget, SavingsGoal
from finpulse.database.schema import SCHEMA_DDL


class FinanceRepository:
    def __init__(self, db_path: Path):
        self.db_path = str(db_path)
        self._mem_conn = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:")
            self._mem_conn.row_factory = sqlite3.Row
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def close(self):
        if self._mem_conn is not None:
            self._mem_conn.close()
            self._mem_conn = None

    def _init_db(self):
        with self._get_connection() as conn:
            conn.executescript(SCHEMA_DDL)

    # ----------------- Transactions -----------------

    def add_transaction(self, tx: Transaction) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO transactions (
                    transaction_date, transaction_type, category, amount,
                    description, payment_method, tags, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx.transaction_date,
                    tx.transaction_type,
                    tx.category,
                    tx.amount,
                    tx.description,
                    tx.payment_method,
                    tx.tags,
                    tx.created_at,
                ),
            )
            return cursor.lastrowid

    def get_all_transactions(self) -> List[Transaction]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transactions ORDER BY transaction_date DESC, id DESC")
            rows = cursor.fetchall()
            return [
                Transaction(
                    id=row["id"],
                    transaction_date=row["transaction_date"],
                    transaction_type=row["transaction_type"],
                    category=row["category"],
                    amount=row["amount"],
                    description=row["description"],
                    payment_method=row["payment_method"],
                    tags=row["tags"],
                    created_at=row["created_at"],
                )
                for row in rows
            ]

    def delete_transaction(self, tx_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
            return cursor.rowcount > 0

    # ----------------- Budgets -----------------

    def set_budget(self, budget: Budget) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO budgets (category, month, monthly_limit, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(category, month) DO UPDATE SET
                    monthly_limit = excluded.monthly_limit,
                    created_at = excluded.created_at
                """,
                (budget.category, budget.month, budget.monthly_limit, budget.created_at),
            )
            return cursor.lastrowid

    def get_budgets(self, month: Optional[str] = None) -> List[Budget]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if month:
                cursor.execute("SELECT * FROM budgets WHERE month = ? ORDER BY category ASC", (month,))
            else:
                cursor.execute("SELECT * FROM budgets ORDER BY month DESC, category ASC")
            rows = cursor.fetchall()
            return [
                Budget(
                    id=row["id"],
                    category=row["category"],
                    month=row["month"],
                    monthly_limit=row["monthly_limit"],
                    created_at=row["created_at"],
                )
                for row in rows
            ]

    def delete_budget(self, budget_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
            return cursor.rowcount > 0

    # ----------------- Savings Goals -----------------

    def add_savings_goal(self, goal: SavingsGoal) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO savings_goals (goal_name, target_amount, current_amount, target_date, category, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (goal.goal_name, goal.target_amount, goal.current_amount, goal.target_date, goal.category, goal.notes),
            )
            return cursor.lastrowid

    def update_savings_goal_progress(self, goal_id: int, new_amount: float) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE savings_goals SET current_amount = ? WHERE id = ?", (new_amount, goal_id))
            return cursor.rowcount > 0

    def get_savings_goals(self) -> List[SavingsGoal]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM savings_goals ORDER BY id ASC")
            rows = cursor.fetchall()
            return [
                SavingsGoal(
                    id=row["id"],
                    goal_name=row["goal_name"],
                    target_amount=row["target_amount"],
                    current_amount=row["current_amount"],
                    target_date=row["target_date"],
                    category=row["category"],
                    notes=row["notes"],
                )
                for row in rows
            ]

    def delete_savings_goal(self, goal_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM savings_goals WHERE id = ?", (goal_id,))
            return cursor.rowcount > 0
