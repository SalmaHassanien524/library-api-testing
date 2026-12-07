"""API contract: every response has the agreed shape (JSON Schema)."""
import pytest
from jsonschema import validate

from framework import schemas

pytestmark = [pytest.mark.contract, pytest.mark.regression]


def test_tc080_book_schema(api, book):
    validate(api.get_book(book["id"]).json(), schemas.BOOK)


def test_tc081_member_schema(member):
    validate(member, schemas.MEMBER)


def test_tc082_loan_schema_open_and_returned(api, book, member):
    loan = api.borrow(book["id"], member["id"]).json()
    validate(loan, schemas.LOAN)
    validate(api.return_book(loan["id"]).json(), schemas.LOAN)


def test_tc083_search_returns_list_of_books(api, book):
    results = api.search_books("")
    assert isinstance(results.json(), list)
    for item in results.json():
        validate(item, schemas.BOOK)


@pytest.mark.parametrize(
    "call",
    [
        lambda api: api.get_book(99999),
        lambda api: api.return_book(99999),
        lambda api: api.create_book(title=""),
    ],
    ids=["404-book", "404-loan", "422-validation"],
)
def test_tc084_errors_have_detail_field(api, call):
    """TC-084: errors always come back as JSON with a 'detail' field."""
    resp = call(api)
    assert resp.status_code >= 400
    validate(resp.json(), schemas.ERROR)
