import keyring

from argus.info import EXTENSION_ID

keyring.set_password("system", "username", "password")


def get_twitch_api_token() -> str | None:
    if api_token := keyring.get_password(EXTENSION_ID, "twitch_token"):
        return api_token

    raise ValueError("No API token stored")


def store_twitch_api_token(token: str):
    keyring.set_password(EXTENSION_ID, "twitch_token", token)


def get_argus_token() -> str | None:
    if argus_token := keyring.get_password(EXTENSION_ID, "argus_token"):
        return argus_token

    raise ValueError("No Argus token stored")


def store_argus_token(token: str):
    keyring.set_password(EXTENSION_ID, "argus_token", token)


def clear_argus_token():
    keyring.delete_password(EXTENSION_ID, "argus_token")
