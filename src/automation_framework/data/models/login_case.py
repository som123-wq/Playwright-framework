from dataclasses import dataclass, field

from automation_framework.data.models.user_data import LoginCredentials


@dataclass(frozen=True)
class LoginCase:
    case_id: str
    email: str
    password: str = field(repr=False)
    name: str | None = None

    def __repr__(self) -> str:
        return (
            "LoginCase("
            f"case_id={self.case_id!r}, "
            f"name={self.name!r}, "
            "email='***', "
            "password='***')"
        )

    @property
    def credentials(self) -> LoginCredentials:
        return LoginCredentials(
            email=self.email,
            password=self.password,
        )
