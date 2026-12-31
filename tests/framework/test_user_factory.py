from automation_framework.data.factories.user_factory import build_unique_user


def test_build_unique_user_creates_unique_emails() -> None:
    users = [build_unique_user() for _ in range(5)]

    emails = {user.email for user in users}

    assert len(emails) == 5
    assert all(email.startswith("qa-") for email in emails)
    assert all(email.endswith("@example.com") for email in emails)