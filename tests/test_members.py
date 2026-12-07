"""Members: REQ-04."""
import pytest

from framework import data_factory as factory

pytestmark = pytest.mark.regression


def test_tc030_create_member(api):
    """TC-030: valid member is created."""
    payload = factory.member()
    resp = api.create_member(**payload)
    assert resp.status_code == 201
    assert resp.json()["email"] == payload["email"]


@pytest.mark.parametrize(
    "email",
    ["no-at-sign.com", "user@", "@example.com", "user@@example.com", ""],
)
def test_tc031_invalid_email_rejected(api, email):
    """TC-031: email format is validated."""
    assert api.create_member(**factory.member(email=email)).status_code == 422


def test_tc032_empty_name_rejected(api):
    """TC-032: name is required."""
    assert api.create_member(**factory.member(name="")).status_code == 422


def test_tc033_duplicate_email_ignores_case(api, member):
    """TC-033: 'A@x.com' and 'a@x.com' are the same member."""
    resp = api.create_member(**factory.member(email=member["email"].upper()))
    assert resp.status_code == 409


def test_tc034_loans_for_unknown_member_returns_404(api):
    """TC-034: negative test."""
    assert api.member_loans(99999).status_code == 404
