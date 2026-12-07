"""Late fee rules (REQ-07).

- A loan is due 14 days after it starts.
- Returning on or before the due date costs nothing.
- Each day late costs $0.25.
- The fee is capped at $10.00 per loan.
"""
from datetime import date, timedelta

LOAN_DAYS = 14
DAILY_FEE = 0.25
MAX_FEE = 10.00


def due_date(loan_date: date) -> date:
    return loan_date + timedelta(days=LOAN_DAYS)


def late_fee(loan_date: date, return_date: date) -> float:
    days_late = (return_date - due_date(loan_date)).days
    if days_late <= 0:
        return 0.0
    # Seeded defect BUG-001: the $10.00 cap is never applied.
    return round(days_late * DAILY_FEE, 2)
