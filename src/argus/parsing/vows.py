from pydantic import BaseModel, ConfigDict, Field
from argus.util import DATA_SEPARATOR


class Vows(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Vow of Pain
    EnemyDamageShrineUpgrade: int = Field(default=0, ge=0, le=3)
    # Vow of Grit
    EnemyHealthShrineUpgrade: int = Field(default=0, ge=0, le=3)
    # Vow of Wards
    EnemyShieldShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Frenzy
    EnemySpeedShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Hordes
    EnemyCountShrineUpgrade: int = Field(default=0, ge=0, le=3)
    # Vow of Menace
    NextBiomeEnemyShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Return
    EnemyRespawnShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Fangs
    EnemyEliteShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Scars
    HealingReductionShrineUpgrade: int = Field(default=0, ge=0, le=3)
    # Vow of Debt
    ShopPricesShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Shadow
    MinibossCountShrineUpgrade: int = Field(default=0, ge=0, le=1)
    # Vow of Forfeit
    BoonSkipShrineUpgrade: int = Field(default=0, ge=0, le=1)
    # Vow of Time
    BiomeSpeedShrineUpgrade: int = Field(default=0, ge=0, le=3)
    # Vow of Void
    LimitGraspShrineUpgrade: int = Field(default=0, ge=0, le=4)
    # Vow of Hubris
    BoonManaReserveShrineUpgrade: int = Field(default=0, ge=0, le=2)
    # Vow of Denial
    BanUnpickedBoonsShrineUpgrade: int = Field(default=0, ge=0, le=1)
    # Vow of Rivals
    BossDifficultyShrineUpgrade: int = Field(default=0, ge=0, le=4)

    def serialize_to_argus(self) -> str:
        stringified_vows = [
            f"{vow_level}{DATA_SEPARATOR}{vow_name}"
            for vow_name, vow_level in self.model_dump().items()
            if vow_level > 0
        ]

        return " ".join(stringified_vows) or "NOVOWS"


def build_vow_data(all_vows_raw: dict[str, int]) -> str:
    return Vows(**all_vows_raw).serialize_to_argus()
