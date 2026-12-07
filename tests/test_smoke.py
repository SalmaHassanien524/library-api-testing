"""Smoke suite: the critical path must work before anything else is tested."""
from datetime import date

import pytest

pytestmark = [pytest.mark.smoke, pytest.mark.regression]


def test_tc001_health_check(api):
    """TC-001: the service is up."""
    resp = api.health()
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_tc002_end_to_end_borrow_and_return(api, book, member):
    """TC-002: create a book and member, borrow on time, return on time, no fee."""
    loan = api.borrow(book["id"], member["id"], loan_date=date(2026, 3, 1))
    assert loan.status_code == 201

    returned = api.return_book(loan.json()["id"], return_date=date(2026, 3, 10))
    assert returned.status_code == 200
    assert returned.json()["fee"] == 0
    assert api.get_book(book["id"]).json()["available"] == book["copies"]
