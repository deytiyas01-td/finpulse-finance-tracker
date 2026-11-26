"""
Finance service orchestration layer.
Integrates database operations, statistical audit, and core calculations.
"""

from typing import List, Dict, Any, Optional
from datetime import date, timedelta
from finpulse.core.models import Transaction, Budget, SavingsGoal
from finpulse.core.financial_math import calculate_savings_rate, calculate_emergency_fund_runway
from finpulse.core.budget_engine import evaluate_budget_status, calculate_total_variance
from finpulse.core.statistical_audit import detect_expense_outliers_iqr, detect_expense_outliers_zscore
from finpulse.database.repository import FinanceRepository
from finpulse.config import DB_PATH


class FinanceService:
    def __init__(self, db_path=DB_PATH):
        self.repo = FinanceRepository(db_path)

    # Transactions
    def record_transaction(self, tx: Transaction) -> int:
        return self.repo.add_transaction(tx)

    def list_transactions(self) -> List[Transaction]:
        return self.repo.get_all_transactions()

    def remove_transaction(self, tx_id: int) -> bool:
        return self.repo.delete_transaction(tx_id)

    # Budgets
    def upsert_budget(self, budget: Budget) -> int:
        return self.repo.set_budget(budget)

    def list_budgets(self, month: Optional[str] = None) -> List[Budget]:
        return self.repo.get_budgets(month)

    def remove_budget(self, budget_id: int) -> bool:
        return self.repo.delete_budget(budget_id)

    # Goals
    def create_goal(self, goal: SavingsGoal) -> int:
        return self.repo.add_savings_goal(goal)

    def update_goal(self, goal_id: int, current_amount: float) -> bool:
        return self.repo.update_savings_goal_progress(goal_id, current_amount)

    def list_goals(self) -> List[SavingsGoal]:
        return self.repo.get_savings_goals()

    def remove_goal(self, goal_id: int) -> bool:
        return self.repo.delete_savings_goal(goal_id)

    # Financial Summary Analytics
    def get_financial_summary(self, target_month: Optional[str] = None) -> Dict[str, Any]:
        all_txs = self.repo.get_all_transactions()
        if target_month:
            txs = [t for t in all_txs if t.transaction_date.startswith(target_month)]
        else:
            txs = all_txs

        total_income = sum(t.amount for t in txs if t.transaction_type == "INCOME")
        total_expense = sum(t.amount for t in txs if t.transaction_type == "EXPENSE")
        net_cash_flow = total_income - total_expense
        savings_rate = calculate_savings_rate(total_income, total_expense)

        # Monthly averages
        months = set(t.transaction_date[:7] for t in all_txs)
        month_count = max(1, len(months))
        avg_monthly_expense = sum(t.amount for t in all_txs if t.transaction_type == "EXPENSE") / month_count
        net_savings_pool = sum(t.amount for t in all_txs if t.transaction_type == "INCOME") - sum(t.amount for t in all_txs if t.transaction_type == "EXPENSE")
        emergency_runway = calculate_emergency_fund_runway(max(0.0, net_savings_pool), avg_monthly_expense)

        # Category breakdown
        category_breakdown: Dict[str, float] = {}
        for t in txs:
            if t.transaction_type == "EXPENSE":
                category_breakdown[t.category] = category_breakdown.get(t.category, 0.0) + t.amount

        return {
            "total_income": round(total_income, 2),
            "total_expense": round(total_expense, 2),
            "net_cash_flow": round(net_cash_flow, 2),
            "savings_rate_pct": savings_rate,
            "emergency_runway_months": emergency_runway,
            "category_breakdown": {k: round(v, 2) for k, v in category_breakdown.items()},
            "transaction_count": len(txs),
        }

    # Budget Health Check
    def get_budget_health(self, month: str) -> Dict[str, Any]:
        budgets = self.repo.get_budgets(month)
        transactions = self.repo.get_all_transactions()
        reports = evaluate_budget_status(budgets, transactions, month)
        variance = calculate_total_variance(reports)
        return {
            "month": month,
            "reports": reports,
            "variance": variance,
        }

    # Outlier / Anomaly Audit (Non-ML)
    def run_anomaly_audit(self) -> Dict[str, List[Dict[str, Any]]]:
        transactions = self.repo.get_all_transactions()
        iqr_outliers = detect_expense_outliers_iqr(transactions)
        zscore_outliers = detect_expense_outliers_zscore(transactions)
        return {
            "iqr_outliers": iqr_outliers,
            "zscore_outliers": zscore_outliers,
            "total_anomalies_flagged": len(iqr_outliers) + len(zscore_outliers),
        }

    # Seeder
    def seed_initial_demo_data(self):
        existing = self.repo.get_all_transactions()
        if existing:
            return  # Already populated

        today = date.today()
        current_month = today.strftime("%Y-%m")
        prev_month = (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")

        demo_txs = [
            # Income
            Transaction(transaction_date=f"{current_month}-01", transaction_type="INCOME", category="Salary", amount=5000.0, description="Monthly Software Engineering Salary", payment_method="Bank Transfer"),
            Transaction(transaction_date=f"{current_month}-12", transaction_type="INCOME", category="Freelance & Consulting", amount=1200.0, description="Python API Backend Consulting", payment_method="Bank Transfer"),
            # Expenses
            Transaction(transaction_date=f"{current_month}-02", transaction_type="EXPENSE", category="Housing & Rent", amount=1450.0, description="Apartment Monthly Lease", payment_method="Bank Transfer"),
            Transaction(transaction_date=f"{current_month}-04", transaction_type="EXPENSE", category="Groceries & Food", amount=185.50, description="Supermarket fresh produce & essentials", payment_method="Credit Card"),
            Transaction(transaction_date=f"{current_month}-07", transaction_type="EXPENSE", category="Utilities & Bills", amount=120.0, description="High-Speed Fiber Internet & Electricity", payment_method="UPI / Instant Pay"),
            Transaction(transaction_date=f"{current_month}-10", transaction_type="EXPENSE", category="Transportation & Fuel", amount=90.0, description="Metro Transit & Fuel Refill", payment_method="Debit Card"),
            Transaction(transaction_date=f"{current_month}-14", transaction_type="EXPENSE", category="Education & Upskilling", amount=199.0, description="Cloud Architecture Certification", payment_method="Credit Card"),
            Transaction(transaction_date=f"{current_month}-16", transaction_type="EXPENSE", category="Entertainment & Leisure", amount=65.0, description="Streaming subscriptions & cinema", payment_method="Credit Card"),
            # Anomaly spike example for statistical audit
            Transaction(transaction_date=f"{current_month}-18", transaction_type="EXPENSE", category="Shopping & Lifestyle", amount=1250.0, description="High-performance dual 4K development monitors", payment_method="Credit Card"),
            # Previous month sample
            Transaction(transaction_date=f"{prev_month}-01", transaction_type="INCOME", category="Salary", amount=5000.0, description="Previous Month Salary", payment_method="Bank Transfer"),
            Transaction(transaction_date=f"{prev_month}-03", transaction_type="EXPENSE", category="Housing & Rent", amount=1450.0, description="Previous Month Rent", payment_method="Bank Transfer"),
            Transaction(transaction_date=f"{prev_month}-15", transaction_type="EXPENSE", category="Groceries & Food", amount=390.0, description="Bi-weekly Grocery shopping", payment_method="Debit Card"),
        ]

        for tx in demo_txs:
            self.repo.add_transaction(tx)

        # Seed Budgets
        self.repo.set_budget(Budget(category="Housing & Rent", month=current_month, monthly_limit=1500.0))
        self.repo.set_budget(Budget(category="Groceries & Food", month=current_month, monthly_limit=500.0))
        self.repo.set_budget(Budget(category="Utilities & Bills", month=current_month, monthly_limit=150.0))
        self.repo.set_budget(Budget(category="Shopping & Lifestyle", month=current_month, monthly_limit=600.0))

        # Seed Savings Goals
        self.repo.add_savings_goal(SavingsGoal(goal_name="Emergency Reserve Fund", target_amount=15000.0, current_amount=8500.0, target_date=f"{today.year + 1}-12-31", category="Safety Net"))
        self.repo.add_savings_goal(SavingsGoal(goal_name="New Workstation Rig", target_amount=2500.0, current_amount=1750.0, target_date=f"{today.year}-11-30", category="Tech Equipment"))
