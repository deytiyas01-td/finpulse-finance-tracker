"""
Unit tests for budget envelope calculation and variance analysis.
"""

import unittest
from finpulse.core.models import Budget, Transaction
from finpulse.core.budget_engine import evaluate_budget_status, calculate_total_variance


class TestBudgetEngine(unittest.TestCase):
    def setUp(self):
        self.budgets = [
            Budget(id=1, category="Groceries & Food", month="2026-11", monthly_limit=500.0),
            Budget(id=2, category="Utilities & Bills", month="2026-11", monthly_limit=200.0),
            Budget(id=3, category="Entertainment", month="2026-11", monthly_limit=100.0),
        ]
        self.transactions = [
            Transaction(transaction_date="2026-11-02", transaction_type="EXPENSE", category="Groceries & Food", amount=250.0),
            Transaction(transaction_date="2026-11-10", transaction_type="EXPENSE", category="Groceries & Food", amount=180.0),  # total 430 (86% -> NEAR_LIMIT)
            Transaction(transaction_date="2026-11-05", transaction_type="EXPENSE", category="Utilities & Bills", amount=150.0),  # total 150 (75% -> ON_TRACK)
            Transaction(transaction_date="2026-11-08", transaction_type="EXPENSE", category="Entertainment", amount=130.0),      # total 130 (130% -> EXCEEDED)
        ]

    def test_evaluate_budget_status(self):
        reports = evaluate_budget_status(self.budgets, self.transactions, "2026-11")
        self.assertEqual(len(reports), 3)

        report_map = {r["category"]: r for r in reports}
        self.assertEqual(report_map["Groceries & Food"]["status"], "NEAR_LIMIT")
        self.assertEqual(report_map["Utilities & Bills"]["status"], "ON_TRACK")
        self.assertEqual(report_map["Entertainment"]["status"], "EXCEEDED")

    def test_calculate_total_variance(self):
        reports = evaluate_budget_status(self.budgets, self.transactions, "2026-11")
        variance = calculate_total_variance(reports)
        self.assertEqual(variance["total_budgeted"], 800.0)
        self.assertEqual(variance["total_spent"], 710.0)
        self.assertEqual(variance["net_variance"], 90.0)
        self.assertTrue(variance["is_under_budget"])


if __name__ == "__main__":
    unittest.main()
