from uuid import uuid4

from automation_framework.data.models.user_data import (UserData, AddressData)


def build_unique_user() -> UserData:
    unique_id = uuid4().hex[:12]

    address = AddressData(
        first_name="Som",
        last_name="Bandil",
        company="QA Automation",
        address_line_1="123 Test Street",
        address_line_2="Automation Layout",
        city="Bengaluru",
        state="Karnataka",
        country="India",
        postal_code="560001",
        mobile_number="9876543210",
    )

    return UserData(
        name=f"qa-user-{unique_id[:8]}",
        email=f"qa-{unique_id}@example.com",
        password="QaTest@12345",
        title="Mr",
        birth_day="10",
        birth_month="5",
        birth_year="1995",
        newsletter=True,
        special_offers=True,
        address=address,
    )