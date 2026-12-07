import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from framework import data_factory as factory
from framework.api_client import LibraryApi


@pytest.fixture
def app(tmp_path):
    """A fresh app with its own empty SQLite database for every test."""
    return create_app(str(tmp_path / "test.db"))


@pytest.fixture
def api(app):
    with TestClient(app) as client:
        yield LibraryApi(client)


@pytest.fixture
def db(app):
    """Direct SQL access to the app's database, for data validation."""
    return app.state.db


@pytest.fixture
def book(api):
    """A book with 2 copies, created through the API."""
    resp = api.create_book(**factory.book())
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def member(api):
    resp = api.create_member(**factory.member())
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def make_book(api):
    def _make(**overrides):
        resp = api.create_book(**factory.book(**overrides))
        assert resp.status_code == 201, resp.text
        return resp.json()
    return _make


@pytest.fixture
def make_member(api):
    def _make(**overrides):
        resp = api.create_member(**factory.member(**overrides))
        assert resp.status_code == 201, resp.text
        return resp.json()
    return _make
