from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path

from automation_framework.reporting.allure_support import (
    copy_page_allure_results,
    discover_page_names,
    generate_official_allure_report,
    write_environment,
    write_executor,
)
from automation_framework.reporting.metadata import (
    report_folder_name,
    report_timestamp,
    sanitize_filename,
)

_PAGE_REPORT_DIR = re.compile(r"^\d{8}_\d{6}_(?P<page>.+)$")


def _remove_directory(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)


def keep_latest_page_report(reports_root: Path, page_name: str, keep_name: str) -> None:
    page_suffix = sanitize_filename(page_name)
    for path in reports_root.iterdir():
        if not path.is_dir() or path.name in {keep_name, "allure-results"}:
            continue
        match = _PAGE_REPORT_DIR.match(path.name)
        if match and match.group("page") == page_suffix:
            _remove_directory(path)


def keep_latest_allure_results(reports_root: Path, timestamp: str) -> None:
    results_root = reports_root / "allure-results"
    if not results_root.is_dir():
        return
    for path in results_root.iterdir():
        if path.name == timestamp or path.name.startswith(f"{timestamp}_"):
            continue
        if path.is_dir():
            _remove_directory(path)
        elif path.is_file():
            path.unlink()


def generate_page_reports(
    results_dir: Path,
    reports_root: Path,
    generated_at: datetime | None = None,
) -> list[Path]:
    captured_at = generated_at or datetime.now().astimezone()
    generated_reports: list[Path] = []
    timestamp = report_timestamp(captured_at)

    for page_name in discover_page_names(results_dir):
        folder_name = report_folder_name(page_name, captured_at)
        report_dir = reports_root / folder_name
        page_results_dir = reports_root / "allure-results" / f"{timestamp}_{page_name}"
        copy_page_allure_results(results_dir, page_results_dir, page_name)
        write_environment(
            page_results_dir,
            {
                "Page": page_name,
                "ReportName": folder_name,
            },
        )
        write_executor(page_results_dir, folder_name, page_name)
        generated_reports.append(
            generate_official_allure_report(
                page_results_dir,
                report_dir,
                folder_name,
            )
        )
        keep_latest_page_report(reports_root, page_name, folder_name)

    keep_latest_allure_results(reports_root, timestamp)
    return generated_reports
