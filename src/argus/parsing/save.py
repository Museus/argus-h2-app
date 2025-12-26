from typing import Optional

from pydantic import BaseModel

from argus.parsing.traits import HeroTrait, TRAIT_TYPE
from argus.parsing.elements import HeroElements
from argus.parsing.vows import Vows
from argus.util import DATA_SEPARATOR

from typing import Any

from argus.logging import logger
from argus.parsing.save import SaveData, SaveDataSummary


class Hero(BaseModel):
    traits: list[HeroTrait]
    elements: HeroElements


class CurrentRun(BaseModel):
    hero: Hero


class GameState(BaseModel):
    store_item_pins: list[HeroTrait]
    shrine_upgrades: Vows


class SaveData:
    current_run: CurrentRun
    game_state: GameState


class SaveDataSummary:
    boonData: list[HeroTrait]
    extraData: list[HeroTrait]
    weaponData: Optional[HeroTrait]
    familiarData: Optional[HeroTrait]
    elementalData: Optional[HeroElements]
    vowData: Optional[Vows]
    arcanaData: list[HeroTrait]
    pinData: list[HeroTrait]

    def __init__(self):
        self.boons = []
        self.extraData = []
        self.weaponData = None
        self.familiarData = None
        self.elementalData = None
        self.vowData = None
        self.arcanaData = []
        self.pinData = []

    def add_trait(self, trait: HeroTrait):
        trait_type = trait.classify()
        if trait_type == TRAIT_TYPE("Boon"):
            self.boonData.append(trait)
        elif trait_type == TRAIT_TYPE("Extra"):
            self.extraData.append(trait)
        elif trait_type == TRAIT_TYPE("Weapon"):
            self.weaponData = trait
        elif trait_type == TRAIT_TYPE("Familiar"):
            self.familiarData = trait
        elif trait_type == TRAIT_TYPE("Arcana"):
            self.arcanaData.append(trait)
        elif trait_type == TRAIT_TYPE("Pin"):
            self.pinData.append(trait)

    def serialize_arcana(self) -> str:
        arcana_rarity_mapping = {
            "Common": "1",
            "Rare": "2",
            "Epic": "3",
            "Heroic": "4",
        }

        arcana_strings = [
            f"{arcana_rarity_mapping[arcana.rarity]}{DATA_SEPARATOR}{arcana.name}"
            for arcana in self.arcanaData
            if arcana.rarity in arcana_rarity_mapping
        ]

        return " ".join(arcana_strings) or "NOARCANA"

    def serialize_pins(self) -> str:
        pin_names = [pin.name for pin in self.pinData]
        return DATA_SEPARATOR.join(pin_names) or "NOPINS"


def summarize_save(save_data: dict[str, Any]) -> SaveDataSummary:
    summary = SaveDataSummary()

    try:
        parsed_data = SaveData(**save_data)
    except Exception:
        logger.exception("Malformed save_data. Couldn't find hero traits.")
        raise

    hero_traits = parsed_data.current_run.hero.traits
    for trait in hero_traits:
        summary.add_trait(trait)

    if not summary.weaponData:
        logger.error("Couldn't find weapon data.")
        raise ValueError("Incomplete weapon data.")

    if not summary.familiarData:
        logger.error("Incomplete familiar data.")
        raise ValueError("Incomplete familiar data.")

    summary.elementalData = parsed_data.current_run.hero.elements
    summary.pinData = parsed_data.game_state.store_item_pins
    summary.vowData = parsed_data.game_state.shrine_upgrades

    return summary
