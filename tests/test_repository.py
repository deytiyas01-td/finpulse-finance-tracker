"""
Integration tests for database persistence repository.
"""

import unittest
from pathlib import Path
from finpulse.database.repository import FinanceRepository
from finpulse.core.models import Transaction, Budget, SavingsGoal


class TestRepository(unittest.TestCase):
    def setUp(self):
        self.repo = FinanceRepository(Path(":memory:"))

    def tearDown(self):
        self.repo.close()

    def test_add_and_get_transactions(self):
        tx = Transaction(
            transaction_date="2026-11-20",
            transaction_type="INCOME",
            category="Salary",
            amount=4500.0,
            description="Software Engineering Salary",
            payment_method="Bank Transfer",
        )
        tx_id = self.repo.add_transaction(tx)
        self.assertIsNotNone(tx_id)

        all_txs = self.repo.get_all_transactions()
        self.assertEqual(len(all_txs), 1)
        self.assertEqual(all_txs[0].amount, 4500.0)
        self.assertEqual(all_txs[0].category, "Salary")

    def test_upsert_budget(self):
        budget = Budget(category="Housing", month="2026-11", monthly_limit=1200.0)
        self.repo.set_budget(budget)

        # Update limit for same category and month
        updated = Budget(category="Housing", month="2026-11", monthly_limit=1400.0)
        self.repo.set_budget(updated)

        budgets = self.repo.get_budgets("2026-11")
        self.assertEqual(len(budgets), 1)
        self.assertEqual(budgets[0].monthly_limit, 1400.0)

    def test_savings_goal_flow(self):
        goal = SavingsGoal(goal_name="Vacation", target_amount=3000.0, current_amount=1000.0)
        goal_id = self.repo.add_savings_goal(goal)
        self.assertIsNotNone(goal_id)

        self.repo.update_savings_goal_progress(goal_id, 1500.0)
        goals = self.repo.get_savings_goals()
        self.assertEqual(goals[0].current_amount, 1500.0)
        self.assertEqual(goals[0].progress_percentage, 50.0)


if __name__ == "__main__":
    unittest.main()
