from __future__ import annotations

from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest

from automation_framework.reporting.allure_support import (
    apply_allure_labels,
    apply_allure_title,
    write_environment,
)
from automation_framework.reporting.generator import generate_page_reports
from automation_framework.reporting.metadata import report_timestamp


def pytest_addoption(parser: pytest.Parser) -> None:
    reporting = parser.getgroup("reporting")
    reporting.addoption(
        "--report-dir",
        action="store",
        dest="report_dir",
        default=None,
        help="Directory used to store generated Allure page reports.",
    )


def _reports_root(config: pytest.Config) -> Path:
    configured = config.getoption("report_dir")
    if configured:
        reports_root = Path(configured)
        if not reports_root.is_absolute():
            reports_root = config.rootpath / reports_root
        return reports_root
    return config.rootpath / "test_reports"


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    generated_at = datetime.now().astimezone()
    reports_root = _reports_root(config)
    reports_root.mkdir(parents=True, exist_ok=True)

    timestamp = report_timestamp(generated_at)
    allure_results_dir = reports_root / "allure-results" / timestamp
    if not config.getoption("allure_report_dir"):
        config.option.allure_report_dir = str(allure_results_dir)

    config._page_report_generated_at = generated_at
    config._page_reports_root = reports_root
    config._page_allure_results_dir = Path(config.option.allure_report_dir)


def pytest_sessionstart(session: pytest.Session) -> None:
    results_dir = getattr(session.config, "_page_allure_results_dir", None)
    if results_dir is None:
        return
    environment = session.config.getoption("environment", default="qa")
    write_environment(
        Path(results_dir),
        {
            "Environment": str(environment),
            "ReportsRoot": str(session.config._page_reports_root),
        },
    )


def pytest_runtest_setup(item: pytest.Item) -> None:
    apply_allure_labels(item)
    apply_allure_title(item)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_call(item: pytest.Item) -> None:
    # Allure resets the test title after setup, so restore it before the test body.
    apply_allure_title(item)


@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[None],
) -> Generator[None, None, None]:
    outcome = yield
    report = outcome.get_result()
    if report.when == "setup" and report.failed:
        apply_allure_title(item)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if hasattr(session.config, "workerinput"):
        return

    results_dir = getattr(session.config, "_page_allure_results_dir", None)
    reports_root = getattr(session.config, "_page_reports_root", None)
    generated_at = getattr(session.config, "_page_report_generated_at", None)
    if results_dir is None or reports_root is None:
        return

    try:
        generated = generate_page_reports(
            Path(results_dir),
            Path(reports_root),
            generated_at=generated_at,
        )
    except (FileNotFoundError, RuntimeError, OSError) as error:
        session.config._generated_page_reports = []
        session.config._page_report_error = str(error)
        return

    session.config._generated_page_reports = generated


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter,
    exitstatus: int,
    config: pytest.Config,
) -> None:
    report_error = getattr(config, "_page_report_error", None)
    generated = getattr(config, "_generated_page_reports", None)
    if report_error:
        terminalreporter.write_sep("=", "allure reports")
        terminalreporter.write_line(f"Allure report generation failed: {report_error}")
        return
    if not generated:
        return
    terminalreporter.write_sep("=", "allure reports")
    for report_path in generated:
        terminalreporter.write_line(str(report_path))
