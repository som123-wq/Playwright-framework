import inspect
from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, Playwright

from automation_framework.api.services.account_services import AccountService
from automation_framework.core.config_reader import ConfigReader
from automation_framework.core.credentials_reader import load_login_cases
from automation_framework.core.settings import Settings
from automation_framework.data.factories.user_factory import (
    build_unique_user,
)
from automation_framework.data.models.login_case import LoginCase
from automation_framework.data.models.user_data import UserData
from automation_framework.ui.pages.home_page import HomePage

_CREDENTIALS_NOT_PROVIDED = (
    "Provide login credentials at runtime with "
    "--login-credentials-file, LOGIN_CREDENTIALS_FILE, or LOGIN_CREDENTIALS."
)


def pytest_addoption(parser: pytest.Parser) -> None:
    framework_options = parser.getgroup("framework")

    framework_options.addoption(
        "--env",
        action="store",
        dest="environment",
        default="qa",
        help="Environment configuration to use. Example:qa",
    )
    framework_options.addoption(
        "--login-credentials-file",
        action="store",
        dest="login_credentials_file",
        default=None,
        help=(
            "Path to a runtime JSON file with valid and invalid login "
            "credentials. Also accepts LOGIN_CREDENTIALS_FILE or "
            "LOGIN_CREDENTIALS. Do not commit this file."
        ),
    )
    framework_options.addoption(
        "--screenshot-dir",
        action="store",
        dest="screenshot_dir",
        default=None,
        help="Directory used to store failure screenshots.",
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[None],
) -> Generator[None, None, None]:
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"report_{report.when}", report)


@pytest.fixture(autouse=True)
def screenshot_on_failure(
    request: pytest.FixtureRequest,
) -> Generator[None, None, None]:
    page: Page | None = None
    if "page" in request.fixturenames:
        try:
            candidate = request.getfixturevalue("page")
        except pytest.FixtureLookupError:
            candidate = None
        if isinstance(candidate, Page):
            page = candidate

    yield

    setup_report = getattr(request.node, "report_setup", None)
    call_report = getattr(request.node, "report_call", None)
    test_failed = any(
        report is not None and report.failed
        for report in (setup_report, call_report)
    )
    if page is None or page.is_closed() or not test_failed:
        return

    configured_dir = request.config.getoption("screenshot_dir")
    if configured_dir:
        screenshot_dir = Path(configured_dir)
        if not screenshot_dir.is_absolute():
            screenshot_dir = request.config.rootpath / screenshot_dir
    else:
        screenshot_dir = request.config.rootpath / "test-results" / "screenshots"

    captured_at = datetime.now().astimezone()
    date_part = f"{captured_at.year:04d}{captured_at.month:02d}{captured_at.day:02d}"
    time_part = (
        f"{captured_at.hour:02d}{captured_at.minute:02d}{captured_at.second:02d}"
    )

    docstring = inspect.getdoc(getattr(request.node, "obj", None)) or ""
    testcase_id = docstring.split(":", maxsplit=1)[0].strip() if docstring else ""
    if not testcase_id:
        testcase_id = request.node.name
    callspec = getattr(request.node, "callspec", None)
    param_id = getattr(callspec, "id", None)
    if param_id and str(param_id) not in testcase_id:
        testcase_id = f"{testcase_id}_{param_id}"

    invalid_characters = '<>:"/\\|?*'
    testcase_id = "".join(
        "_" if character in invalid_characters or ord(character) < 32 else character
        for character in testcase_id
    )
    testcase_id = "_".join(testcase_id.split())

    screenshot_path = screenshot_dir / f"{date_part}_{time_part}_{testcase_id}.png"
    failed_report = call_report or setup_report

    try:
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot_path), full_page=True)
    except (OSError, PlaywrightError) as error:
        if failed_report is not None:
            failed_report.sections.append(
                ("Failure screenshot capture failed", str(error))
            )
        return

    if failed_report is not None:
        failed_report.sections.append(
            ("Failure screenshot", str(screenshot_path))
        )


def _runtime_login_cases(
    config: pytest.Config,
) -> tuple[list[LoginCase], list[LoginCase]] | None:
    cached = getattr(config, "_runtime_login_cases", "unset")
    if cached != "unset":
        return cached

    loaded = load_login_cases(
        config.getoption("login_credentials_file")
    )
    config._runtime_login_cases = loaded
    return loaded


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    needs_valid = "valid_login_case" in metafunc.fixturenames
    needs_invalid = "invalid_login_case" in metafunc.fixturenames
    if not needs_valid and not needs_invalid:
        return

    loaded = _runtime_login_cases(metafunc.config)
    skip_mark = pytest.mark.skip(reason=_CREDENTIALS_NOT_PROVIDED)

    if needs_valid:
        if loaded is None:
            metafunc.parametrize(
                "valid_login_case",
                [pytest.param(None, marks=skip_mark)],
                ids=["credentials-not-provided"],
            )
        else:
            valid_cases, _ = loaded
            metafunc.parametrize(
                "valid_login_case",
                valid_cases,
                ids=[case.case_id for case in valid_cases],
            )

    if needs_invalid:
        if loaded is None:
            metafunc.parametrize(
                "invalid_login_case",
                [pytest.param(None, marks=skip_mark)],
                ids=["credentials-not-provided"],
            )
        else:
            _, invalid_cases = loaded
            metafunc.parametrize(
                "invalid_login_case",
                invalid_cases,
                ids=[case.case_id for case in invalid_cases],
            )

@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> Settings:
    environment = pytestconfig.getoption("environment")

    config_directory = (
        pytestconfig.rootpath/"config"/"environment"
    ) 
    reader = ConfigReader(config_directory)
    return reader.load(environment)

@pytest.fixture(scope="session")
def base_url(settings: Settings) -> str:
    return settings.base_url   

@pytest.fixture
def home_page(page: Page) ->HomePage:
    return HomePage(page)

@pytest.fixture
def unique_user() -> UserData:
    return build_unique_user()

@pytest.fixture
def account_service(
    playwright: Playwright,
    base_url: str,
) -> Generator[AccountService, None, None]:
    request_context = playwright.request.new_context(
        base_url=base_url
    )

    yield AccountService(request_context)

    request_context.dispose()

@pytest.fixture
def managed_user(
    unique_user: UserData,
    account_service: AccountService,
) -> Generator[UserData, None, None]:
    yield unique_user

    account_service.delete_account_if_exists(
        email=unique_user.email,
        password=unique_user.password,
    )   

@pytest.fixture
def registered_user(
    unique_user: UserData,
    account_service: AccountService,
) -> Generator[UserData, None, None]:
    try:
        account_service.create_account(unique_user)
        yield unique_user
    finally:
        account_service.delete_account_if_exists(
            email=unique_user.email,
            password=unique_user.password,
        )    