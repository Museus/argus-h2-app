import json

from pydantic_settings import BaseSettings, SettingsConfigDict

from argus.logging import logger
from argus.util import get_user_data_dir


class ArgusConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ARGUS_", env_file_encoding="utf-8")

    backend_url: str | None = None
    profile_pic: str | None = None

    @classmethod
    def load_from_file(cls) -> "ArgusConfig":
        logger.debug("Loading config")
        config_path = get_config_file()
        if not config_path.exists():
            return cls()

        with config_path.open("r") as config_file:
            config_data = json.load(config_file)

        return cls(**config_data)

    def write_to_file(self):
        config_path = get_config_file()
        with config_path.open("w+") as config_file:
            config_file.write(self.model_dump_json())


def get_config_file():
    return get_user_data_dir() / "config.json"
