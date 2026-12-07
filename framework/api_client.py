"""Thin client for the Library Loans API.

Tests call these methods instead of building URLs by hand, so an endpoint
change is fixed in one place (the same idea as the Page Object Model in UI
automation).
"""
from datetime import date
from typing import Optional

from fastapi.testclient import TestClient


class LibraryApi:
    def __init__(self, client: TestClient):
        self.client = client

    def health(self):
        return self.client.get("/health")

    # Books
    def create_book(self, **payload):
        return self.client.post("/books", json=payload)

    def get_book(self, book_id: int):
        return self.client.get(f"/books/{book_id}")

    def search_books(self, title: str):
        return self.client.get("/books", params={"title": title})

    # Members
    def create_member(self, **payload):
        return self.client.post("/members", json=payload)

    def member_loans(self, member_id: int):
        return self.client.get(f"/members/{member_id}/loans")

    # Loans
    def borrow(self, book_id: int, member_id: int, loan_date: Optional[date] = None):
        payload = {"book_id": book_id, "member_id": member_id}
        if loan_date:
            payload["loan_date"] = loan_date.isoformat()
        return self.client.post("/loans", json=payload)

    def return_book(self, loan_id: int, return_date: Optional[date] = None):
        payload = {"return_date": return_date.isoformat()} if return_date else {}
        return self.client.post(f"/loans/{loan_id}/return", json=payload)
