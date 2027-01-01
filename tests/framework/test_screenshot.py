from conftest import _capture_failure_screenshot


def test_failure_screenshot_capture_is_registered() -> None:
    assert callable(_capture_failure_screenshot)
