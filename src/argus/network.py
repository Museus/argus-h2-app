import requests
import webbrowser
import secrets

from pydantic import BaseModel

from argus.credentials import get_argus_token
from argus.info import ARGUS_PROTOCOL_VERSION, EXTENSION_ID
from argus.logging import logger
from argus.settings import ArgusConfig
from argus.parsing.save import SaveDataSummary


TWITCH_AUTH_URL = "https://id.twitch.tv/oauth2/authorize"


class TwitchAuthenticationRequestParams(BaseModel):
    response_type: str
    client_id: str
    state: str
    redirect_uri: str
    scope: str
    claims: str


class ArgusAuthenticationRequestParams(BaseModel):
    argusProtocolVersion: str
    state: str


class ApiClient:
    _state_bytes: str | None
    argus_backend: str | None
    argus_token: str | None
    profile_pic: str | None
    session: requests.sessions.Session

    def __init__(self):
        self.argus_token = None
        self.profile_pic = None

        self.load_config()

        self.session = requests.sessions.Session()
        self.session.headers.update(
            {
                "Argus-Protocol-Version": ARGUS_PROTOCOL_VERSION,
            }
        )

        if self.load_argus_token():
            self.session.headers.update(
                {
                    "Authorization": f"Bearer {self.argus_token}",
                }
            )

    @property
    def state_bytes(self) -> str:
        if not self._state_bytes:
            self._state_bytes = secrets.token_urlsafe(16)

        return self._state_bytes

    def load_argus_token(self):
        self.argus_token = get_argus_token()
        return self.argus_token

    def load_config(self):
        config = ArgusConfig.load_from_file()
        self.profile_pic = config.profile_pic
        self.argus_backend = config.backend_url

    def save_config(self):
        config = ArgusConfig(
            profile_pic=self.profile_pic, backend_url=self.argus_backend
        )
        config.write_to_file()

    def _generate_twitch_auth_url(self) -> str:
        request_params = TwitchAuthenticationRequestParams(
            response_type="code",
            client_id=EXTENSION_ID,
            state=self.state_bytes,
            redirect_uri=f"{self.argus_backend}/oauth_token",
            scope="openid",
            claims='{"userinfo": {"picture": null}}',
        )

        req = requests.PreparedRequest()
        req.prepare_url(TWITCH_AUTH_URL, request_params.model_dump())  # type: ignore (3rd-party dependency)

        if not req.url:
            raise ValueError("Failed to generate Twitch authentication URL")

        return req.url

    def authenticate_with_twitch(self):
        url = self._generate_twitch_auth_url()
        webbrowser.open(url)

    def authenticate_with_argus(self):
        response = self.session.post(
            f"{self.argus_backend}/get_argus_token",
            json={
                "state": self.state_bytes,
            },
            timeout=60,
        )
        response.raise_for_status()

        response_data = response.text.split("\n")
        if len(response_data) != 2:
            logger.info("Got strange response data: %s", response.text)
            return None, None

        self.argus_token, self.profile_pic = response_data

        self.session.headers.update({"Authorization": f"Bearer {self.argus_token}"})
        self.save_config()

    def check_argus_token(self) -> bool:
        try:
            response = requests.get(f"{self.argus_backend}/check_argus_token")

            response.raise_for_status()
        except requests.RequestException as exc:
            logger.info("Argus token check failed: %s", str(exc))
            return False

        return True

    def ping(self):
        response = requests.get(f"{self.argus_backend}/ping")
        response.raise_for_status()

    def get_latest_app_version(self):
        response = requests.get(f"{self.argus_backend}/get_newest_app_version")
        response.raise_for_status()

        return response.json()

    def post_run_data(self, run_data: SaveDataSummary):
        logger.info("Sending run data:\n%s", str(run_data))
        requests.post(
            f"{self.argus_backend}/run_info",
            json={
                "runData": run_data.json(),
            },
        )


api_client = ApiClient()
