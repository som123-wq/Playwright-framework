from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import allure

from automation_framework.reporting.metadata import (
    page_name_for_item,
    resolve_test_case_id,
    resolve_test_case_name,
)

PAGE_LABEL = "page"
TESTCASE_ID_LABEL = "testcase_id"
TESTCASE_NAME_LABEL = "testcase_name"
_REPO_ROOT = Path(__file__).resolve().parents[3]


def apply_allure_labels(item: object) -> None:
    page_name = page_name_for_item(item)
    case_id = resolve_test_case_id(item)
    case_name = resolve_test_case_name(item)

    allure.dynamic.parent_suite(page_name)
    allure.dynamic.suite(page_name)
    allure.dynamic.feature(page_name)
    allure.dynamic.id(case_id)
    allure.dynamic.label(PAGE_LABEL, page_name)
    allure.dynamic.label(TESTCASE_ID_LABEL, case_id)
    allure.dynamic.label(TESTCASE_NAME_LABEL, case_name)


def apply_allure_title(item: object) -> None:
    case_id = resolve_test_case_id(item)
    case_name = resolve_test_case_name(item)
    allure.dynamic.title(f"{case_id}: {case_name}")
    allure.dynamic.description(case_name)


def attach_failure_screenshot(screenshot_path: Path) -> None:
    allure.attach.file(
        str(screenshot_path),
        name="Failure screenshot",
        attachment_type=allure.attachment_type.PNG,
    )


def _labels(result: dict) -> dict[str, str]:
    labels: dict[str, str] = {}
    for label in result.get("labels", []):
        name = label.get("name")
        value = label.get("value")
        if isinstance(name, str) and isinstance(value, str) and name not in labels:
            labels[name] = value
    return labels


def page_name_from_result(payload: dict) -> str:
    labels = _labels(payload)
    return (
        labels.get(PAGE_LABEL)
        or labels.get("feature")
        or labels.get("parentSuite")
        or "framework"
    )


def discover_page_names(results_dir: Path) -> list[str]:
    if not results_dir.is_dir():
        return []

    pages: set[str] = set()
    for result_path in results_dir.glob("*-result.json"):
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        pages.add(page_name_from_result(payload))
    return sorted(pages)


def write_environment(results_dir: Path, values: dict[str, str]) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"{key}={value}" for key, value in values.items()]
    (results_dir / "environment.properties").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def write_executor(results_dir: Path, report_name: str, page_name: str) -> None:
    payload = {
        "name": page_name,
        "type": "pytest",
        "reportName": report_name,
        "buildName": report_name,
    }
    (results_dir / "executor.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )


def copy_page_allure_results(
    source_dir: Path,
    destination_dir: Path,
    page_name: str,
) -> None:
    destination_dir.mkdir(parents=True, exist_ok=True)
    environment = source_dir / "environment.properties"
    if environment.is_file():
        shutil.copy2(environment, destination_dir / environment.name)

    copied_uuids: set[str] = set()
    for result_path in source_dir.glob("*-result.json"):
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        if page_name_from_result(payload) != page_name:
            continue

        shutil.copy2(result_path, destination_dir / result_path.name)
        if payload.get("uuid"):
            copied_uuids.add(str(payload["uuid"]))
        attachments = list(payload.get("attachments", []))
        for step in payload.get("steps", []):
            attachments.extend(step.get("attachments", []))
        for attachment in attachments:
            source_name = attachment.get("source")
            if not source_name:
                continue
            source_file = source_dir / str(source_name)
            if source_file.is_file():
                shutil.copy2(source_file, destination_dir / source_file.name)

    for container_path in source_dir.glob("*-container.json"):
        payload = json.loads(container_path.read_text(encoding="utf-8"))
        children = {str(child) for child in payload.get("children", [])}
        if copied_uuids.isdisjoint(children):
            continue
        shutil.copy2(container_path, destination_dir / container_path.name)
        for fixture_result in [*payload.get("befores", []), *payload.get("afters", [])]:
            for attachment in fixture_result.get("attachments", []):
                source_name = attachment.get("source")
                if not source_name:
                    continue
                source_file = source_dir / str(source_name)
                if source_file.is_file():
                    shutil.copy2(source_file, destination_dir / source_file.name)


def _portable_java_home() -> Path | None:
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidate = Path(java_home)
        if (candidate / "bin" / "java.exe").is_file() or (candidate / "bin" / "java").is_file():
            return candidate

    portable = _REPO_ROOT / "tools" / "jdk"
    if (portable / "bin" / "java.exe").is_file() or (portable / "bin" / "java").is_file():
        return portable
    return None


def find_allure_executable() -> Path | None:
    discovered = shutil.which("allure")
    if discovered:
        return Path(discovered)

    allure_home = os.environ.get("ALLURE_HOME")
    candidates = []
    if allure_home:
        candidates.extend(
            [
                Path(allure_home) / "bin" / "allure.bat",
                Path(allure_home) / "bin" / "allure",
            ]
        )
    candidates.extend(
        [
            _REPO_ROOT / "tools" / "allure" / "bin" / "allure.bat",
            _REPO_ROOT / "tools" / "allure" / "bin" / "allure",
        ]
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def generate_official_allure_report(
    results_dir: Path,
    output_dir: Path,
    report_name: str,
) -> Path:
    allure_executable = find_allure_executable()
    if allure_executable is None:
        raise FileNotFoundError(
            "Allure commandline was not found. Install Allure or place it in tools/allure."
        )

    environment = os.environ.copy()
    java_home = _portable_java_home()
    if java_home is not None:
        environment["JAVA_HOME"] = str(java_home)
        environment["PATH"] = str(java_home / "bin") + os.pathsep + environment.get("PATH", "")

    completed = subprocess.run(
        [
            str(allure_executable),
            "generate",
            str(results_dir),
            "-o",
            str(output_dir),
            "--clean",
            "--name",
            report_name,
        ],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    if completed.returncode != 0:
        details = (completed.stderr or completed.stdout or "Allure generate failed").strip()
        raise RuntimeError(details)

    report_index = output_dir / "index.html"
    if not report_index.is_file():
        raise FileNotFoundError(f"Allure report was not created: {report_index}")
    return report_index
