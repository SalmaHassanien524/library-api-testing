"""Library Loans API: the application under test.

This is a small demo app built to be tested. Three defects were planted on
purpose (BUG-001 to BUG-003) so the test suite has real bugs to find; they
are documented in docs/bug-reports.md.
"""
import os
import sqlite3
from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field

from app import fees
from app.db import connect

MAX_ACTIVE_LOANS = 3


class BookIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    isbn: str = Field(pattern=r"^\d{13}$")
    copies: int = Field(ge=0, le=100)


class MemberIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr


class LoanIn(BaseModel):
    book_id: int
    member_id: int
    loan_date: Optional[date] = None


class ReturnIn(BaseModel):
    return_date: Optional[date] = None


def create_app(db_path: Optional[str] = None) -> FastAPI:
    app = FastAPI(title="Library Loans API", version="1.0.0")
    conn = connect(db_path or os.environ.get("LIBRARY_DB", "library.db"))
    app.state.db = conn

    def one(sql, params=()):
        return conn.execute(sql, params).fetchone()

    def book_or_404(book_id: int):
        row = one("SELECT * FROM books WHERE id = ?", (book_id,))
        if row is None:
            raise HTTPException(404, "Book not found")
        return row

    def member_or_404(member_id: int):
        row = one("SELECT * FROM members WHERE id = ?", (member_id,))
        if row is None:
            raise HTTPException(404, "Member not found")
        return row

    @app.get("/health")
    def health():
        return {"status": "ok"}

    # ---- Books (REQ-01 to REQ-03) ---------------------------------------
    @app.post("/books", status_code=201)
    def create_book(book: BookIn):
        try:
            cur = conn.execute(
                "INSERT INTO books (title, author, isbn, copies, available) VALUES (?, ?, ?, ?, ?)",
                (book.title, book.author, book.isbn, book.copies, book.copies),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            raise HTTPException(409, "A book with this ISBN already exists")
        return dict(book_or_404(cur.lastrowid))

    @app.get("/books/{book_id}")
    def get_book(book_id: int):
        return dict(book_or_404(book_id))

    @app.get("/books")
    def search_books(title: str = Query(default="")):
        # Seeded defect BUG-002: GLOB is case-sensitive, so "harry" misses "Harry Potter".
        rows = conn.execute(
            "SELECT * FROM books WHERE title GLOB ? ORDER BY id", (f"*{title}*",)
        ).fetchall()
        return [dict(r) for r in rows]

    # ---- Members (REQ-04) -----------------------------------------------
    @app.post("/members", status_code=201)
    def create_member(member: MemberIn):
        try:
            cur = conn.execute(
                "INSERT INTO members (name, email) VALUES (?, ?)",
                (member.name, member.email.lower()),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            raise HTTPException(409, "A member with this email already exists")
        return dict(member_or_404(cur.lastrowid))

    @app.get("/members/{member_id}/loans")
    def member_loans(member_id: int):
        member_or_404(member_id)
        rows = conn.execute(
            "SELECT * FROM loans WHERE member_id = ? ORDER BY id", (member_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    # ---- Loans (REQ-05 to REQ-08) ---------------------------------------
    @app.post("/loans", status_code=201)
    def borrow(loan: LoanIn):
        book = book_or_404(loan.book_id)
        member_or_404(loan.member_id)

        if book["available"] < 1:
            raise HTTPException(409, "No copies available")

        active = one(
            "SELECT COUNT(*) AS n FROM loans WHERE member_id = ? AND return_date IS NULL",
            (loan.member_id,),
        )["n"]
        # Seeded defect BUG-003: should be ">=", so a 4th active loan slips through.
        if active > MAX_ACTIVE_LOANS:
            raise HTTPException(409, f"Members may have at most {MAX_ACTIVE_LOANS} active loans")

        start = loan.loan_date or date.today()
        cur = conn.execute(
            "INSERT INTO loans (book_id, member_id, loan_date, due_date) VALUES (?, ?, ?, ?)",
            (loan.book_id, loan.member_id, start.isoformat(), fees.due_date(start).isoformat()),
        )
        conn.execute("UPDATE books SET available = available - 1 WHERE id = ?", (loan.book_id,))
        conn.commit()
        return dict(one("SELECT * FROM loans WHERE id = ?", (cur.lastrowid,)))

    @app.post("/loans/{loan_id}/return")
    def return_book(loan_id: int, body: ReturnIn = ReturnIn()):
        loan = one("SELECT * FROM loans WHERE id = ?", (loan_id,))
        if loan is None:
            raise HTTPException(404, "Loan not found")
        if loan["return_date"] is not None:
            raise HTTPException(409, "Loan already returned")

        returned = body.return_date or date.today()
        loan_start = date.fromisoformat(loan["loan_date"])
        if returned < loan_start:
            raise HTTPException(422, "Return date cannot be before the loan date")

        fee = fees.late_fee(loan_start, returned)
        conn.execute(
            "UPDATE loans SET return_date = ?, fee = ? WHERE id = ?",
            (returned.isoformat(), fee, loan_id),
        )
        conn.execute("UPDATE books SET available = available + 1 WHERE id = ?", (loan["book_id"],))
        conn.commit()
        return dict(one("SELECT * FROM loans WHERE id = ?", (loan_id,)))

    return app


app = create_app()
