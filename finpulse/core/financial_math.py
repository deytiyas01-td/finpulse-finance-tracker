"""
Pure Python mathematical and actuarial calculations for personal finance.
Contains zero machine learning dependencies.
"""

from typing import Dict, Any, List


def calculate_savings_rate(total_income: float, total_expense: float) -> float:
    """
    Computes the savings rate percentage: ((Income - Expense) / Income) * 100
    """
    if total_income <= 0:
        return 0.0
    net_savings = max(0.0, total_income - total_expense)
    return round((net_savings / total_income) * 100.0, 2)


def calculate_compound_interest(
    principal: float,
    annual_rate: float,
    years: int,
    compounding_frequency: int = 12,
    annual_contribution: float = 0.0,
) -> Dict[str, Any]:
    """
    Calculates future value using compound interest with optional periodic contributions.
    Formula: A = P(1 + r/n)^(nt) + PMT * [((1 + r/n)^(nt) - 1) / (r/n)]
    """
    if principal < 0 or annual_rate < 0 or years < 0:
        raise ValueError("Financial parameters cannot be negative")

    r = annual_rate / 100.0
    n = compounding_frequency
    t = years

    periodic_pmt = annual_contribution / n if n > 0 else 0.0
    rate_per_period = r / n if n > 0 else 0.0

    yearly_breakdown: List[Dict[str, float]] = []
    current_balance = principal
    total_invested = principal

    for year in range(1, years + 1):
        for _ in range(n):
            interest = current_balance * rate_per_period
            current_balance += interest + periodic_pmt
            total_invested += periodic_pmt

        yearly_breakdown.append({
            "year": year,
            "total_invested": round(total_invested, 2),
            "future_value": round(current_balance, 2),
            "interest_earned": round(current_balance - total_invested, 2),
        })

    return {
        "final_balance": round(current_balance, 2),
        "total_principal": round(principal, 2),
        "total_contributions": round(total_invested - principal, 2),
        "total_interest": round(current_balance - total_invested, 2),
        "yearly_schedule": yearly_breakdown,
    }


def calculate_emergency_fund_runway(current_savings: float, average_monthly_expense: float) -> float:
    """
    Calculates how many months of living expenses are covered by liquid savings.
    """
    if average_monthly_expense <= 0:
        return 999.0  # Indefinite if 0 expenses
    return round(current_savings / average_monthly_expense, 1)


def calculate_required_monthly_savings(target_amount: float, current_amount: float, months_remaining: int) -> float:
    """
    Computes required linear monthly savings to reach a target financial goal.
    """
    if months_remaining <= 0:
        return max(0.0, target_amount - current_amount)
    needed = max(0.0, target_amount - current_amount)
    return round(needed / months_remaining, 2)
