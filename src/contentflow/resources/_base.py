from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

if TYPE_CHECKING:
    from contentflow._client import AsyncContentFlow, ContentFlow


class SyncResource:
    _client: ContentFlow

    def __init__(self, client: ContentFlow) -> None:
        self._client = client

    def _get(self, path: str, *, params: dict[str, Any] | None = None, response_model: type[T]) -> T:
        kwargs: dict[str, Any] = {}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        response = self._client._request("GET", path, **kwargs)
        return response_model.model_validate(response.json())

    def _get_text(self, path: str, *, params: dict[str, Any] | None = None) -> str:
        kwargs: dict[str, Any] = {}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        response = self._client._request("GET", path, **kwargs)
        return response.text

    def _post(self, path: str, *, json: dict[str, Any] | None = None, response_model: type[T]) -> T:
        kwargs: dict[str, Any] = {}
        if json:
            kwargs["json"] = json
        response = self._client._request("POST", path, **kwargs)
        return response_model.model_validate(response.json())


class AsyncResource:
    _client: AsyncContentFlow

    def __init__(self, client: AsyncContentFlow) -> None:
        self._client = client

    async def _get(self, path: str, *, params: dict[str, Any] | None = None, response_model: type[T]) -> T:
        kwargs: dict[str, Any] = {}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        response = await self._client._request("GET", path, **kwargs)
        return response_model.model_validate(response.json())

    async def _get_text(self, path: str, *, params: dict[str, Any] | None = None) -> str:
        kwargs: dict[str, Any] = {}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        response = await self._client._request("GET", path, **kwargs)
        return response.text

    async def _post(self, path: str, *, json: dict[str, Any] | None = None, response_model: type[T]) -> T:
        kwargs: dict[str, Any] = {}
        if json:
            kwargs["json"] = json
        response = await self._client._request("POST", path, **kwargs)
        return response_model.model_validate(response.json())
