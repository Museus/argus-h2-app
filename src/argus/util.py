import sys
from os import getenv
from pathlib import Path

DATA_SEPARATOR = ";;"


def is_installation():
    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def get_user_data_dir() -> Path:
    if not is_installation():
        return Path(".")

    local_app_data = getenv("LOCALAPPDATA")
    if not local_app_data:
        raise EnvironmentError("LOCALAPPDATA environment variable not set")

    user_data_dir = Path(local_app_data) / "Argus"
    user_data_dir.mkdir(exist_ok=True)

    return user_data_dir


def get_working_path() -> Path:
    if is_installation():
        return Path(sys.executable).parent

    return Path(".")
