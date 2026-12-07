"""Late fees: REQ-07.

Rule: due 14 days after the loan date, $0.25 per day late, capped at $10.00.
The cap is reached at 40 days late (40 x 0.25 = 10.00), which is day 54.
"""
from datetime import date, timedelta

import pytest

from app.fees import late_fee

pytestmark = pytest.mark.regression

START = date(2026, 1, 1)


def days(n: int) -> date:
    return START + timedelta(days=n)


@pytest.mark.parametrize(
    "days_after_loan, expected_fee",
    [
        (0, 0.00),    # returned the same day
        (14, 0.00),   # on the due date (boundary)
        (15, 0.25),   # 1 day late (boundary)
        (24, 2.50),   # 10 days late
        (53, 9.75),   # 1 day below the cap
        (54, 10.00),  # exactly at the cap (boundary)
    ],
    ids=["same-day", "due-date", "1-day-late", "10-days-late", "below-cap", "at-cap"],
)
def test_tc060_late_fee_calculation(days_after_loan, expected_fee):
    """TC-060: unit test of the fee rule at its boundaries."""
    assert late_fee(START, days(days_after_loan)) == expected_fee


@pytest.mark.xfail(reason="BUG-001: late fee is not capped at $10.00")
@pytest.mark.parametrize("days_after_loan", [55, 100, 365])
def test_tc061_late_fee_never_exceeds_cap(days_after_loan):
    """TC-061: above the cap the fee stays at $10.00."""
    assert late_fee(START, days(days_after_loan)) == 10.00


def test_tc062_fee_is_saved_on_the_loan_through_the_api(api, book, member):
    """TC-062: end-to-end, the API stores the fee it calculates."""
    loan = api.borrow(book["id"], member["id"], loan_date=START).json()
    returned = api.return_book(loan["id"], return_date=days(24)).json()
    assert returned["fee"] == 2.50
    assert returned["return_date"] == days(24).isoformat()
