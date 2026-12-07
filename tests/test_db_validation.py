"""SQL data validation: what the API returns must match what is stored.

These checks query the SQLite database directly, the same way I validate
UI data against the backend in my day job.
"""
from datetime import date

import pytest

pytestmark = [pytest.mark.db, pytest.mark.regression]


@pytest.fixture
def busy_library(api, make_book, make_member):
    """A realistic mix of data: several books, members, open and returned loans."""
    books = [make_book(copies=c) for c in (1, 2, 3)]
    members = [make_member() for _ in range(3)]
    loans = [
        api.borrow(books[0]["id"], members[0]["id"], loan_date=date(2026, 1, 1)).json(),
        api.borrow(books[1]["id"], members[0]["id"], loan_date=date(2026, 1, 5)).json(),
        api.borrow(books[1]["id"], members[1]["id"], loan_date=date(2026, 1, 9)).json(),
        api.borrow(books[2]["id"], members[2]["id"], loan_date=date(2026, 1, 9)).json(),
    ]
    api.return_book(loans[0]["id"], return_date=date(2026, 1, 10))   # on time
    api.return_book(loans[3]["id"], return_date=date(2026, 2, 2))    # 10 days late
    return {"books": books, "members": members, "loans": loans}


def test_tc070_api_response_matches_database_row(api, db, book):
    """TC-070: the book the API returns is exactly the row in the table."""
    row = db.execute("SELECT * FROM books WHERE id = ?", (book["id"],)).fetchone()
    assert dict(row) == api.get_book(book["id"]).json()


def test_tc071_available_equals_copies_minus_open_loans(db, busy_library):
    """TC-071: stock reconciles with the loans table for every book."""
    mismatches = db.execute(
        """
        SELECT b.id, b.copies, b.available, COUNT(l.id) AS open_loans
        FROM books b
        LEFT JOIN loans l ON l.book_id = b.id AND l.return_date IS NULL
        GROUP BY b.id
        HAVING b.available != b.copies - COUNT(l.id)
        """
    ).fetchall()
    assert [dict(r) for r in mismatches] == []


def test_tc072_every_due_date_is_14_days_after_loan_date(db, busy_library):
    """TC-072: no loan has a wrong due date."""
    bad = db.execute(
        "SELECT id FROM loans WHERE due_date != date(loan_date, '+14 days')"
    ).fetchall()
    assert bad == []


def test_tc073_open_loans_have_no_fee(db, busy_library):
    """TC-073: a fee is only charged when the book comes back."""
    bad = db.execute(
        "SELECT id FROM loans WHERE return_date IS NULL AND fee != 0"
    ).fetchall()
    assert bad == []


def test_tc074_no_orphan_loans(db, busy_library):
    """TC-074: every loan points to a real book and a real member."""
    orphans = db.execute(
        """
        SELECT l.id FROM loans l
        LEFT JOIN books b   ON b.id = l.book_id
        LEFT JOIN members m ON m.id = l.member_id
        WHERE b.id IS NULL OR m.id IS NULL
        """
    ).fetchall()
    assert orphans == []


def test_tc075_total_fees_reconcile(db, busy_library):
    """TC-075: total fees collected = the one late return ($2.50)."""
    total = db.execute("SELECT ROUND(SUM(fee), 2) FROM loans").fetchone()[0]
    assert total == 2.50


def test_tc076_failed_request_writes_nothing(api, db, book):
    """TC-076: a rejected request must not leave partial data behind."""
    before = db.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
    assert api.borrow(book["id"], 99999).status_code == 404
    after = db.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
    assert after == before
    assert db.execute("SELECT available FROM books WHERE id = ?", (book["id"],)).fetchone()[0] == 2
