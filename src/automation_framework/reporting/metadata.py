from __future__ import annotations

import inspect
import re
from datetime import datetime
from pathlib import Path

_CASE_ID_PREFIX = re.compile(
    r"^(?P<ids>(?:SMK|REG)-[A-Z]+-\d+(?:\s*(?:,|and)\s*(?:SMK|REG)-[A-Z]+-\d+)*)\s*:\s*(?P<name>.+)$",
    re.IGNORECASE | re.DOTALL,
)
_FUNCTION_CASE_ID = re.compile(
    r"^test_(?P<kind>smk|reg)_(?P<area>[a-z]+)_(?P<numbers>\d+(?:_\d+)*)(?:_|$)",
    re.IGNORECASE,
)
_UNSAFE_FILENAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_PAGE_ALIASES = {
    "auth": "login",
    "products": "products",
    "cart": "cart",
    "framework": "framework",
}
_BROWSER_PARAMS = {"browser", "browser_name"}


def sanitize_filename(value: str) -> str:
    cleaned = _UNSAFE_FILENAME.sub("_", value.strip())
    cleaned = "_".join(cleaned.split())
    return cleaned or "unnamed"


def report_timestamp(moment: datetime | None = None) -> str:
    captured_at = moment or datetime.now().astimezone()
    return (
        f"{captured_at.year:04d}{captured_at.month:02d}{captured_at.day:02d}"
        f"_{captured_at.hour:02d}{captured_at.minute:02d}{captured_at.second:02d}"
    )


def report_folder_name(page_name: str, moment: datetime | None = None) -> str:
    return f"{report_timestamp(moment)}_{sanitize_filename(page_name)}"


def _item_function_name(item: object) -> str:
    original_name = getattr(item, "originalname", None)
    if original_name:
        return str(original_name)
    return str(getattr(item, "name", "unnamed_test"))


def _item_docstring(item: object) -> str:
    function = getattr(item, "obj", None)
    return inspect.getdoc(function) or ""


def _param_id(item: object) -> str | None:
    callspec = getattr(item, "callspec", None)
    if callspec is None:
        return None

    params = getattr(callspec, "params", {}) or {}
    business_params = [
        name for name in params if name not in _BROWSER_PARAMS
    ]
    if not business_params:
        return None

    param_id = getattr(callspec, "id", None)
    if not param_id:
        return None

    normalized = str(param_id)
    browser_name = params.get("browser_name")
    if browser_name and normalized.startswith(f"{browser_name}-"):
        normalized = normalized[len(str(browser_name)) + 1 :]
    return normalized or None


def resolve_test_case_id(item: object) -> str:
    docstring = _item_docstring(item)
    match = _CASE_ID_PREFIX.match(docstring.strip())
    if match:
        case_id = " ".join(match.group("ids").split())
    else:
        function_name = _item_function_name(item)
        function_match = _FUNCTION_CASE_ID.match(function_name)
        if function_match:
            kind = function_match.group("kind").upper()
            area = function_match.group("area").upper()
            numbers = function_match.group("numbers").replace("_", "-")
            case_id = f"{kind}-{area}-{numbers}"
        else:
            case_id = function_name

    param_id = _param_id(item)
    if param_id and param_id not in case_id:
        case_id = f"{case_id} [{param_id}]"
    return case_id


def resolve_test_case_name(item: object) -> str:
    docstring = _item_docstring(item).strip()
    match = _CASE_ID_PREFIX.match(docstring)
    if match:
        name = " ".join(match.group("name").split())
    elif docstring:
        name = " ".join(docstring.split())
    else:
        function_name = _item_function_name(item)
        name = function_name.removeprefix("test_").replace("_", " ")

    param_id = _param_id(item)
    if param_id:
        return f"{name} [{param_id}]"
    return name


def page_name_for_path(test_path: Path) -> str:
    parts = [part.lower() for part in test_path.parts]
    if "tests" in parts:
        tests_index = parts.index("tests")
        remainder = parts[tests_index + 1 :]
        if len(remainder) >= 2:
            folder = remainder[0]
            return _PAGE_ALIASES.get(folder, sanitize_filename(folder))

    stem = test_path.stem.lower()
    if "bootstrap" in stem:
        return "home"
    page_match = re.match(r"test_(.+)_page$", stem)
    if page_match:
        return sanitize_filename(page_match.group(1))
    if stem.startswith("test_"):
        return sanitize_filename(stem.removeprefix("test_"))
    return "framework"


def page_name_for_item(item: object) -> str:
    path = getattr(item, "path", None)
    if path is None:
        fspath = getattr(item, "fspath", None)
        path = Path(str(fspath)) if fspath is not None else Path("framework")
    return page_name_for_path(Path(str(path)))
