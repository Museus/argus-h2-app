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
