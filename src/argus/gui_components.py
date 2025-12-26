import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from pytablericons import TablerIcons, OutlineIcon, FilledIcon  # type: ignore (no stub file)
import requests
from io import BytesIO

from argus.logging import logger


def read_png_from_url(url: str, size: int):
    """
    Reads a PNG image from a given URL and returns a Pillow Image object.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        # Open the image from the in-memory bytes
        img = Image.open(BytesIO(response.content))

        # Ensure it's a PNG, or handle other formats if needed
        if img.format != "PNG":
            logger.warning(
                "Image at %s is not a PNG, but a %s. Attempting to process anyway.",
                url,
                img.format,
            )

        img = img.resize([size, size])  # type: ignore (3rd party)

        return ImageTk.PhotoImage(img)
    except requests.exceptions.RequestException as e:
        logger.error("Error downloading image from %s: %s", url, e)
        raise
    except Image.UnidentifiedImageError:
        logger.error(
            "Cannot identify image file from %s. It might not be a valid image or the format is unsupported.",
            url,
        )
        raise
    except Exception:
        logger.exception("Unknown error loading image from url: %s", url)
        raise


def get_tabler_icon_as_tk_image(
    icon_enum: OutlineIcon | FilledIcon,
    size: int = 24,
    color: str = "#000000",
    stroke_width: float = 2.0,
) -> ImageTk.PhotoImage:
    """Loads an Icon and returns it as a Tkinter PhotoImage."""

    icon_data = TablerIcons.load(icon_enum, size, color, stroke_width)
    if not icon_data:
        raise ValueError("Failed to load icon %s", str(icon_enum))

    return ImageTk.PhotoImage(icon_data)  # type: ignore (pytablericons typing is wrong, it should use PIL.Image.Image instead of PIL.Image)


root = tk.Tk()
root.configure(bg="white")
check_icon = get_tabler_icon_as_tk_image(OutlineIcon.CHECK, size=32, color="#28a745")
x_icon = get_tabler_icon_as_tk_image(OutlineIcon.X, size=32, color="#b51233")
question_icon = get_tabler_icon_as_tk_image(
    OutlineIcon.QUESTION_MARK, size=32, color="#000000"
)
info_icon = get_tabler_icon_as_tk_image(
    OutlineIcon.INFO_CIRCLE, size=32, color="#000000"
)
title_label = ttk.Label(
    root, text="Argus 👀", font=("Helvetica", 28, "bold"), background="white"
)
save_path_label = ttk.Label(
    root,
    image=x_icon,
    font=("Helvetica", 16),
    text="Hades II Save Location",
    compound=tk.RIGHT,
    background="white",
)

save_path_entry = ttk.Entry(root, width=40, state="disabled")
save_path_browse_button = ttk.Button(root, text="Browse")

twitch_connect_label = ttk.Label(
    root,
    image=question_icon,
    font=("Helvetica", 16),
    text="Twitch Connection: Checking...",
    width=len("Twitch Connection: Checking..."),
    compound=tk.RIGHT,
    background="white",
)
twitch_profile_label = ttk.Label(root, image=question_icon, background="white")
twitch_connect_button = ttk.Button(root, text="Connect", state="disabled")
info_label = ttk.Label(
    root,
    image=info_icon,
    font=("Helvetica", 10),
    text="Both checks need to be passing ✅ for the extension to work.\nLeave this app running in the background while streaming.",
    compound=tk.LEFT,
    background="white",
)

# update UI
update_info_label = ttk.Label(
    root,
    image=info_icon,
    font=("Helvetica", 10),
    text=(
        "An important update for Argus is available.\n"
        + "Please download it from our release page\n"
        + "and install it before proceeding.\n"
        + "Here are all the changes:"
    ),
    compound=tk.LEFT,
    background="white",
)
changelog_label = ttk.Label(root, font=("Helvetica", 16), background="white")
update_button = ttk.Button(root, text="Update")
update_quit_button = ttk.Button(root, text="Quit")

# timeout UI
timeout_label = ttk.Label(
    root,
    text="There seems to be an issue with our sevice. :(\nWe are sorry for the inconvenience. Please try again later.",
    font=("Helvetica", 16),
    background="white",
)
