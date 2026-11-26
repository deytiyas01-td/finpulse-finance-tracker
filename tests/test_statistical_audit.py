"""
Unit tests for non-ML statistical outlier and anomaly detection.
"""

import unittest
from finpulse.core.models import Transaction
from finpulse.core.statistical_audit import detect_expense_outliers_iqr, detect_expense_outliers_zscore


class TestStatisticalAudit(unittest.TestCase):
    def setUp(self):
        # 8 normal small expense transactions and 1 extreme outlier ($2500)
        self.transactions = [
            Transaction(id=1, transaction_date="2026-11-01", transaction_type="EXPENSE", category="Food", amount=25.0),
            Transaction(id=2, transaction_date="2026-11-02", transaction_type="EXPENSE", category="Food", amount=30.0),
            Transaction(id=3, transaction_date="2026-11-03", transaction_type="EXPENSE", category="Food", amount=28.0),
            Transaction(id=4, transaction_date="2026-11-04", transaction_type="EXPENSE", category="Food", amount=35.0),
            Transaction(id=5, transaction_date="2026-11-05", transaction_type="EXPENSE", category="Food", amount=40.0),
            Transaction(id=6, transaction_date="2026-11-06", transaction_type="EXPENSE", category="Food", amount=22.0),
            Transaction(id=7, transaction_date="2026-11-07", transaction_type="EXPENSE", category="Food", amount=32.0),
            Transaction(id=8, transaction_date="2026-11-08", transaction_type="EXPENSE", category="Shopping", amount=2500.0),  # Extreme outlier
        ]

    def test_detect_outliers_iqr(self):
        outliers = detect_expense_outliers_iqr(self.transactions)
        self.assertEqual(len(outliers), 1)
        self.assertEqual(outliers[0]["transaction_id"], 8)
        self.assertEqual(outliers[0]["amount"], 2500.0)
        self.assertEqual(outliers[0]["method"], "IQR")

    def test_detect_outliers_zscore(self):
        outliers = detect_expense_outliers_zscore(self.transactions, z_threshold=2.0)
        self.assertEqual(len(outliers), 1)
        self.assertEqual(outliers[0]["transaction_id"], 8)
        self.assertGreater(outliers[0]["z_score"], 2.0)
        self.assertEqual(outliers[0]["method"], "Z-Score")


if __name__ == "__main__":
    unittest.main()
