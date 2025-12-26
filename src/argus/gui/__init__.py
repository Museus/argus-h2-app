import asyncio
import tkinter as tk
import webbrowser
from async_tkinter_loop import async_handler  # type: ignore (no stub file)
from tkinter import filedialog
import os
from pathlib import Path

from argus.gui import components
from argus.gui.util import read_png_from_url
from argus.info import ARGUS_VERSION
from argus.logging import logger
from argus.network import ApiClient
from argus.observing import save_directory_observer

api_client = ApiClient()


def has_sav_files(dir_path: Path):
    if not dir_path.is_dir():
        return False

    return any(file_path.suffix == ".sav" for file_path in dir_path.iterdir())


def update_save_location(save_path_str: str):
    components.save_path_entry.config(state="enabled")
    components.save_path_entry.delete(0, tk.END)
    components.save_path_entry.insert(0, save_path_str)
    components.save_path_entry.config(state="disabled")

    save_path = Path(save_path_str)
    # try to find at least one .sav file
    if save_path.is_dir() and has_sav_files(save_path):
        components.save_path_label.config(image=components.check_icon)
        save_directory_observer.set_save_dir_path(save_path)
    else:
        logger.debug("Provided save directory contains no save files: %s", save_path)
        components.save_path_label.config(image=components.x_icon)
        save_directory_observer.set_save_dir_path(None)


def browse_save_location():
    dirpath = filedialog.askdirectory(
        title="Please find the Hades II Save folder",
    )
    if dirpath:
        update_save_location(dirpath)


def check_save_location():
    default_save_location = os.path.join(
        os.environ["USERPROFILE"], "Saved Games", "Hades II"
    )
    if os.path.isdir(default_save_location):
        update_save_location(default_save_location)


def update_twitch_connection_component(success: bool):
    if not success:
        components.twitch_connect_label.config(
            image=components.x_icon, text="Twitch Connection"
        )
        return

    components.twitch_connect_label.config(
        image=components.check_icon, text="Twitch Connection"
    )
    components.twitch_connect_button.config(text="Reconnect")

    if api_client.profile_pic:
        try:
            new_icon = read_png_from_url(
                api_client.profile_pic,
                size=components.twitch_profile_label.winfo_height(),
            )
        except Exception:
            new_icon = components.question_icon
    else:
        new_icon = components.question_icon

    components.twitch_profile_label.config(image=new_icon)
    # have to save a reference for garbage collection purposes
    components.twitch_profile_label.image = new_icon


async def perform_twitch_connection():
    try:
        api_client.authenticate_with_twitch()
        api_client.authenticate_with_argus()
    except Exception:
        logger.exception("Failed to authenticate")
        update_twitch_connection_component(False)

    update_twitch_connection_component(True)


async def check_twitch_connection():
    # give time to the GUI thread to finish drawing
    await asyncio.sleep(1)

    components.twitch_connect_button.config(state="enabled")
    update_twitch_connection_component(api_client.check_argus_token())


def check_twitch_connection_wrapper():
    # Checking if our Argus token is good might take a while, so we async it
    async_handler(check_twitch_connection)()


def setup_root():
    components.root.resizable(False, False)
    components.root.columnconfigure(0, weight=1)
    components.root.columnconfigure(1, weight=1)
    components.root.rowconfigure(0, weight=1)
    components.root.title(f"Argus {ARGUS_VERSION}")

    window_icon_image = tk.PhotoImage(file=os.path.join("img", "logo192.png"))
    components.root.iconphoto(True, window_icon_image)

    # title
    components.title_label.grid(row=0, column=0, columnspan=2)


def make_timeout_gui():
    setup_root()

    # empty row as a separator
    components.root.rowconfigure(1, minsize=30)

    # timeout label
    components.timeout_label.grid(row=2, column=0, columnspan=2)

    # quit button
    components.update_quit_button.grid(row=3, column=0, columnspan=2)
    components.update_quit_button.config(command=perform_quit)


def make_main_gui():
    # The GUI components are created in gui_components.py
    # Here we do all the GUI configuration and packing

    setup_root()

    # empty row as a separator
    components.root.rowconfigure(1, minsize=30)

    # save path text
    components.save_path_label.grid(row=2, column=0, columnspan=2, sticky="W", padx=20)

    # save path inputs
    components.save_path_entry.grid(row=3, column=0, sticky="W", padx=20)
    check_save_location()
    components.save_path_browse_button.config(command=browse_save_location)
    components.save_path_browse_button.grid(row=3, column=1, padx=20)

    # empty row as a separator
    components.root.rowconfigure(4, minsize=30)

    # twitch connect text
    components.twitch_connect_label.grid(
        row=5, column=0, columnspan=2, sticky="W", padx=20
    )

    # twitch connect inputs
    components.twitch_profile_label.grid(row=6, column=0, sticky="W", padx=20)
    components.twitch_connect_button.config(
        command=async_handler(perform_twitch_connection)
    )
    components.twitch_connect_button.grid(row=6, column=1, padx=20)

    # empty row as a separator
    components.root.rowconfigure(7, minsize=30)

    # info text
    components.info_label.grid(row=8, column=0, columnspan=2)


def make_update_gui(changelog: list[str]):
    setup_root()

    # empty row as a separator
    components.root.rowconfigure(1, minsize=30)

    # letting the user know there is an update
    components.update_info_label.grid(row=2, column=0, columnspan=2)

    # empty row as a separator
    components.root.rowconfigure(3, minsize=30)

    # changelog
    components.changelog_label.grid(row=4, column=0, columnspan=2)
    changelog_message = ""
    for changelog_line in changelog:
        changelog_message += changelog_line + "\n"
    components.changelog_label.config(text=changelog_message)

    # update button
    components.update_button.grid(row=5, column=0)
    components.update_button.config(command=open_update_page)

    # quit button
    components.update_quit_button.grid(row=5, column=1)
    components.update_quit_button.config(command=perform_quit)


def open_update_page():
    update_page = "https://github.com/bmilojkovic/argus-h2-app/releases"
    webbrowser.open(update_page)
    components.root.destroy()


def perform_quit():
    components.root.destroy()
