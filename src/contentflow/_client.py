from __future__ import annotations

import contextlib
import time
from typing import Any, TypeVar

import httpx

from contentflow._base_client import BaseClient
from contentflow._constants import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, RETRY_STATUS_CODES
from contentflow._exceptions import APIConnectionError, APITimeoutError, ContentFlowError, raise_for_status
from contentflow._utils._retry import calculate_retry_delay

T = TypeVar("T")


class ContentFlow(BaseClient):
    """Synchronous ContentFlow API client.

    Usage::

        from contentflow import ContentFlow

        client = ContentFlow(api_key="pk_live_...")
        job = client.jobs.create(youtube_url="https://youtube.com/watch?v=...")
        job = client.jobs.wait(job.id)
        summary = client.jobs.get_summary(job.id)
    """

    _http_client: httpx.Client

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout, max_retries=max_retries)
        self._http_client = http_client or httpx.Client()

        from contentflow.resources.jobs import Jobs
        from contentflow.resources.search import Search

        self.jobs = Jobs(self)
        self.search = Search(self)

    def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """Make an HTTP request with automatic retries on transient errors."""
        url = self._build_url(path)
        kwargs = self._build_request_kwargs(**kwargs)

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = self._http_client.request(method, url, **kwargs)
            except httpx.TimeoutException as e:
                last_exc = e
                if attempt >= self.max_retries:
                    raise APITimeoutError(
                        f"Request timed out: {method} {path}",
                        request=httpx.Request(method, url),
                    ) from e
                time.sleep(calculate_retry_delay(attempt))
                continue
            except httpx.ConnectError as e:
                last_exc = e
                if attempt >= self.max_retries:
                    raise APIConnectionError(
                        f"Connection error: {method} {path}",
                        request=httpx.Request(method, url),
                    ) from e
                time.sleep(calculate_retry_delay(attempt))
                continue

            if response.status_code in RETRY_STATUS_CODES and attempt < self.max_retries:
                retry_after: int | None = None
                if ra := response.headers.get("Retry-After"):
                    with contextlib.suppress(ValueError):
                        retry_after = int(ra)
                time.sleep(calculate_retry_delay(attempt, retry_after))
                continue

            raise_for_status(response)
            return response

        # Should not reach here, but just in case
        raise ContentFlowError(f"Max retries exceeded for {method} {path}") from last_exc

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http_client.close()

    def __enter__(self) -> ContentFlow:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncContentFlow(BaseClient):
    """Asynchronous ContentFlow API client.

    Usage::

        from contentflow import AsyncContentFlow

        async with AsyncContentFlow(api_key="pk_live_...") as client:
            job = await client.jobs.create(youtube_url="https://youtube.com/watch?v=...")
            job = await client.jobs.wait(job.id)
            summary = await client.jobs.get_summary(job.id)
    """

    _http_client: httpx.AsyncClient

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(api_key=api_key, base_url=base_url, timeout=timeout, max_retries=max_retries)
        self._http_client = http_client or httpx.AsyncClient()

        from contentflow.resources.jobs import AsyncJobs
        from contentflow.resources.search import AsyncSearch

        self.jobs = AsyncJobs(self)
        self.search = AsyncSearch(self)

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """Make an async HTTP request with automatic retries on transient errors."""
        import anyio

        url = self._build_url(path)
        kwargs = self._build_request_kwargs(**kwargs)

        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._http_client.request(method, url, **kwargs)
            except httpx.TimeoutException as e:
                last_exc = e
                if attempt >= self.max_retries:
                    raise APITimeoutError(
                        f"Request timed out: {method} {path}",
                        request=httpx.Request(method, url),
                    ) from e
                await anyio.sleep(calculate_retry_delay(attempt))
                continue
            except httpx.ConnectError as e:
                last_exc = e
                if attempt >= self.max_retries:
                    raise APIConnectionError(
                        f"Connection error: {method} {path}",
                        request=httpx.Request(method, url),
                    ) from e
                await anyio.sleep(calculate_retry_delay(attempt))
                continue

            if response.status_code in RETRY_STATUS_CODES and attempt < self.max_retries:
                retry_after: int | None = None
                if ra := response.headers.get("Retry-After"):
                    with contextlib.suppress(ValueError):
                        retry_after = int(ra)
                await anyio.sleep(calculate_retry_delay(attempt, retry_after))
                continue

            raise_for_status(response)
            return response

        raise ContentFlowError(f"Max retries exceeded for {method} {path}") from last_exc

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._http_client.aclose()

    async def __aenter__(self) -> AsyncContentFlow:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
