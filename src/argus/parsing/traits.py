from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum
from argus.parsing import data as argus_parsing_data

TRAIT_TYPE = Enum(
    "HeroTraitType",
    [
        "Chaos Blessing",
        "Chaos Curse",
        "Vow",
        "Hammer",
        "Keepsake",
        "Hex",
        "Weapon",
        "Familiar",
    ],
)


class HeroTrait(BaseModel):
    name: str
    gods: list[str] = Field(default_factory=list)
    slot: Optional[str] = Field(default=None)
    IsHammerTrait: bool = Field(default=False)
    rarity: Optional[str] = Field(default=None)
    fears: Optional[list[int]] = Field(default=None)

    def is_chaos_blessing(self) -> bool:
        if "Chaos" not in self.gods:
            return False

        return self.name.endswith("Blessing")

    def is_chaos_curse(self) -> bool:
        if "Chaos" not in self.gods:
            return False

        return self.name.endswith("Curse")

    def is_hammer(self) -> bool:
        return self.IsHammerTrait

    def is_keepsake(self) -> bool:
        return self.slot == "Keepsake"

    def is_hex(self) -> bool:
        return self.slot == "Spell"

    def is_weapon(self) -> bool:
        return self.slot == "Weapon"

    def is_familiar(self) -> bool:
        return self.slot == "Familiar"

    def is_arcana(self) -> bool:
        return self.name in argus_parsing_data.arcana_names

    def is_boon_with_rarity(self) -> bool:
        return (
            self.is_chaos_blessing()
            or self.is_hammer()
            or self.name in argus_parsing_data.god_boon_names
            or self.name in argus_parsing_data.hades_main_boon_names
            or self.name in argus_parsing_data.icarus_main_boon_names
            or self.name in argus_parsing_data.medea_boon_names
            or self.name in argus_parsing_data.circe_main_boon_names
            or self.name in argus_parsing_data.athena_main_boon_names
            or self.name in argus_parsing_data.arachne_boon_names
        )

    def is_extra_boon(self) -> bool:
        return (
            self.is_keepsake()
            or self.is_hex()
            or self.is_chaos_curse()
            or self.name in argus_parsing_data.hades_extra_boon_names
            or self.name in argus_parsing_data.icarus_extra_boon_names
            or self.name in argus_parsing_data.medea_extra_boon_names
            or self.name in argus_parsing_data.circe_extra_boon_names
            or self.name in argus_parsing_data.athena_extra_boon_names
        )

    def classify(self) -> TRAIT_TYPE:
        if self.is_boon_with_rarity():
            return TRAIT_TYPE("Boon")

        if self.is_extra_boon():
            return TRAIT_TYPE("Extra")

        if self.is_hammer():
            return TRAIT_TYPE("Hammer")

        if self.is_keepsake():
            return TRAIT_TYPE("Keepsake")

        if self.is_hex():
            return TRAIT_TYPE("Hex")

        if self.is_weapon():
            return TRAIT_TYPE("Weapon")

        if self.is_familiar():
            return TRAIT_TYPE("Familiar")

        raise ValueError(f"Unknown trait classification for trait: {self.name}")
