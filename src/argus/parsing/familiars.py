from argus.util import DATA_SEPARATOR


NO_FAMILIARS = "NOFAMILIARS"

familiar_level_trait_map = {
    "HealthFamiliar": {
        "HealthFamiliar",
        "FamiliarFrogResourceBonus",
        "FamiliarFrogDamage",
    },
    "CritFamiliar": {
        "CritFamiliar",
        "FamiliarRavenResourceBonus",
        "FamiliarRavenAttackDuration",
    },
    "LastStandFamiliar": {
        "LastStandFamiliar",
        "FamiliarCatResourceBonus",
        "FamiliarCatAttacks",
    },
    "DigFamiliar": {
        "DigFamiliar",
        "FamiliarHoundResourceBonus",
        "FamiliarHoundBarkDuration",
    },
    "DodgeFamiliar": {
        "DodgeFamiliar",
        "FamiliarPolecatResourceBonus",
        "FamiliarPolecatDamage",
    },
}

familiar_trait_map = {
    "HealthFamiliar": {"HealthFamiliar", "FamiliarFrogResourceBonus"},
    "CritFamiliar": {"CritFamiliar", "FamiliarRavenResourceBonus"},
    "LastStandFamiliar": {"LastStandFamiliar", "FamiliarCatResourceBonus"},
    "DigFamiliar": {"DigFamiliar", "FamiliarHoundResourceBonus"},
    "DodgeFamiliar": {"DodgeFamiliar", "FamiliarPolecatResourceBonus"},
}


VALID_FAMILIARS = list(familiar_level_trait_map.keys())


def get_familiar_traits(
    familiar_name: str, hero_traits: list[dict[str, str]]
) -> list[dict[str, str]]:
    try:
        possible_familiar_traits = familiar_level_trait_map[familiar_name]
    except KeyError as exc:
        raise KeyError(
            "Trying to count a familiar level for a non-familiar trait"
        ) from exc

    return [
        trait
        for trait in hero_traits
        if ("Name" in trait and trait["Name"] in possible_familiar_traits)
    ]


def count_familiar_level(familiar_traits: list[dict[str, str]]) -> int:
    return sum(int(trait["StackNum"]) - 1 for trait in familiar_traits)


def build_familiar_data(
    familiar_trait: dict[str, str], hero_traits: list[dict[str, str]]
) -> str:
    familiar_name = familiar_trait.get("Name")

    if not familiar_name:
        return NO_FAMILIARS

    if familiar_name not in VALID_FAMILIARS:
        raise ValueError("Non-familiar trait passed to build_familiar_data")

    familiar_traits = get_familiar_traits(familiar_name, hero_traits)
    familiar_level = count_familiar_level(familiar_traits)
    familiar_string = f"{familiar_level}{DATA_SEPARATOR}{familiar_name}"

    limited_familiar_traits = familiar_trait_map[familiar_name]
    familiar_trait_strings = [
        f"{trait['StackNum']}{DATA_SEPARATOR}{trait['Name']}"
        for trait in familiar_traits
        if trait["Name"] in limited_familiar_traits
    ]

    if len(familiar_trait_strings) != 2:
        raise ValueError(
            "Unexpected amount of familiar traits passed to build_familiar_data"
        )

    return " ".join([familiar_string, *familiar_trait_strings])
