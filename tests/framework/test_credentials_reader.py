import json
from pathlib import Path

import pytest

from automation_framework.core.credentials_reader import (
    CredentialsError,
    load_login_cases,
)
from automation_framework.data.models.login_case import LoginCase
from automation_framework.data.models.user_data import LoginCredentials


def _write_credentials(path: Path, payload: dict) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_load_login_cases_reads_multiple_runtime_users(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LOGIN_CREDENTIALS", raising=False)
    monkeypatch.delenv("LOGIN_CREDENTIALS_FILE", raising=False)

    credentials_file = _write_credentials(
        tmp_path / "login-credentials.json",
        {
            "valid": [
                {
                    "id": "primary-user",
                    "name": "Primary User",
                    "email": "primary@example.com",
                    "password": "runtime-secret-1",
                },
                {
                    "id": "secondary-user",
                    "name": "Secondary User",
                    "email": "secondary@example.com",
                    "password": "runtime-secret-2",
                },
            ],
            "invalid": [
                {
                    "id": "wrong-password",
                    "email": "primary@example.com",
                    "password": "wrong-secret",
                },
                {
                    "id": "unknown-email",
                    "email": "missing@example.com",
                    "password": "any-secret",
                },
            ],
        },
    )

    loaded = load_login_cases(str(credentials_file))

    assert loaded is not None
    valid_cases, invalid_cases = loaded
    assert [case.case_id for case in valid_cases] == [
        "primary-user",
        "secondary-user",
    ]
    assert [case.case_id for case in invalid_cases] == [
        "wrong-password",
        "unknown-email",
    ]
    assert valid_cases[0].name == "Primary User"


def test_load_login_cases_returns_none_when_not_provided(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LOGIN_CREDENTIALS", raising=False)
    monkeypatch.delenv("LOGIN_CREDENTIALS_FILE", raising=False)

    assert load_login_cases() is None


def test_login_case_repr_hides_secrets() -> None:
    login_case = LoginCase(
        case_id="primary-user",
        email="primary@example.com",
        password="runtime-secret",
        name="Primary User",
    )
    credentials = LoginCredentials(
        email="primary@example.com",
        password="runtime-secret",
    )

    assert "runtime-secret" not in repr(login_case)
    assert "primary@example.com" not in repr(login_case)
    assert "runtime-secret" not in repr(credentials)
    assert "primary@example.com" not in repr(credentials)


def test_missing_password_error_does_not_echo_secrets(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LOGIN_CREDENTIALS", raising=False)
    monkeypatch.delenv("LOGIN_CREDENTIALS_FILE", raising=False)

    credentials_file = _write_credentials(
        tmp_path / "login-credentials.json",
        {
            "valid": [
                {
                    "id": "primary-user",
                    "name": "Primary User",
                    "email": "primary@example.com",
                }
            ],
            "invalid": [
                {
                    "id": "unknown-email",
                    "email": "missing@example.com",
                    "password": "any-secret",
                }
            ],
        },
    )

    with pytest.raises(CredentialsError, match="password") as error:
        load_login_cases(str(credentials_file))

    assert "primary@example.com" not in str(error.value)
    assert "any-secret" not in str(error.value)
