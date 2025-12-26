from pydantic import BaseModel

from argus.parsing.traits import HeroTrait
from argus.parsing.elements import HeroElements
from argus.parsing.vows import Vows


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
