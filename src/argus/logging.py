import logging
from pathlib import Path

from util import get_user_data_dir, is_installation

LOG_FILE = "argus_err.log"


def get_log_file_path() -> Path:
    data_dir = get_user_data_dir()
    return data_dir / LOG_FILE


def clean_log():
    log_file_path = get_log_file_path()
    log_file_path.unlink(missing_ok=True)


logger = logging.getLogger("argus")
logger.setLevel(logging.DEBUG)

log_file_path = get_log_file_path()

formatter = logging.Formatter("[%(levelname)s] %(asctime)s %(message)s")

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

if is_installation():
    file_handler = logging.FileHandler(log_file_path, mode="a")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
