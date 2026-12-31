import pytest
from collections.abc import Generator
from automation_framework.api.services.account_services import AccountService
from automation_framework.core.config_reader import ConfigReader
from automation_framework.core.credentials_reader import load_login_cases
from automation_framework.core.settings import Settings
from playwright.sync_api import Page, Playwright
from automation_framework.ui.pages.home_page import HomePage
from automation_framework.data.factories.user_factory import (
    build_unique_user,
)
from automation_framework.data.models.login_case import LoginCase
from automation_framework.data.models.user_data import UserData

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