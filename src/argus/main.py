import requests
import json
import semver
import asyncio
from async_tkinter_loop import async_mainloop
from argus.gui import (
    check_twitch_connection,
    make_main_gui,
    make_timeout_gui,
    make_update_gui,
)

import argus.gui_components as gui_components
from argus.observing import observer_loop

from argus.util import argus_backend, argus_version
from argus.logging import logger, clean_log


def backend_available():
    ping_url = argus_backend + "/ping"
    try:
        response = requests.get(ping_url, timeout=5)
        if response.status_code == 200:
            return True
    except requests.exceptions.Timeout:
        make_timeout_gui()
        return False
    return False


def update_check():
    update_check_url = argus_backend + "/get_newest_app_version"
    response = requests.get(update_check_url)
    if response.status_code == 200:
        response_json = json.loads(response.text)

        if semver.compare(response_json["newest_version"], argus_version) > 0:
            make_update_gui(response_json["changelog"])
            return True
        else:
            return False

    else:
        logger.info(
            "Update check got code %d with response: %s",
            response.status_code,
            response.text,
        )

    return True


def main():
    clean_log()
    check_event_loop = asyncio.new_event_loop()
    if backend_available():
        if not update_check():
            make_main_gui()

            # set up the twitch check task that we want to do in the background on startup
            check_event_loop.create_task(check_twitch_connection())
            check_event_loop.create_task(observer_loop())

    # start the Tkinter event loop
    async_mainloop(gui_components.root, check_event_loop)


if __name__ == "__main__":
    main()
