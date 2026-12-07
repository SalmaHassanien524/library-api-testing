"""Test data builders.

Every call returns unique values, so tests never collide on the UNIQUE
ISBN and email columns and can run in any order.
"""
import itertools

_counter = itertools.count(1)


def isbn() -> str:
    return f"978{next(_counter):010d}"


def book(**overrides) -> dict:
    data = {
        "title": f"Test Book {next(_counter)}",
        "author": "Jane Tester",
        "isbn": isbn(),
        "copies": 2,
    }
    data.update(overrides)
    return data


def member(**overrides) -> dict:
    n = next(_counter)
    data = {"name": f"Member {n}", "email": f"member{n}@example.com"}
    data.update(overrides)
    return data
