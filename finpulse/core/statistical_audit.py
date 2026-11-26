"""
Algorithmic statistical audit engine for personal finance.
Detects expense anomalies and spending outliers using non-ML statistical methods
(Interquartile Range [IQR] and Z-Score deviation analysis).
"""

import math
from typing import List, Dict, Any
from finpulse.core.models import Transaction


def _calculate_mean_and_std(values: List[float]):
    if not values:
        return 0.0, 0.0
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return mean, 0.0
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    return mean, math.sqrt(variance)


def _calculate_percentile(sorted_values: List[float], percentile: float) -> float:
    if not sorted_values:
        return 0.0
    k = (len(sorted_values) - 1) * (percentile / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_values[int(k)]
    d0 = sorted_values[int(f)] * (c - k)
    d1 = sorted_values[int(c)] * (k - f)
    return d0 + d1


def detect_expense_outliers_iqr(
    transactions: List[Transaction],
    multiplier: float = 1.5,
) -> List[Dict[str, Any]]:
    """
    Identifies high-value spending outliers using the Interquartile Range (IQR) method.
    Outlier threshold = Q3 + (multiplier * IQR).
    """
    expense_txs = [t for t in transactions if t.transaction_type == "EXPENSE" and t.amount > 0]
    if len(expense_txs) < 4:
        return []

    amounts = sorted(t.amount for t in expense_txs)
    q1 = _calculate_percentile(amounts, 25.0)
    q3 = _calculate_percentile(amounts, 75.0)
    iqr = q3 - q1
    upper_bound = q3 + (multiplier * iqr)

    flagged = []
    for tx in expense_txs:
        if tx.amount > upper_bound:
            flagged.append({
                "transaction_id": tx.id,
                "date": tx.transaction_date,
                "category": tx.category,
                "amount": tx.amount,
                "description": tx.description,
                "upper_bound": round(upper_bound, 2),
                "severity": "HIGH" if tx.amount > (upper_bound + iqr) else "MODERATE",
                "method": "IQR",
                "reason": f"Amount exceeds normal statistical range (Q3={round(q3,2)}, IQR={round(iqr,2)}) by {round(tx.amount - upper_bound, 2)}",
            })
    return flagged


def detect_expense_outliers_zscore(
    transactions: List[Transaction],
    z_threshold: float = 2.5,
) -> List[Dict[str, Any]]:
    """
    Identifies abnormal statistical deviations using Z-score standardization.
    Flagged if z > z_threshold.
    """
    expense_txs = [t for t in transactions if t.transaction_type == "EXPENSE" and t.amount > 0]
    if len(expense_txs) < 4:
        return []

    amounts = [t.amount for t in expense_txs]
    mean, std = _calculate_mean_and_std(amounts)
    if std == 0.0:
        return []

    flagged = []
    for tx in expense_txs:
        z = (tx.amount - mean) / std
        if z >= z_threshold:
            flagged.append({
                "transaction_id": tx.id,
                "date": tx.transaction_date,
                "category": tx.category,
                "amount": tx.amount,
                "description": tx.description,
                "z_score": round(z, 2),
                "severity": "CRITICAL" if z >= 3.5 else "HIGH",
                "method": "Z-Score",
                "reason": f"Standard deviation multiplier z={round(z, 2)} exceeds alert threshold ({z_threshold})",
            })
    return flagged
