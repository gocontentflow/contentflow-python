from __future__ import annotations

import os
import platform
from typing import Any

from contentflow._constants import (
    API_KEY_ENV_VAR,
    API_KEY_HEADER,
    DEFAULT_BASE_URL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
)
from contentflow._version import __version__


class BaseClient:
    """Shared configuration for sync and async clients."""

    api_key: str
    base_url: str
    timeout: float
    max_retries: int

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        from contentflow._exceptions import ContentFlowError

        resolved_key = api_key or os.environ.get(API_KEY_ENV_VAR)
        if not resolved_key:
            raise ContentFlowError(
                f"API key is required. Pass api_key= or set the {API_KEY_ENV_VAR} environment variable."
            )
        self.api_key = resolved_key
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    @property
    def _default_headers(self) -> dict[str, str]:
        return {
            API_KEY_HEADER: self.api_key,
            "Accept": "application/json",
            "Accept-Language": "en",
            "User-Agent": self._user_agent,
        }

    @property
    def _user_agent(self) -> str:
        return f"contentflow-python/{__version__} python/{platform.python_version()}"

    def _build_url(self, path: str) -> str:
        return f"{self.base_url}/api/external/v1{path}"

    def _build_request_kwargs(self, **kwargs: Any) -> dict[str, Any]:
        """Build kwargs for httpx request, merging headers."""
        headers = dict(self._default_headers)
        if extra_headers := kwargs.pop("headers", None):
            headers.update(extra_headers)
        kwargs["headers"] = headers
        kwargs.setdefault("timeout", self.timeout)
        return kwargs
