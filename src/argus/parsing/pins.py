from argus.util import DATA_SEPARATOR


def build_pin_data(all_pins: list[dict[str, str]]) -> str:
    pin_names = [pin["Name"] for pin in all_pins if "Name" in pin]
    return DATA_SEPARATOR.join(pin_names)
