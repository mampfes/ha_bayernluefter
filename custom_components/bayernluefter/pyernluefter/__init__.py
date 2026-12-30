"""Connect to a Bayernluefter."""

import logging
import aiohttp
import json
from http import HTTPStatus

from typing import Dict

from .convert import convert

ENDPOINT_JSON = "/index.html?export=live"
ENDPOINT_POWER_ON = "?power=on"
ENDPOINT_POWER_OFF = "?power=off"
ENDPOINT_BUTTON_POWER = "?button=power"
ENDPOINT_BUTTON_TIMER = "?button=timer"
ENDPOINT_SPEED = "?speed={}"

# The following motor speed controls are only available if device is switched off!
# and firmware version >= WS32240427
ENDPOINT_SPEED_IN = "?speedIn={}"
ENDPOINT_SPEED_OUT = "?speedOut={}"
ENDPOINT_SPEED_ANTI_FREEZE = "?speedFrM={}"

_LOGGER = logging.getLogger(__name__)


def construct_url(ip_address: str) -> str:
    """Construct the URL with a given IP address."""
    if "http://" not in ip_address and "https://" not in ip_address:
        ip_address = f"http://{ip_address}"
    ip_address = ip_address.rstrip("/")
    return ip_address


class Bayernluefter:
    """Interface to communicate with the Bayernluefter."""

    def __init__(self, ip, session: aiohttp.ClientSession) -> None:
        """Initialize the object."""
        self.url = construct_url(ip)
        self._session = session
        self._data = {}  # type: Dict[str, Any]

    async def update(self) -> None:
        # try to get JSON response
        data = json.loads(await self._send_request(ENDPOINT_JSON))

        # convert into native types
        self._data = {key: convert(key, value) for key, value in data.items()}

    async def _send_request(self, target):
        url = f"{self.url}{target}"
        async with self._session.get(url) as response:
            if response.status != HTTPStatus.OK:
                raise ValueError("Server does not support Bayernluefter protocol.")
            return await response.text(encoding="ascii", errors="ignore")

    @property
    def data(self) -> Dict:
        """Return all details of the Bayernluefter."""
        return self._data

    async def power_on(self):
        await self._send_request(ENDPOINT_POWER_ON)

    async def power_off(self):
        await self._send_request(ENDPOINT_POWER_OFF)

    async def power_toggle(self):
        await self._send_request(ENDPOINT_BUTTON_POWER)

    async def timer_toggle(self):
        await self._send_request(ENDPOINT_BUTTON_TIMER)

    async def reset_speed(self):
        await self._send_request(ENDPOINT_SPEED.format(0))

    async def set_speed(self, level: int):
        assert 1 <= level <= 10, "Level must be between 1 and 10"
        await self._send_request(ENDPOINT_SPEED.format(level))

    async def set_speed_in(self, level: int):
        assert 0 <= level <= 10, "Level must be between 0 and 10"
        await self._send_request(ENDPOINT_SPEED_IN.format(level))

    async def set_speed_out(self, level: int):
        assert 0 <= level <= 10, "Level must be between 0 and 10"
        await self._send_request(ENDPOINT_SPEED_OUT.format(level))

    async def set_speed_anti_freeze(self, level: int):
        assert 0 <= level <= 50, "Level must be between 0 and 50"
        await self._send_request(ENDPOINT_SPEED_ANTI_FREEZE.format(level))
