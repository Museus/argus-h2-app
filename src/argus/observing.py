import asyncio
import os
import subprocess
from pathlib import Path
import sys

from slpp import slpp

from argus.network import api_client
from argus.parsing import parse_data
from argus.util import get_user_data_dir, is_installation
from argus.logging import logger

observer_running = True

save_dir_path_good = False
argus_token_good = False

save_dir_path = ""
save_dir_state = {}
argus_token = ""


def set_save_dir_path(new_save_dir_path):
    global save_dir_path, save_dir_path_good

    save_dir_path = new_save_dir_path
    save_dir_path_good = True

    init_save_dir()


def unset_save_dir_path():
    global save_dir_path_good, save_dir_state

    save_dir_path_good = False
    save_dir_state = {}


def set_argus_token(new_argus_token):
    global argus_token, argus_token_good

    argus_token = new_argus_token
    argus_token_good = True


def unset_argus_token():
    global argus_token_good

    argus_token_good = False


def init_save_dir():
    global save_dir_state

    try:
        with os.scandir(save_dir_path) as entries:
            for entry in entries:
                if entry.name.endswith("_Temp.sav"):
                    timestamp = entry.stat().st_mtime
                    save_dir_state[entry.name] = timestamp
    except FileNotFoundError:
        logger.error("Directory not found: %s", save_dir_path)
    except PermissionError:
        logger.error("Permission denied to access '%s'", save_dir_path)


def find_newest_changed_save():
    global save_dir_state

    newest_time = 0
    newest_file = ""
    try:
        with os.scandir(save_dir_path) as entries:
            for entry in entries:
                if entry.name.endswith("_Temp.sav"):
                    # Get the last modified timestamp (float representing seconds since the epoch)
                    timestamp = entry.stat().st_mtime
                    logger.debug("Found %s with timestamp %s", entry.name, timestamp)
                    if entry.name not in save_dir_state:
                        # first time we see a new temp file, we just add it
                        save_dir_state[entry.name] = timestamp
                    elif save_dir_state[entry.name] < timestamp:
                        # next time, we consider it a candidate as long as it updated
                        save_dir_state[entry.name] = timestamp
                        if timestamp > newest_time:
                            newest_time = timestamp
                            newest_file = entry.name
    except FileNotFoundError:
        logger.error("Directory not found at '%s'", save_dir_path)
    except PermissionError:
        logger.error("Permission denied to access '%s'", save_dir_path)

    if newest_time != 0:
        return newest_file

    return None


def read_save_file(save_file_path):
    working_path = "."

    # this will be true if we are running an .exe and not a python script any more
    if is_installation():
        working_path = Path(sys.executable).parent
    lua_file_path = os.path.join(get_user_data_dir(), "current.lua")
    try:
        extractor_process = subprocess.Popen(
            [
                os.path.join(working_path, "tools", "HadesSavesExtractor.exe"),
                "--extract",
                save_file_path,
                "--out",
                lua_file_path,
            ],
            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS,
        )
        # wait to finish extracting
        extractor_process.wait(4)
    except FileNotFoundError:
        logger.error("Problem starting save extractor. Aborting.")
        return "INVALID"
    except subprocess.TimeoutExpired:
        logger.error("Save extraction took too long. Aborting cycle.")
        return "INVALID"

    try:
        with open(lua_file_path, "r") as file:
            content = file.read()
    except FileNotFoundError:
        logger.error("The file %s was not found.", lua_file_path)
        return "INVALID"
    except Exception as e:
        logger.error("An error occurred while reading lua: %s", e)
        return "INVALID"

    save_data = slpp.decode("{" + content + "}")

    return parse_data(save_data["LUA_DATA"])


async def observer_loop():
    # give the GUI thread a bit of breathing room on start
    await asyncio.sleep(1)
    while observer_running:
        if save_dir_path_good and argus_token_good:
            newest_changed_save = find_newest_changed_save()
            if newest_changed_save is not None:
                save_file_path = os.path.join(save_dir_path, newest_changed_save)
                logger.info("Sending data for savefile " + save_file_path)
                argus_data = read_save_file(save_file_path)
                if argus_data == "INVALID":
                    logger.debug("Skipping cycle")
                else:
                    api_client.send_run_data(argus_data)

        await asyncio.sleep(5)
