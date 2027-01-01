"""Allure reporting for page-level test runs."""

from automation_framework.reporting.generator import generate_page_reports
from automation_framework.reporting.metadata import (
    page_name_for_item,
    report_folder_name,
    resolve_test_case_id,
    resolve_test_case_name,
)

__all__ = [
    "generate_page_reports",
    "page_name_for_item",
    "report_folder_name",
    "resolve_test_case_id",
    "resolve_test_case_name",
]
