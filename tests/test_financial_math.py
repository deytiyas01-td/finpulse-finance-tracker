"""
Unit tests for core financial math calculations.
"""

import unittest
from finpulse.core.financial_math import (
    calculate_savings_rate,
    calculate_compound_interest,
    calculate_emergency_fund_runway,
    calculate_required_monthly_savings,
)


class TestFinancialMath(unittest.TestCase):
    def test_savings_rate_normal(self):
        # Income $5000, Expense $3500 -> Savings $1500 (30.0%)
        rate = calculate_savings_rate(5000.0, 3500.0)
        self.assertEqual(rate, 30.0)

    def test_savings_rate_zero_income(self):
        rate = calculate_savings_rate(0.0, 1000.0)
        self.assertEqual(rate, 0.0)

    def test_savings_rate_expenses_exceed_income(self):
        rate = calculate_savings_rate(2000.0, 3000.0)
        self.assertEqual(rate, 0.0)

    def test_compound_interest_basic(self):
        # $10,000 at 8% annual compounded monthly for 5 years
        result = calculate_compound_interest(10000.0, 8.0, 5, compounding_frequency=12)
        self.assertAlmostEqual(result["final_balance"], 14898.46, delta=1.0)
        self.assertEqual(result["total_principal"], 10000.0)
        self.assertEqual(len(result["yearly_schedule"]), 5)

    def test_emergency_fund_runway(self):
        # $12,000 savings with $3,000/month average expense -> 4.0 months
        runway = calculate_emergency_fund_runway(12000.0, 3000.0)
        self.assertEqual(runway, 4.0)

    def test_required_monthly_savings(self):
        # Target $10,000, Current $4,000, 12 months remaining -> $500/mo
        monthly = calculate_required_monthly_savings(10000.0, 4000.0, 12)
        self.assertEqual(monthly, 500.0)


if __name__ == "__main__":
    unittest.main()
