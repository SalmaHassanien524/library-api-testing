"""Books: REQ-01 (create + validation), REQ-02 (get), REQ-03 (search)."""
import pytest

from framework import data_factory as factory

pytestmark = pytest.mark.regression


# ---- REQ-01: create -------------------------------------------------------

def test_tc010_create_book_returns_201_and_sets_available(api):
    """TC-010: a new book starts with all copies available."""
    payload = factory.book(copies=5)
    resp = api.create_book(**payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == payload["title"]
    assert body["copies"] == body["available"] == 5


@pytest.mark.parametrize(
    "length, expected",
    [(0, 422), (1, 201), (200, 201), (201, 422)],
    ids=["empty", "min-1", "max-200", "over-max-201"],
)
def test_tc011_title_length_boundaries(api, length, expected):
    """TC-011: title must be 1 to 200 characters (boundary value analysis)."""
    resp = api.create_book(**factory.book(title="A" * length))
    assert resp.status_code == expected


@pytest.mark.parametrize(
    "copies, expected",
    [(-1, 422), (0, 201), (100, 201), (101, 422)],
    ids=["negative", "zero", "max-100", "over-max-101"],
)
def test_tc012_copies_boundaries(api, copies, expected):
    """TC-012: copies must be 0 to 100."""
    resp = api.create_book(**factory.book(copies=copies))
    assert resp.status_code == expected


@pytest.mark.parametrize(
    "isbn",
    ["978000000001", "97800000000012", "978000000000X", "", "978-0-00-000"],
    ids=["12-digits", "14-digits", "letter", "empty", "hyphens"],
)
def test_tc013_invalid_isbn_rejected(api, isbn):
    """TC-013: ISBN must be exactly 13 digits."""
    resp = api.create_book(**factory.book(isbn=isbn))
    assert resp.status_code == 422


@pytest.mark.parametrize("missing", ["title", "author", "isbn", "copies"])
def test_tc014_required_fields(api, missing):
    """TC-014: every field is required."""
    payload = factory.book()
    del payload[missing]
    resp = api.create_book(**payload)
    assert resp.status_code == 422


def test_tc015_duplicate_isbn_returns_409(api, book):
    """TC-015: ISBN is unique."""
    resp = api.create_book(**factory.book(isbn=book["isbn"]))
    assert resp.status_code == 409
    assert "ISBN" in resp.json()["detail"]


# ---- REQ-02: get ----------------------------------------------------------

def test_tc016_get_book_by_id(api, book):
    """TC-016: GET returns the same book that was created."""
    resp = api.get_book(book["id"])
    assert resp.status_code == 200
    assert resp.json() == book


def test_tc017_get_unknown_book_returns_404(api):
    """TC-017: negative test, unknown id."""
    assert api.get_book(99999).status_code == 404


# ---- REQ-03: search -------------------------------------------------------

def test_tc018_search_by_partial_title(api, make_book):
    """TC-018: search matches part of the title."""
    make_book(title="Harry Potter and the Goblet of Fire")
    make_book(title="The Hobbit")
    titles = [b["title"] for b in api.search_books("Potter").json()]
    assert titles == ["Harry Potter and the Goblet of Fire"]


@pytest.mark.xfail(reason="BUG-002: title search is case-sensitive")
def test_tc019_search_is_case_insensitive(api, make_book):
    """TC-019: 'harry' must find 'Harry Potter' (REQ-03 says case-insensitive)."""
    make_book(title="Harry Potter and the Goblet of Fire")
    assert len(api.search_books("harry").json()) == 1


def test_tc020_search_with_no_match_returns_empty_list(api, book):
    """TC-020: no match is an empty list, not an error."""
    resp = api.search_books("zzz-no-such-title")
    assert resp.status_code == 200
    assert resp.json() == []
