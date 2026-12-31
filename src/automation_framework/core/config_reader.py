import json
from pathlib import Path
from automation_framework.core.settings import Settings

class ConfigReader:
    def __init__(self, config_directory: Path) -> None:
        self.config_directory = config_directory

    def load(self, environment: str) -> Settings:
        normalized_environment = environment.strip().lower()
        config_path = (self.config_directory/f"{normalized_environment}.json")

        if not config_path.is_file():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with config_path.open(encoding="utf-8")as config_file:
            raw_config = json.load(config_file)

        base_url = raw_config.get("base_url")

        if not isinstance(base_url, str):
            raise ValueError("'base_url' must be string")

        return Settings(
            environment = normalized_environment,
            base_url = base_url.rstrip("/"),
        )    


