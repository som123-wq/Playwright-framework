from dataclasses import dataclass, field

@dataclass(frozen=True)
class AddressData:
    first_name: str
    last_name: str
    company: str
    address_line_1: str
    address_line_2: str
    country: str
    state: str
    city: str
    postal_code: str
    mobile_number: str

@dataclass(frozen=True)
class LoginCredentials:
    email: str
    password: str = field(repr=False)

    def __repr__(self) -> str:
        return "LoginCredentials(email='***', password='***')"

@dataclass(frozen=True)
class UserData:
    name: str
    email: str
    password: str = field(repr=False)
    title: str
    birth_day: str
    birth_month: str
    birth_year: str
    newsletter: bool
    special_offers: bool
    address: AddressData

    @property
    def credentials(self) -> LoginCredentials:
        return LoginCredentials(
            email=self.email,
            password=self.password,
        )

