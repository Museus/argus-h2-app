import asyncio
import tkinter as tk
import webbrowser
from async_tkinter_loop import async_handler
from tkinter import filedialog
import os
from pathlib import Path

from argus.network import ApiClient
from argus.info import ARGUS_VERSION
from argus.logging import logger
import argus.gui_components as gui_components
from argus.observing import save_directory_observer

api_client = ApiClient()


def has_sav_files(dir_path: Path):
    if not dir_path.is_dir():
        return False

    return any(file_path.suffix == ".sav" for file_path in dir_path.iterdir())


def update_save_location(save_path_str: str):
    gui_components.save_path_entry.config(state="enabled")
    gui_components.save_path_entry.delete(0, tk.END)
    gui_components.save_path_entry.insert(0, save_path_str)
    gui_components.save_path_entry.config(state="disabled")

    save_path = Path(save_path_str)
    # try to find at least one .sav file
    if save_path.is_dir() and has_sav_files(save_path):
        gui_components.save_path_label.config(image=gui_components.check_icon)
        save_directory_observer.set_save_dir_path(save_path)
    else:
        logger.debug("Provided save directory contains no save files: %s", save_path)
        gui_components.save_path_label.config(image=gui_components.x_icon)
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
        gui_components.twitch_connect_label.config(
            image=gui_components.x_icon, text="Twitch Connection"
        )
        return

    gui_components.twitch_connect_label.config(
        image=gui_components.check_icon, text="Twitch Connection"
    )
    gui_components.twitch_connect_button.config(text="Reconnect")
    new_icon = gui_components.read_png_from_url(
        profile_pic, size=gui_components.twitch_profile_label.winfo_height()
    )

    if new_icon is not None:
        gui_components.twitch_profile_label.config(image=new_icon)
        # have to save a reference for garbage collection purposes
        gui_components.twitch_profile_label.image = new_icon
    else:
        gui_components.twitch_profile_label.config(image=gui_components.question_icon)


async def perform_twitch_connection():
    try:
        api_client.authenticate_with_twitch()
        api_client.authenticate_with_argus()
    except Exception:
        logger.exception("Failed to authenticate")
        update_twitch_connection_component(False)

    update_twitch_connection_component(True, api_client.profile_pic)


async def check_twitch_connection():
    # give time to the GUI thread to finish drawing
    await asyncio.sleep(1)

    gui_components.twitch_connect_button.config(state="enabled")
    update_twitch_connection_component(
        api_client.check_argus_token(), api_client.profile_pic
    )


def check_twitch_connection_wrapper():
    # Checking if our Argus token is good might take a while, so we async it
    async_handler(check_twitch_connection)()


def setup_root():
    gui_components.root.resizable(False, False)
    gui_components.root.columnconfigure(0, weight=1)
    gui_components.root.columnconfigure(1, weight=1)
    gui_components.root.rowconfigure(0, weight=1)
    gui_components.root.title(f"Argus {ARGUS_VERSION}")

    window_icon_image = tk.PhotoImage(file=os.path.join("img", "logo192.png"))
    gui_components.root.iconphoto(True, window_icon_image)

    # title
    gui_components.title_label.grid(row=0, column=0, columnspan=2)


def make_timeout_gui():
    setup_root()

    # empty row as a separator
    gui_components.root.rowconfigure(1, minsize=30)

    # timeout label
    gui_components.timeout_label.grid(row=2, column=0, columnspan=2)

    # quit button
    gui_components.update_quit_button.grid(row=3, column=0, columnspan=2)
    gui_components.update_quit_button.config(command=perform_quit)


def make_main_gui():
    # The GUI components are created in gui_components.py
    # Here we do all the GUI configuration and packing

    setup_root()

    # empty row as a separator
    gui_components.root.rowconfigure(1, minsize=30)

    # save path text
    gui_components.save_path_label.grid(
        row=2, column=0, columnspan=2, sticky="W", padx=20
    )

    # save path inputs
    gui_components.save_path_entry.grid(row=3, column=0, sticky="W", padx=20)
    check_save_location()
    gui_components.save_path_browse_button.config(command=browse_save_location)
    gui_components.save_path_browse_button.grid(row=3, column=1, padx=20)

    # empty row as a separator
    gui_components.root.rowconfigure(4, minsize=30)

    # twitch connect text
    gui_components.twitch_connect_label.grid(
        row=5, column=0, columnspan=2, sticky="W", padx=20
    )

    # twitch connect inputs
    gui_components.twitch_profile_label.grid(row=6, column=0, sticky="W", padx=20)
    gui_components.twitch_connect_button.config(
        command=async_handler(perform_twitch_connection)
    )
    gui_components.twitch_connect_button.grid(row=6, column=1, padx=20)

    # empty row as a separator
    gui_components.root.rowconfigure(7, minsize=30)

    # info text
    gui_components.info_label.grid(row=8, column=0, columnspan=2)


def make_update_gui(changelog: list[str]):
    setup_root()

    # empty row as a separator
    gui_components.root.rowconfigure(1, minsize=30)

    # letting the user know there is an update
    gui_components.update_info_label.grid(row=2, column=0, columnspan=2)

    # empty row as a separator
    gui_components.root.rowconfigure(3, minsize=30)

    # changelog
    gui_components.changelog_label.grid(row=4, column=0, columnspan=2)
    changelog_message = ""
    for changelog_line in changelog:
        changelog_message += changelog_line + "\n"
    gui_components.changelog_label.config(text=changelog_message)

    # update button
    gui_components.update_button.grid(row=5, column=0)
    gui_components.update_button.config(command=open_update_page)

    # quit button
    gui_components.update_quit_button.grid(row=5, column=1)
    gui_components.update_quit_button.config(command=perform_quit)


def open_update_page():
    update_page = "https://github.com/bmilojkovic/argus-h2-app/releases"
    webbrowser.open(update_page)
    gui_components.root.destroy()


def perform_quit():
    gui_components.root.destroy()
