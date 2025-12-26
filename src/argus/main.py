import requests
import semver
import asyncio
from async_tkinter_loop import async_mainloop  # type: ignore (no stub file)
from argus.gui import (
    check_twitch_connection,
    make_main_gui,
    make_timeout_gui,
    make_update_gui,
)

import argus.gui.components as components
from argus.info import ARGUS_VERSION
from argus.network import api_client
from argus.observing import save_directory_observer


def backend_available():
    try:
        api_client.ping()
    except requests.exceptions.Timeout:
        make_timeout_gui()
        return False
    return False


def update_check():
    response = api_client.get_latest_app_version()
    if semver.compare(response["newest_version"], ARGUS_VERSION) > 0:
        make_update_gui(response["changelog"])
        return True

    return False


def main():
    check_event_loop = asyncio.new_event_loop()
    if backend_available():
        if not update_check():
            make_main_gui()

            # Set up the twitch check task that we want to do in the background on startup
            check_event_loop.create_task(check_twitch_connection())

            # Start watching save files
            save_directory_observer.initialize_save_directory()
            save_directory_observer.start_observing()

    # start the Tkinter event loop
    async_mainloop(components.root, check_event_loop)


if __name__ == "__main__":
    main()
