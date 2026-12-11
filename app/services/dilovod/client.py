# DilovodClient
# Файл:
# app / services / dilovod / client.py
# Ничего не знает о Cashalot.
# Умеет только:
# Python
# get_object()
# save_object()
# request()
# call()
# ________________________________________

from __future__ import annotations

import httpx

from app.core.config import settings
from app.core.exceptions import (
    DilovodError,
)


class DilovodClient:

    def __init__(self) -> None:
        self.base_url = settings.dilovod_api_url
        self.api_key = settings.dilovod_api_key

    async def _call(
        self,
        action: str,
        params: dict | None = None,
    ) -> dict:

        payload = {
            "version": "0.25",
            "key": self.api_key,
            "action": action,
            "params": params or {},
        }

        async with httpx.AsyncClient(
            timeout=60,
        ) as client:

            response = await client.post(
                self.base_url,
                json=payload,
            )

        response.raise_for_status()

        result = response.json()

        if result.get("errCode"):
            raise DilovodError(
                result.get("errText", "Dilovod API error")
            )

        return result

    async def get_object(
        self,
        object_id: str,
    ) -> dict:

        result = await self._call(
            action="getObject",
            params={
                "id": object_id,
            },
        )

        return result

    async def save_object(
        self,
        obj: dict,
    ) -> dict:

        result = await self._call(
            action="saveObject",
            params=obj,
        )

        return result

    async def ping(self) -> bool:

        try:
            await self._call(
                action="getVersion",
            )

            return True

        except Exception:
            return False