import pytest
from auth.models import User
from auth.repository import UserRepository


@pytest.fixture
def repo(app):
    return UserRepository()


def _user(username="alice", email="alice@example.com", password_hash="hash1"):
    return User(username=username, email=email, password_hash=password_hash)


def test_save_persists_user_and_assigns_id(repo):
    assert repo.save(_user()).id is not None


def test_find_by_email_returns_user(repo):
    repo.save(_user())
    found = repo.find_by_email("alice@example.com")
    assert found is not None and found.email == "alice@example.com"


def test_find_by_email_returns_none_for_missing(repo):
    assert repo.find_by_email("nobody@example.com") is None


def test_find_by_username_returns_user(repo):
    repo.save(_user())
    found = repo.find_by_username("alice")
    assert found is not None and found.username == "alice"


def test_find_by_username_returns_none_for_missing(repo):
    assert repo.find_by_username("ghost") is None


def test_find_by_id_returns_user(repo):
    saved = repo.save(_user())
    assert repo.find_by_id(saved.id) is not None


def test_find_by_id_returns_none_for_missing(repo):
    assert repo.find_by_id(9999) is None
