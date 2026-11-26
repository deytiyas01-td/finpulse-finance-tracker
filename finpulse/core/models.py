"""
Data models and schemas representing core financial entities.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional


@dataclass
class Transaction:
    id: Optional[int] = None
    transaction_date: str = field(default_factory=lambda: date.today().isoformat())
    transaction_type: str = "EXPENSE"  # "INCOME" or "EXPENSE"
    category: str = "Miscellaneous"
    amount: float = 0.0
    description: str = ""
    payment_method: str = "Bank Transfer"
    tags: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def __post_init__(self):
        self.amount = float(self.amount)
        if self.transaction_type not in ("INCOME", "EXPENSE"):
            raise ValueError(f"Invalid transaction_type: {self.transaction_type}")
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")


@dataclass
class Budget:
    id: Optional[int] = None
    category: str = "Groceries & Food"
    month: str = field(default_factory=lambda: date.today().strftime("%Y-%m"))  # "YYYY-MM"
    monthly_limit: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def __post_init__(self):
        self.monthly_limit = float(self.monthly_limit)
        if self.monthly_limit < 0:
            raise ValueError("Budget monthly limit cannot be negative")


@dataclass
class SavingsGoal:
    id: Optional[int] = None
    goal_name: str = ""
    target_amount: float = 0.0
    current_amount: float = 0.0
    target_date: str = ""
    category: str = "General Savings"
    notes: str = ""

    def __post_init__(self):
        self.target_amount = float(self.target_amount)
        self.current_amount = float(self.current_amount)

    @property
    def progress_percentage(self) -> float:
        if self.target_amount <= 0:
            return 0.0
        return min(100.0, round((self.current_amount / self.target_amount) * 100.0, 2))

    @property
    def remaining_amount(self) -> float:
        return max(0.0, round(self.target_amount - self.current_amount, 2))
