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
from automation_framework.reporting.allure_support import attach_failure_screenshot
from automation_framework.reporting.metadata import (
    report_timestamp,
    resolve_test_case_id,
    sanitize_filename,
)
from automation_framework.ui.pages.home_page import HomePage

pytest_plugins = ["automation_framework.reporting.plugin"]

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


def _page_from_item(item: pytest.Item) -> Page | None:
    funcargs = getattr(item, "funcargs", {})
    candidate = funcargs.get("page")
    if isinstance(candidate, Page):
        return candidate
    return None


def _screenshot_directory(item: pytest.Item) -> Path:
    configured_dir = item.config.getoption("screenshot_dir")
    if configured_dir:
        screenshot_dir = Path(configured_dir)
        if not screenshot_dir.is_absolute():
            screenshot_dir = item.config.rootpath / screenshot_dir
        return screenshot_dir
    return item.config.rootpath / "test-results" / "screenshots"


def _capture_failure_screenshot(
    item: pytest.Item,
    report: pytest.TestReport,
) -> None:
    page = _page_from_item(item)
    if page is None or page.is_closed():
        return

    screenshot_dir = _screenshot_directory(item)
    captured_at = datetime.now().astimezone()
    testcase_id = sanitize_filename(resolve_test_case_id(item))
    screenshot_path = screenshot_dir / f"{report_timestamp(captured_at)}_{testcase_id}.png"

    try:
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot_path), full_page=True)
    except (OSError, PlaywrightError) as error:
        report.sections.append(("Failure screenshot capture failed", str(error)))
        return

    item.failure_screenshot_path = screenshot_path
    try:
        attach_failure_screenshot(screenshot_path)
    except (OSError, TypeError, ValueError) as error:
        report.sections.append(("Allure screenshot attachment failed", str(error)))

    report.sections.append(("Failure screenshot", str(screenshot_path)))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[None],
) -> Generator[None, None, None]:
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"report_{report.when}", report)
    if report.when in {"setup", "call"} and report.failed:
        _capture_failure_screenshot(item, report)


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