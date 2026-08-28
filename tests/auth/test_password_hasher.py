import pytest
from auth.password_hasher import PasswordHasher


@pytest.fixture
def hasher(app):
    return PasswordHasher()


def test_hash_returns_nonempty_string(hasher):
    assert len(hasher.hash("mysecret")) > 0


def test_hash_raises_for_empty_string(hasher):
    with pytest.raises(ValueError):
        hasher.hash("")


def test_hash_raises_for_none(hasher):
    with pytest.raises(ValueError):
        hasher.hash(None)


def test_verify_returns_true_for_matching_pair(hasher):
    plain = "correct_password"
    assert hasher.verify(plain, hasher.hash(plain)) is True


def test_verify_returns_false_for_mismatched_pair(hasher):
    assert hasher.verify("wrong", hasher.hash("correct")) is False


def test_verify_returns_false_for_non_bcrypt_string(hasher):
    assert hasher.verify("anypassword", "not_a_bcrypt_hash") is False
