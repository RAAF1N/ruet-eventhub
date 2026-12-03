from unittest.mock import MagicMock

import pytest

from app.models.user import User
from app.services.auth_service import AuthService


def test_register_hashes_password_and_saves_user():
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = None
    user_repo.create.side_effect = lambda user: user

    service = AuthService(user_repo)
    user = service.register("Rafin", "rafin@ruet.ac.bd", "secret123", "student")

    assert user.name == "Rafin"
    assert user.email == "rafin@ruet.ac.bd"
    assert user.role == "student"
    assert user.password_hash != "secret123"
    assert user.check_password("secret123") is True
    user_repo.create.assert_called_once()


def test_register_rejects_duplicate_email():
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = MagicMock(spec=User)

    service = AuthService(user_repo)
    with pytest.raises(ValueError, match="Email already registered"):
        service.register("Rafin", "rafin@ruet.ac.bd", "secret123", "student")

    user_repo.create.assert_not_called()


def test_register_rejects_invalid_role():
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = None

    service = AuthService(user_repo)
    with pytest.raises(ValueError, match="Role must be student or organizer"):
        service.register("Rafin", "rafin@ruet.ac.bd", "secret123", "admin")

    user_repo.create.assert_not_called()


def test_authenticate_returns_user_for_valid_credentials():
    stored_user = User(name="Rafin", email="rafin@ruet.ac.bd", role="student")
    stored_user.set_password("secret123")

    user_repo = MagicMock()
    user_repo.get_by_email.return_value = stored_user

    service = AuthService(user_repo)
    result = service.authenticate("rafin@ruet.ac.bd", "secret123")

    assert result is stored_user


def test_authenticate_returns_none_for_wrong_password():
    stored_user = User(name="Rafin", email="rafin@ruet.ac.bd", role="student")
    stored_user.set_password("secret123")

    user_repo = MagicMock()
    user_repo.get_by_email.return_value = stored_user

    service = AuthService(user_repo)
    assert service.authenticate("rafin@ruet.ac.bd", "wrongpass") is None


def test_authenticate_returns_none_for_unknown_email():
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = None

    service = AuthService(user_repo)
    assert service.authenticate("missing@ruet.ac.bd", "secret123") is None
