def clean_parsed_data(parsed_data: dict[str, str]) -> dict[str, str]:
    default_values = {
        "boonData": "NOBOONS",
        "extraData": "NOEXTRAS",
        "weaponData": "NOWEAPONS",
        "familiarData": "NOFAMILIARS",
        "elementalData": "NOELEMENTS",
        "vowData": "NOVOWS",
        "arcanaData": "NOARCANA",
        "pinData": "NOPINS",
    }

    for key in parsed_data:
        parsed_data[key] = parsed_data[key].strip() or default_values[key]

    return parsed_data
