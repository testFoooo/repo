import json
import pytest

VALID_REGISTER = {"username": "testuser", "email": "test@example.com", "password": "securepass"}
VALID_LOGIN = {"email": "test@example.com", "password": "securepass"}


def post(client, url, data):
    return client.post(url, data=json.dumps(data), content_type="application/json")


def patch(client, url, data):
    return client.patch(url, data=json.dumps(data), content_type="application/json")


class TestRegister:
    def test_valid_returns_201(self, client):
        resp = post(client, "/auth/register", VALID_REGISTER)
        assert resp.status_code == 201
        body = resp.get_json()
        assert body["message"] == "Usuario registrado." and "id" in body

    def test_duplicate_email_returns_409(self, client):
        post(client, "/auth/register", VALID_REGISTER)
        resp = post(client, "/auth/register", {**VALID_REGISTER, "username": "other"})
        assert resp.status_code == 409
        assert "email" in resp.get_json()["errors"]

    def test_duplicate_username_returns_409(self, client):
        post(client, "/auth/register", VALID_REGISTER)
        resp = post(client, "/auth/register", {**VALID_REGISTER, "email": "other@example.com"})
        assert resp.status_code == 409
        assert "username" in resp.get_json()["errors"]

    def test_missing_username_returns_422(self, client):
        resp = post(client, "/auth/register", {"email": "a@b.com", "password": "abc123"})
        assert resp.status_code == 422
        assert "username" in resp.get_json()["errors"]

    def test_whitespace_username_returns_422(self, client):
        resp = post(client, "/auth/register", {"username": "   ", "email": "a@b.com", "password": "abc123"})
        assert resp.status_code == 422
        assert "username" in resp.get_json()["errors"]

    def test_invalid_email_returns_422(self, client):
        resp = post(client, "/auth/register", {"username": "user1", "email": "notanemail", "password": "abc123"})
        assert resp.status_code == 422
        assert "email" in resp.get_json()["errors"]

    def test_short_password_returns_422(self, client):
        resp = post(client, "/auth/register", {"username": "user1", "email": "a@b.com", "password": "abc"})
        assert resp.status_code == 422
        assert "password" in resp.get_json()["errors"]

    def test_all_invalid_fields_returns_all_errors(self, client):
        resp = post(client, "/auth/register", {"username": "", "email": "bad", "password": "ab"})
        assert resp.status_code == 422
        errors = resp.get_json()["errors"]
        assert "username" in errors and "email" in errors and "password" in errors

    def test_empty_body_returns_422(self, client):
        resp = post(client, "/auth/register", {})
        assert resp.status_code == 422

    def test_non_json_body_returns_422(self, client):
        resp = client.post("/auth/register", data="not json", content_type="text/plain")
        assert resp.status_code == 422


class TestLogin:
    def test_valid_returns_200(self, client):
        post(client, "/auth/register", VALID_REGISTER)
        resp = post(client, "/auth/login", VALID_LOGIN)
        assert resp.status_code == 200
        body = resp.get_json()
        assert body["message"] == "Login exitoso."
        assert "id" in body and body["username"] == VALID_REGISTER["username"]

    def test_wrong_password_returns_401(self, client):
        post(client, "/auth/register", VALID_REGISTER)
        resp = post(client, "/auth/login", {"email": "test@example.com", "password": "wrong"})
        assert resp.status_code == 401
        assert "credentials" in resp.get_json()["errors"]

    def test_unknown_email_returns_401(self, client):
        resp = post(client, "/auth/login", {"email": "nobody@example.com", "password": "whatever"})
        assert resp.status_code == 401
        assert "credentials" in resp.get_json()["errors"]

    def test_invalid_email_returns_422(self, client):
        resp = post(client, "/auth/login", {"email": "notanemail", "password": "abc123"})
        assert resp.status_code == 422
        assert "email" in resp.get_json()["errors"]

    def test_missing_password_returns_422(self, client):
        resp = post(client, "/auth/login", {"email": "a@b.com"})
        assert resp.status_code == 422
        assert "password" in resp.get_json()["errors"]

    def test_both_invalid_returns_both_errors(self, client):
        resp = post(client, "/auth/login", {"email": "bad", "password": ""})
        assert resp.status_code == 422
        errors = resp.get_json()["errors"]
        assert "email" in errors and "password" in errors

    def test_register_then_login_cycle(self, client):
        reg = post(client, "/auth/register", VALID_REGISTER)
        assert reg.status_code == 201
        login = post(client, "/auth/login", VALID_LOGIN)
        assert login.status_code == 200
        assert login.get_json()["id"] == reg.get_json()["id"]


class TestUpdateUser:
    @pytest.fixture
    def registered(self, client):
        resp = post(client, "/auth/register", {"username": "alice", "email": "alice@example.com", "password": "secret123"})
        return resp.get_json()["id"]

    def test_update_username(self, client, registered):
        resp = patch(client, f"/auth/users/{registered}", {"username": "alice2", "current_password": "secret123"})
        assert resp.status_code == 200
        assert resp.get_json()["username"] == "alice2"

    def test_update_email(self, client, registered):
        resp = patch(client, f"/auth/users/{registered}", {"email": "new@example.com", "current_password": "secret123"})
        assert resp.status_code == 200
        assert resp.get_json()["email"] == "new@example.com"

    def test_update_password(self, client, registered):
        patch(client, f"/auth/users/{registered}", {"new_password": "newpass99", "current_password": "secret123"})
        login = post(client, "/auth/login", {"email": "alice@example.com", "password": "newpass99"})
        assert login.status_code == 200

    def test_wrong_current_password_returns_409(self, client, registered):
        resp = patch(client, f"/auth/users/{registered}", {"username": "hacker", "current_password": "wrong"})
        assert resp.status_code == 409
        assert "current_password" in resp.get_json()["errors"]

    def test_nonexistent_user_returns_404(self, client):
        resp = patch(client, "/auth/users/9999", {"username": "ghost", "current_password": "x"})
        assert resp.status_code == 404

    def test_duplicate_username_returns_409(self, client, registered):
        post(client, "/auth/register", {"username": "bob", "email": "bob@example.com", "password": "bobpass1"})
        resp = patch(client, f"/auth/users/{registered}", {"username": "bob", "current_password": "secret123"})
        assert resp.status_code == 409
        assert "username" in resp.get_json()["errors"]

    def test_duplicate_email_returns_409(self, client, registered):
        post(client, "/auth/register", {"username": "bob", "email": "bob@example.com", "password": "bobpass1"})
        resp = patch(client, f"/auth/users/{registered}", {"email": "bob@example.com", "current_password": "secret123"})
        assert resp.status_code == 409
        assert "email" in resp.get_json()["errors"]

    def test_missing_current_password_returns_422(self, client, registered):
        resp = patch(client, f"/auth/users/{registered}", {"username": "alice2"})
        assert resp.status_code == 422
        assert "current_password" in resp.get_json()["errors"]

    def test_invalid_email_returns_422(self, client, registered):
        resp = patch(client, f"/auth/users/{registered}", {"email": "notanemail", "current_password": "secret123"})
        assert resp.status_code == 422
        assert "email" in resp.get_json()["errors"]
