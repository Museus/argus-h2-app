from argus.util import DATA_SEPARATOR
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class HeroElements(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Fire: Optional[int] = Field(default=None)
    Air: Optional[int] = Field(default=None)
    Earth: Optional[int] = Field(default=None)
    Water: Optional[int] = Field(default=None)
    Aether: Optional[int] = Field(default=None)

    def serialize_to_argus(self) -> str:
        stringified_elements = [
            f"{element_name}:{element_count}"
            for element_name, element_count in self.model_dump(
                exclude_none=True
            ).items()
        ]

        return DATA_SEPARATOR.join(stringified_elements) or "NOELEMENTS"


def build_elemental_data(hero_elements_raw: dict[str, int]) -> str:
    return HeroElements(**hero_elements_raw).serialize_to_argus()
