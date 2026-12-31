from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from automation_framework.data.models.login_case import LoginCase


class CredentialsError(ValueError):
    """Raised when runtime login credentials cannot be loaded safely."""


def load_login_cases(
    credentials_file: str | None = None,
) -> tuple[list[LoginCase], list[LoginCase]] | None:
    raw_config = _read_raw_credentials(credentials_file)
    if raw_config is None:
        return None

    valid_cases = _parse_cases(
        raw_config.get("valid"),
        group_name="valid",
        require_name=True,
    )
    invalid_cases = _parse_cases(
        raw_config.get("invalid"),
        group_name="invalid",
        require_name=False,
    )
    return valid_cases, invalid_cases


def _read_raw_credentials(
    credentials_file: str | None,
) -> dict[str, Any] | None:
    file_path = credentials_file or os.environ.get("LOGIN_CREDENTIALS_FILE")
    inline_json = os.environ.get("LOGIN_CREDENTIALS")

    if file_path:
        path = Path(file_path)
        if not path.is_file():
            raise CredentialsError(
                f"Login credentials file not found: {path}"
            )
        try:
            with path.open(encoding="utf-8") as credentials_handle:
                raw_config = json.load(credentials_handle)
        except json.JSONDecodeError as exc:
            raise CredentialsError(
                "Login credentials file is not valid JSON"
            ) from exc
        return _require_object(raw_config, source=str(path))

    if inline_json:
        try:
            raw_config = json.loads(inline_json)
        except json.JSONDecodeError as exc:
            raise CredentialsError(
                "LOGIN_CREDENTIALS is not valid JSON"
            ) from exc
        return _require_object(raw_config, source="LOGIN_CREDENTIALS")

    return None


def _require_object(raw_config: Any, *, source: str) -> dict[str, Any]:
    if not isinstance(raw_config, dict):
        raise CredentialsError(
            f"Login credentials from {source} must be a JSON object"
        )
    return raw_config


def _parse_cases(
    raw_cases: Any,
    *,
    group_name: str,
    require_name: bool,
) -> list[LoginCase]:
    if not isinstance(raw_cases, list) or not raw_cases:
        raise CredentialsError(
            f"Login credentials '{group_name}' must be a non-empty list"
        )

    parsed_cases: list[LoginCase] = []
    seen_ids: set[str] = set()

    for index, raw_case in enumerate(raw_cases, start=1):
        parsed_case = _parse_case(
            raw_case,
            group_name=group_name,
            index=index,
            require_name=require_name,
        )
        if parsed_case.case_id in seen_ids:
            raise CredentialsError(
                f"Duplicate login case id in '{group_name}': "
                f"{parsed_case.case_id}"
            )
        seen_ids.add(parsed_case.case_id)
        parsed_cases.append(parsed_case)

    return parsed_cases


def _parse_case(
    raw_case: Any,
    *,
    group_name: str,
    index: int,
    require_name: bool,
) -> LoginCase:
    location = f"{group_name}[{index}]"
    if not isinstance(raw_case, dict):
        raise CredentialsError(
            f"Login credentials {location} must be a JSON object"
        )

    case_id = _required_text(raw_case, "id", location)
    email = _required_text(raw_case, "email", location, case_id=case_id)
    password = _required_text(raw_case, "password", location, case_id=case_id)

    name: str | None = None
    if require_name:
        name = _required_text(raw_case, "name", location, case_id=case_id)
    elif isinstance(raw_case.get("name"), str) and raw_case["name"].strip():
        name = raw_case["name"].strip()

    return LoginCase(
        case_id=case_id,
        email=email,
        password=password,
        name=name,
    )


def _required_text(
    raw_case: dict[str, Any],
    field_name: str,
    location: str,
    case_id: str | None = None,
) -> str:
    value = raw_case.get(field_name)
    if not isinstance(value, str) or not value.strip():
        case_label = f" '{case_id}'" if case_id else ""
        raise CredentialsError(
            f"Login credentials {location}{case_label} "
            f"must include a non-empty '{field_name}'"
        )
    return value.strip()
