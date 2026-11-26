"""
Data export and report generation service.
Exports financial data to CSV, JSON, and formatted text summaries.
"""

import csv
import json
from io import StringIO
from typing import List
from finpulse.core.models import Transaction


def export_transactions_to_csv(transactions: List[Transaction]) -> str:
    """Generates an RFC 4180 compliant CSV string from transactions."""
    output = StringIO()
    fieldnames = [
        "id", "transaction_date", "transaction_type", "category",
        "amount", "description", "payment_method", "tags", "created_at"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for tx in transactions:
        writer.writerow({
            "id": tx.id,
            "transaction_date": tx.transaction_date,
            "transaction_type": tx.transaction_type,
            "category": tx.category,
            "amount": tx.amount,
            "description": tx.description,
            "payment_method": tx.payment_method,
            "tags": tx.tags,
            "created_at": tx.created_at,
        })
    return output.getvalue()


def export_transactions_to_json(transactions: List[Transaction]) -> str:
    """Generates a structured JSON string from transactions."""
    data = [
        {
            "id": tx.id,
            "transaction_date": tx.transaction_date,
            "transaction_type": tx.transaction_type,
            "category": tx.category,
            "amount": tx.amount,
            "description": tx.description,
            "payment_method": tx.payment_method,
            "tags": tx.tags,
            "created_at": tx.created_at,
        }
        for tx in transactions
    ]
    return json.dumps(data, indent=2)
