"""
Budget calculation and variance analysis engine.
Monitors envelope spending, category caps, and status alerts.
"""

from typing import List, Dict, Any
from finpulse.core.models import Budget, Transaction


def evaluate_budget_status(
    budgets: List[Budget],
    transactions: List[Transaction],
    target_month: str,  # "YYYY-MM"
) -> List[Dict[str, Any]]:
    """
    Evaluates spending against active budgets for a specific month.
    """
    # Filter expenses for the given month
    month_expenses = [
        t for t in transactions
        if t.transaction_type == "EXPENSE" and t.transaction_date.startswith(target_month)
    ]

    # Aggregate actual spend by category
    category_spend: Dict[str, float] = {}
    for tx in month_expenses:
        category_spend[tx.category] = category_spend.get(tx.category, 0.0) + tx.amount

    reports = []
    for b in budgets:
        if b.month != target_month:
            continue

        actual = round(category_spend.get(b.category, 0.0), 2)
        limit = b.monthly_limit
        remaining = round(limit - actual, 2)
        utilization = round((actual / limit * 100.0), 2) if limit > 0 else 0.0

        if actual > limit:
            status = "EXCEEDED"
            alert_level = "ERROR"
        elif utilization >= 80.0:
            status = "NEAR_LIMIT"
            alert_level = "WARNING"
        else:
            status = "ON_TRACK"
            alert_level = "SUCCESS"

        reports.append({
            "budget_id": b.id,
            "category": b.category,
            "month": b.month,
            "monthly_limit": limit,
            "actual_spend": actual,
            "remaining": remaining,
            "utilization_pct": utilization,
            "status": status,
            "alert_level": alert_level,
        })

    return reports


def calculate_total_variance(budget_reports: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Computes total budgeted limit, total actual spend, and total variance across all categories.
    """
    total_budgeted = sum(r["monthly_limit"] for r in budget_reports)
    total_spent = sum(r["actual_spend"] for r in budget_reports)
    net_variance = round(total_budgeted - total_spent, 2)

    return {
        "total_budgeted": round(total_budgeted, 2),
        "total_spent": round(total_spent, 2),
        "net_variance": net_variance,
        "is_under_budget": net_variance >= 0,
    }
