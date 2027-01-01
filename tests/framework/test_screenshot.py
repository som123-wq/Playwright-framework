import pytest


def test_screenshot_on_failure_fixture_is_registered(
    request: pytest.FixtureRequest,
) -> None:
    assert "screenshot_on_failure" in request.fixturenames
