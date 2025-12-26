import subprocess
from pathlib import Path
from typing import Any, TYPE_CHECKING
from tempfile import NamedTemporaryFile

from slpp import slpp

from argus.network import api_client
from argus.parsing.save import summarize_save
from argus.util import get_working_path
from argus.logging import logger

from watchdog.events import DirModifiedEvent, FileModifiedEvent, FileSystemEventHandler
from watchdog.observers import Observer

if TYPE_CHECKING:
    from watchdog.observers.api import BaseObserver


class ModifiedSaveHandler(FileSystemEventHandler):
    def __init__(self, observer: "SaveDirectoryObserver", *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.observer = observer

    def on_modified(self, event: DirModifiedEvent | FileModifiedEvent) -> None:
        super().on_modified(event)

        file_path = str(event.dest_path)
        if not file_path.endswith("_Temp.sav"):
            return

        logger.info("Sending data for savefile: %s", file_path)
        argus_data = self.observer.parse_save_file(file_path)
        if argus_data == "INVALID":
            logger.warning("Invalid save data, skipping cycle")
            return

        api_client.post_run_data(argus_data)


class SaveDirectoryObserver:
    save_dir_path: Path | None
    lua_file_path: Path
    observer: BaseObserver

    def __init__(self):
        self.save_dir_path = None
        self.observer = Observer()

        try:
            self.lua_file_path = Path(NamedTemporaryFile().name)
        except Exception:
            logger.exception("Failed to create lua tempfile.")
            raise

    def initialize_save_directory(self):
        if not self.save_dir_path:
            logger.error("Tried to initialize save directory without a value!")
            raise ValueError()

        if not self.save_dir_path.exists():
            logger.error("Directory not found: %s", self.save_dir_path)
            raise ValueError()

        event_handler = ModifiedSaveHandler(self)
        self.observer.schedule(
            event_handler, str(self.save_dir_path), event_filter=[FileModifiedEvent]
        )

    def set_save_dir_path(self, save_dir_path: Path | None):
        self.save_dir_path = save_dir_path
        if self.save_dir_path:
            self.initialize_save_directory()

    def extract_save_file(self, save_file_path: str):
        if not self.lua_file_path:
            raise RuntimeError("Failed to create lua tempfile")

        working_path = get_working_path()
        try:
            extractor_process = subprocess.Popen(
                [
                    # type: ignore (3rd-party)
                    working_path / "tools" / "HadesSavesExtractor.exe",
                    "--extract",
                    save_file_path,
                    "--out",
                    str(self.lua_file_path),
                ],
                creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS,  # type: ignore (3rd-party)
            )
            # wait to finish extracting
            extractor_process.wait(4)
        except FileNotFoundError:
            logger.exception("Problem starting save extractor. Aborting.")
            raise
        except subprocess.TimeoutExpired:
            logger.exception("Save extraction took too long. Aborting cycle.")
            raise

    def parse_save_file(self, save_file_path: str):
        self.extract_save_file(save_file_path)

        try:
            with self.lua_file_path.open() as lua_file:
                content = lua_file.read()
        except FileNotFoundError:
            logger.error("The file %s was not found.", self.lua_file_path)
            raise
        except Exception as e:
            logger.exception("An error occurred while reading lua: %s", e)
            return "INVALID"

        save_data: dict[str, Any] = slpp.decode("{" + content + "}")  # type: ignore (3rd party)

        return summarize_save(save_data["LUA_DATA"])

    def start_observing(self):
        self.observer.start()

    def stop_observing(self):
        self.observer.stop()


save_directory_observer = SaveDirectoryObserver()
