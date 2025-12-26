from argus.util import DATA_SEPARATOR
from typing import Sequence
from argus.parsing.traits import HeroTrait


def build_pin_data(all_pins: Sequence[HeroTrait]) -> str:
    pin_names = [pin.Name for pin in all_pins]
    return DATA_SEPARATOR.join(pin_names)
