"""Minimal client for the Israeli iPointer API."""
from __future__ import annotations

import json
import logging
import re
from typing import Any

from aiohttp import ClientError, ClientSession

from .const import API_BASE, APP_ID

_LOGGER = logging.getLogger(__name__)


class IpNothingError(Exception):
    """Base API error."""


class IpAuthError(IpNothingError):
    """Authentication failed."""


class IpApi:
    def __init__(self, session: ClientSession, phone: str, vehicle_number: str) -> None:
        self.session = session
        self.phone = self.normalize_phone(phone)
        self.vehicle_number = re.sub(r"\D", "", vehicle_number)
        self.access_token: str | None = None
        self.refresh_token: str | None = None

    @staticmethod
    def normalize_phone(phone: str) -> str:
        value = re.sub(r"\D", "", phone)
        if value.startswith("972"):
            value = "0" + value[3:]
        return value

    async def _post(self, endpoint: str, payload: dict[str, Any], auth: bool = False) -> Any:
        headers = {"Accept": "application/json"}
        if auth and self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        try:
            async with self.session.post(
                API_BASE + endpoint, json=payload, headers=headers, timeout=25
            ) as response:
                body = await response.text()
                if response.status in (401, 403):
                    raise IpAuthError("iPointer authentication rejected")
                response.raise_for_status()
                try:
                    return json.loads(body) if body else {}
                except ValueError as err:
                    raise IpNothingError("Invalid JSON response from iPointer") from err
        except (ClientError, TimeoutError) as err:
            raise IpNothingError("Unable to connect to iPointer") from err

    async def request_otp(self) -> None:
        await self._post("login/otp", {
            "MobilePhone": self.phone,
            "VNumber": self.vehicle_number,
            "appid": APP_ID,
        })

    async def verify_otp(self, code: str) -> dict[str, Any]:
        result = await self._post("login/otpCheck", {
            "MobilePhone": self.phone,
            "VNumber": self.vehicle_number,
            "Code": code,
        })
        data = self._unwrap(result)
        access = self._first(data, "access_token", "AccessToken", "token", "Token")
        refresh = self._first(data, "refresh_token", "RefreshToken", "refreshToken")
        if not access:
            raise IpAuthError("iPointer did not return an access token")
        self.access_token = str(access)
        self.refresh_token = str(refresh) if refresh else None
        return data if isinstance(data, dict) else {}

    async def refresh(self) -> None:
        if not self.refresh_token:
            raise IpAuthError("No refresh token available")
        result = await self._post("refresh-token", {}, auth=False)
        data = self._unwrap(result)
        access = self._first(data, "access_token", "AccessToken", "token", "Token")
        refresh = self._first(data, "refresh_token", "RefreshToken", "refreshToken")
        if access:
            self.access_token = str(access)
        if refresh:
            self.refresh_token = str(refresh)
        if not self.access_token:
            raise IpAuthError("Token refresh failed")

    @staticmethod
    def _unwrap(value: Any) -> Any:
        if isinstance(value, dict):
            for key in ("data", "Data", "result", "Result", "res"):
                if key in value and isinstance(value[key], (dict, list)):
                    return value[key]
        return value

    @staticmethod
    def _first(value: Any, *keys: str) -> Any:
        if not isinstance(value, dict):
            return None
        for key in keys:
            if value.get(key) not in (None, ""):
                return value[key]
        return None

    async def get_vehicle_info(self) -> dict[str, Any]:
        result = await self._post("VehicleInfo", {"VNumber": self.vehicle_number}, auth=True)
        data = self._unwrap(result)
        if isinstance(data, list):
            data = data[0] if data else {}
        if isinstance(data, dict) and isinstance(data.get("EVTile"), str):
            try:
                tile = json.loads(data["EVTile"])
                if isinstance(tile, list) and tile:
                    data = {**data, **tile[0]}
                elif isinstance(tile, dict):
                    data = {**data, **tile}
            except ValueError:
                pass
        return data if isinstance(data, dict) else {}

    async def get_location(self) -> dict[str, Any]:
        result = await self._post("lastLocation", {"VNumber": self.vehicle_number}, auth=True)
        data = self._unwrap(result)
        if isinstance(data, list):
            data = data[0] if data else {}
        return data if isinstance(data, dict) else {}
