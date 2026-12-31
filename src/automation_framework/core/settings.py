from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    environment: str
    base_url: str