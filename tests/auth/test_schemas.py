import pytest
from auth.schemas import RegisterSchema, LoginSchema, UpdateUserSchema


class TestRegisterSchema:
    def test_valid(self):
        s = RegisterSchema.from_dict({"username": "alice", "email": "alice@example.com", "password": "secret1"})
        assert s.username == "alice"
        assert s.email == "alice@example.com"
        assert s.password == "secret1"

    def test_strips_username(self):
        s = RegisterSchema.from_dict({"username": "  bob  ", "email": "b@b.com", "password": "abcdef"})
        assert s.username == "bob"

    def test_strips_email(self):
        s = RegisterSchema.from_dict({"username": "bob", "email": "  b@b.com  ", "password": "abcdef"})
        assert s.email == "b@b.com"

    def test_missing_username_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"email": "a@b.com", "password": "abc123"})
        assert "username" in exc.value.args[0]

    def test_empty_username_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "", "email": "a@b.com", "password": "abc123"})
        assert "username" in exc.value.args[0]

    def test_whitespace_username_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "   ", "email": "a@b.com", "password": "abc123"})
        assert "username" in exc.value.args[0]

    def test_too_long_username_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "x" * 81, "email": "a@b.com", "password": "abc123"})
        assert "username" in exc.value.args[0]

    def test_missing_email_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "alice", "password": "abc123"})
        assert "email" in exc.value.args[0]

    def test_no_at_email_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "alice", "email": "notanemail", "password": "abc123"})
        assert "email" in exc.value.args[0]

    def test_too_long_email_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "alice", "email": "a@" + "b" * 120, "password": "abc123"})
        assert "email" in exc.value.args[0]

    def test_password_too_short_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "alice", "email": "a@b.com", "password": "abc"})
        assert "password" in exc.value.args[0]

    def test_password_too_long_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "alice", "email": "a@b.com", "password": "x" * 73})
        assert "password" in exc.value.args[0]

    def test_empty_body_collects_all_errors(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({})
        errors = exc.value.args[0]
        assert "username" in errors and "email" in errors and "password" in errors

    def test_none_body_raises(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict(None)
        assert len(exc.value.args[0]) >= 1

    def test_multi_field_collects_all_errors(self):
        with pytest.raises(ValueError) as exc:
            RegisterSchema.from_dict({"username": "", "email": "bad", "password": "ab"})
        errors = exc.value.args[0]
        assert "username" in errors and "email" in errors and "password" in errors


class TestLoginSchema:
    def test_valid(self):
        s = LoginSchema.from_dict({"email": "alice@example.com", "password": "secret1"})
        assert s.email == "alice@example.com" and s.password == "secret1"

    def test_missing_email_raises(self):
        with pytest.raises(ValueError) as exc:
            LoginSchema.from_dict({"password": "abc123"})
        assert "email" in exc.value.args[0]

    def test_no_at_email_raises(self):
        with pytest.raises(ValueError) as exc:
            LoginSchema.from_dict({"email": "notanemail", "password": "abc123"})
        assert "email" in exc.value.args[0]

    def test_missing_password_raises(self):
        with pytest.raises(ValueError) as exc:
            LoginSchema.from_dict({"email": "a@b.com"})
        assert "password" in exc.value.args[0]

    def test_empty_password_raises(self):
        with pytest.raises(ValueError) as exc:
            LoginSchema.from_dict({"email": "a@b.com", "password": ""})
        assert "password" in exc.value.args[0]

    def test_both_invalid_collects_all_errors(self):
        with pytest.raises(ValueError) as exc:
            LoginSchema.from_dict({"email": "bad", "password": ""})
        errors = exc.value.args[0]
        assert "email" in errors and "password" in errors


class TestUpdateUserSchema:
    def _s(self, **kwargs):
        return UpdateUserSchema.from_dict({"current_password": "secret123", **kwargs})

    def test_valid_only_current_password(self):
        s = self._s()
        assert s.current_password == "secret123"
        assert s.username is None and s.email is None and s.new_password is None

    def test_valid_all_fields(self):
        s = self._s(username="bob", email="bob@example.com", new_password="newpass1")
        assert s.username == "bob" and s.email == "bob@example.com" and s.new_password == "newpass1"

    def test_missing_current_password_raises(self):
        with pytest.raises(ValueError) as exc:
            UpdateUserSchema.from_dict({"username": "bob"})
        assert "current_password" in exc.value.args[0]

    def test_empty_current_password_raises(self):
        with pytest.raises(ValueError) as exc:
            UpdateUserSchema.from_dict({"current_password": ""})
        assert "current_password" in exc.value.args[0]

    def test_username_too_long_raises(self):
        with pytest.raises(ValueError) as exc:
            self._s(username="x" * 81)
        assert "username" in exc.value.args[0]

    def test_email_without_at_raises(self):
        with pytest.raises(ValueError) as exc:
            self._s(email="notanemail")
        assert "email" in exc.value.args[0]

    def test_new_password_too_short_raises(self):
        with pytest.raises(ValueError) as exc:
            self._s(new_password="abc")
        assert "new_password" in exc.value.args[0]

    def test_new_password_too_long_raises(self):
        with pytest.raises(ValueError) as exc:
            self._s(new_password="x" * 73)
        assert "new_password" in exc.value.args[0]

    def test_multi_field_collects_all_errors(self):
        with pytest.raises(ValueError) as exc:
            UpdateUserSchema.from_dict({"email": "bad", "new_password": "ab"})
        errors = exc.value.args[0]
        assert "current_password" in errors and "email" in errors and "new_password" in errors

    def test_strips_whitespace(self):
        s = self._s(username="  bob  ", email="  bob@example.com  ")
        assert s.username == "bob" and s.email == "bob@example.com"

    def test_whitespace_only_username_is_none(self):
        assert self._s(username="   ").username is None
