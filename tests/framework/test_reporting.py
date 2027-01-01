import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from automation_framework.reporting.allure_support import (
    copy_page_allure_results,
    discover_page_names,
    find_allure_executable,
    generate_official_allure_report,
)
from automation_framework.reporting.generator import generate_page_reports
from automation_framework.reporting.metadata import (
    page_name_for_path,
    report_folder_name,
    resolve_test_case_id,
    resolve_test_case_name,
)


class _CallSpec:
    def __init__(self, param_id: str) -> None:
        self.id = param_id
        self.params = {"search_term": param_id}


class _FakeItem:
    def __init__(
        self,
        path: Path,
        name: str,
        docstring: str = "",
        param_id: str | None = None,
    ) -> None:
        self.path = path
        self.name = name
        self.originalname = name.split("[", maxsplit=1)[0]
        self.obj = type("Case", (), {"__doc__": docstring})
        self.callspec = _CallSpec(param_id) if param_id else None


def _write_result(results_dir: Path, payload: dict) -> None:
    result_path = results_dir / f"{payload['uuid']}-result.json"
    result_path.write_text(json.dumps(payload), encoding="utf-8")


def test_page_name_uses_suite_folder() -> None:
    assert page_name_for_path(Path("tests/products/test_products_page.py")) == "products"
    assert page_name_for_path(Path("tests/cart/test_cart_page.py")) == "cart"
    assert page_name_for_path(Path("tests/auth/test_login.py")) == "login"
    assert page_name_for_path(Path("tests/test_bootstrap_framework.py")) == "home"


def test_case_id_and_name_come_from_docstring() -> None:
    item = _FakeItem(
        Path("tests/products/test_products_page.py"),
        "test_smk_prd_001_user_can_open_products_from_home",
        "SMK-PRD-001: shopper can open a usable Products catalog from Home.",
    )

    assert resolve_test_case_id(item) == "SMK-PRD-001"
    assert (
        resolve_test_case_name(item)
        == "shopper can open a usable Products catalog from Home."
    )


def test_browser_parameter_is_omitted_from_case_id() -> None:
    item = _FakeItem(
        Path("tests/products/test_products_page.py"),
        "test_smk_prd_001_user_can_open_products_from_home[chromium]",
        "SMK-PRD-001: shopper can open a usable Products catalog from Home.",
        param_id="chromium",
    )
    item.callspec.params = {"browser_name": "chromium"}

    assert resolve_test_case_id(item) == "SMK-PRD-001"
    assert (
        resolve_test_case_name(item)
        == "shopper can open a usable Products catalog from Home."
    )


def test_parametrized_case_keeps_runtime_parameter_id() -> None:
    item = _FakeItem(
        Path("tests/products/test_products_page.py"),
        "test_reg_prd_008_011_search_rejects_unmatched_or_unsafe_terms[REG-PRD-008-unknown-term]",
        "REG-PRD-008 and REG-PRD-011: unmatched or special input shows no false matches.",
        param_id="REG-PRD-008-unknown-term",
    )

    assert resolve_test_case_id(item) == (
        "REG-PRD-008 and REG-PRD-011 [REG-PRD-008-unknown-term]"
    )


def test_report_folder_name_uses_runtime_date_time_and_page() -> None:
    moment = datetime(2027, 1, 1, 16, 41, 30, tzinfo=UTC)
    assert report_folder_name("products", moment) == "20270101_164130_products"


def test_allure_results_are_split_into_one_folder_per_page(tmp_path: Path) -> None:
    results_dir = tmp_path / "allure-results"
    results_dir.mkdir()
    failed_screenshot = results_dir / "failed-attachment.png"
    failed_screenshot.write_bytes(b"png-bytes")

    _write_result(
        results_dir,
        {
            "uuid": "passed-1",
            "name": "SMK-PRD-001: shopper can open products",
            "status": "passed",
            "labels": [{"name": "page", "value": "products"}],
            "attachments": [],
        },
    )
    _write_result(
        results_dir,
        {
            "uuid": "failed-1",
            "name": "SMK-PRD-002: shopper can find a known product by search",
            "status": "failed",
            "labels": [{"name": "page", "value": "products"}],
            "attachments": [
                {
                    "name": "Failure screenshot",
                    "source": "failed-attachment.png",
                    "type": "image/png",
                }
            ],
        },
    )
    _write_result(
        results_dir,
        {
            "uuid": "cart-1",
            "name": "SMK-CRT-001: shopper can open an empty Cart",
            "status": "passed",
            "labels": [{"name": "page", "value": "cart"}],
            "attachments": [],
        },
    )

    assert discover_page_names(results_dir) == ["cart", "products"]

    products_dir = tmp_path / "products-results"
    copy_page_allure_results(results_dir, products_dir, "products")
    copied_results = list(products_dir.glob("*-result.json"))
    assert len(copied_results) == 2
    assert (products_dir / "failed-attachment.png").read_bytes() == b"png-bytes"
    assert not (products_dir / "cart-1-result.json").exists()


@pytest.mark.skipif(
    find_allure_executable() is None,
    reason="Allure commandline is required to generate official Allure reports.",
)
def test_page_allure_reports_are_generated(tmp_path: Path) -> None:
    results_dir = tmp_path / "allure-results"
    reports_root = tmp_path / "test_reports"
    results_dir.mkdir()

    _write_result(
        results_dir,
        {
            "uuid": "passed-1",
            "historyId": "passed-1",
            "testCaseId": "passed-1",
            "name": "SMK-PRD-001: shopper can open products",
            "fullName": "tests.products.test_products_page#test_smk_prd_001",
            "status": "passed",
            "stage": "finished",
            "start": 1000,
            "stop": 2500,
            "labels": [
                {"name": "page", "value": "products"},
                {"name": "feature", "value": "products"},
            ],
            "attachments": [],
        },
    )
    failed_screenshot = results_dir / "failed-attachment.png"
    failed_screenshot.write_bytes(
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    _write_result(
        results_dir,
        {
            "uuid": "failed-1",
            "historyId": "failed-1",
            "testCaseId": "failed-1",
            "name": "SMK-PRD-002: shopper can find a known product by search",
            "fullName": "tests.products.test_products_page#test_smk_prd_002",
            "status": "failed",
            "stage": "finished",
            "start": 3000,
            "stop": 5200,
            "labels": [
                {"name": "page", "value": "products"},
                {"name": "feature", "value": "products"},
            ],
            "attachments": [
                {
                    "name": "Failure screenshot",
                    "source": "failed-attachment.png",
                    "type": "image/png",
                }
            ],
        },
    )
    _write_result(
        results_dir,
        {
            "uuid": "cart-1",
            "historyId": "cart-1",
            "testCaseId": "cart-1",
            "name": "SMK-CRT-001: shopper can open an empty Cart",
            "fullName": "tests.cart.test_cart_page#test_smk_crt_001",
            "status": "passed",
            "stage": "finished",
            "start": 1000,
            "stop": 1800,
            "labels": [
                {"name": "page", "value": "cart"},
                {"name": "feature", "value": "cart"},
            ],
            "attachments": [],
        },
    )

    generated_at = datetime(2027, 1, 1, 16, 41, 30, tzinfo=UTC)
    generated = generate_page_reports(results_dir, reports_root, generated_at)

    products_report = reports_root / "20270101_164130_products" / "index.html"
    cart_report = reports_root / "20270101_164130_cart" / "index.html"
    assert products_report in generated
    assert cart_report in generated
    assert products_report.is_file()
    assert cart_report.is_file()
    assert (reports_root / "20270101_164130_products" / "widgets" / "summary.json").is_file()
    summary = json.loads(
        (reports_root / "20270101_164130_products" / "widgets" / "summary.json").read_text(
            encoding="utf-8"
        )
    )
    assert summary["statistic"]["passed"] == 1
    assert summary["statistic"]["failed"] == 1
    assert summary["statistic"]["total"] == 2
    page_reports = [
        path.name
        for path in reports_root.iterdir()
        if path.is_dir() and path.name != "allure-results"
    ]
    assert sorted(page_reports) == [
        "20270101_164130_cart",
        "20270101_164130_products",
    ]


@pytest.mark.skipif(
    find_allure_executable() is None,
    reason="Allure commandline is required to generate official Allure reports.",
)
def test_new_page_run_replaces_the_previous_page_report(tmp_path: Path) -> None:
    results_dir = tmp_path / "allure-results"
    reports_root = tmp_path / "test_reports"
    results_dir.mkdir()
    previous_report = reports_root / "20270101_100000_products"
    previous_report.mkdir(parents=True)
    (previous_report / "index.html").write_text("old", encoding="utf-8")

    _write_result(
        results_dir,
        {
            "uuid": "passed-1",
            "historyId": "passed-1",
            "testCaseId": "passed-1",
            "name": "SMK-PRD-001: shopper can open products",
            "fullName": "tests.products.test_products_page#test_smk_prd_001",
            "status": "passed",
            "stage": "finished",
            "start": 1000,
            "stop": 2500,
            "labels": [
                {"name": "page", "value": "products"},
                {"name": "feature", "value": "products"},
            ],
            "attachments": [],
        },
    )
    _write_result(
        results_dir,
        {
            "uuid": "passed-2",
            "historyId": "passed-2",
            "testCaseId": "passed-2",
            "name": "SMK-PRD-002: shopper can find a known product by search",
            "fullName": "tests.products.test_products_page#test_smk_prd_002",
            "status": "passed",
            "stage": "finished",
            "start": 2600,
            "stop": 4000,
            "labels": [
                {"name": "page", "value": "products"},
                {"name": "feature", "value": "products"},
            ],
            "attachments": [],
        },
    )

    generated = generate_page_reports(
        results_dir,
        reports_root,
        datetime(2027, 1, 1, 16, 41, 30, tzinfo=UTC),
    )

    assert generated == [reports_root / "20270101_164130_products" / "index.html"]
    assert not previous_report.exists()
    summary = json.loads(
        (reports_root / "20270101_164130_products" / "widgets" / "summary.json").read_text(
            encoding="utf-8"
        )
    )
    assert summary["statistic"]["total"] == 2
    assert summary["statistic"]["passed"] == 2


def test_reporting_plugin_is_registered(request: pytest.FixtureRequest) -> None:
    assert request.config.pluginmanager.hasplugin(
        "automation_framework.reporting.plugin"
    ) or request.config.pluginmanager.hasplugin("automation_framework_reporting")


def test_allure_generate_requires_commandline(tmp_path: Path) -> None:
    if find_allure_executable() is not None:
        report = generate_official_allure_report
        assert callable(report)
        return
    with pytest.raises(FileNotFoundError):
        generate_official_allure_report(tmp_path, tmp_path / "report", "sample")
