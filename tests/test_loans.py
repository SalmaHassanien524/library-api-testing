"""Loans: REQ-05 (borrow rules), REQ-06 (stock), REQ-08 (return rules)."""
from datetime import date

import pytest

pytestmark = pytest.mark.regression

START = date(2026, 3, 1)


def test_tc040_borrow_sets_due_date_14_days_later(api, book, member):
    """TC-040: due date = loan date + 14 days."""
    loan = api.borrow(book["id"], member["id"], loan_date=START).json()
    assert loan["due_date"] == "2026-03-15"
    assert loan["return_date"] is None


def test_tc041_borrow_and_return_update_available_copies(api, book, member):
    """TC-041 (REQ-06): available goes 2 -> 1 on borrow and back to 2 on return."""
    loan = api.borrow(book["id"], member["id"]).json()
    assert api.get_book(book["id"]).json()["available"] == 1

    api.return_book(loan["id"])
    assert api.get_book(book["id"]).json()["available"] == 2


def test_tc042_cannot_borrow_when_no_copies_left(api, make_book, make_member):
    """TC-042: the last copy can be borrowed, the one after cannot."""
    book = make_book(copies=1)
    assert api.borrow(book["id"], make_member()["id"]).status_code == 201

    resp = api.borrow(book["id"], make_member()["id"])
    assert resp.status_code == 409
    assert resp.json()["detail"] == "No copies available"


def test_tc043_book_with_zero_copies_cannot_be_borrowed(api, make_book, member):
    """TC-043: boundary, copies = 0."""
    book = make_book(copies=0)
    assert api.borrow(book["id"], member["id"]).status_code == 409


def test_tc044_member_can_hold_three_active_loans(api, make_book, member):
    """TC-044: limit boundary, the 3rd loan is allowed."""
    for _ in range(3):
        assert api.borrow(make_book()["id"], member["id"]).status_code == 201


@pytest.mark.xfail(reason="BUG-003: a member can borrow a 4th book (off-by-one in the limit check)")
def test_tc045_fourth_active_loan_is_rejected(api, make_book, member):
    """TC-045: limit boundary, the 4th loan must be rejected with 409."""
    for _ in range(3):
        api.borrow(make_book()["id"], member["id"])
    resp = api.borrow(make_book()["id"], member["id"])
    assert resp.status_code == 409


def test_tc046_returning_frees_a_loan_slot(api, make_book, member):
    """TC-046: only active loans count toward the limit."""
    loans = [api.borrow(make_book()["id"], member["id"]).json() for _ in range(3)]
    api.return_book(loans[0]["id"])
    assert len([l for l in api.member_loans(member["id"]).json() if l["return_date"] is None]) == 2


@pytest.mark.parametrize("missing", ["book", "member"])
def test_tc047_borrow_with_unknown_ids_returns_404(api, book, member, missing):
    """TC-047: negative tests for unknown book / member."""
    book_id = 99999 if missing == "book" else book["id"]
    member_id = 99999 if missing == "member" else member["id"]
    assert api.borrow(book_id, member_id).status_code == 404


def test_tc048_cannot_return_twice(api, book, member):
    """TC-048 (REQ-08): second return is a conflict and does not add stock."""
    loan = api.borrow(book["id"], member["id"]).json()
    assert api.return_book(loan["id"]).status_code == 200
    assert api.return_book(loan["id"]).status_code == 409
    assert api.get_book(book["id"]).json()["available"] == 2


def test_tc049_return_date_before_loan_date_rejected(api, book, member):
    """TC-049: return date cannot be before loan date."""
    loan = api.borrow(book["id"], member["id"], loan_date=START).json()
    resp = api.return_book(loan["id"], return_date=date(2026, 2, 28))
    assert resp.status_code == 422


def test_tc050_return_unknown_loan_returns_404(api):
    """TC-050: negative test."""
    assert api.return_book(99999).status_code == 404
