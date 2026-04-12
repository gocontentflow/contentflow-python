from __future__ import annotations

import httpx
import pytest

from contentflow._exceptions import (
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    raise_for_status,
)


def _make_response(status_code: int, json_body: dict | None = None, headers: dict | None = None) -> httpx.Response:
    import json

    content = json.dumps(json_body or {}).encode()
    return httpx.Response(
        status_code=status_code,
        content=content,
        headers=headers or {},
        request=httpx.Request("GET", "https://example.com/test"),
    )


class TestRaiseForStatus:
    def test_200_no_raise(self) -> None:
        resp = _make_response(200, {"ok": True})
        raise_for_status(resp)  # should not raise

    def test_400(self) -> None:
        with pytest.raises(BadRequestError) as exc_info:
            raise_for_status(_make_response(400, {"detail": "bad input"}))
        assert exc_info.value.status_code == 400
        assert "bad input" in str(exc_info.value)

    def test_401(self) -> None:
        with pytest.raises(AuthenticationError):
            raise_for_status(_make_response(401, {"detail": "invalid key"}))

    def test_403(self) -> None:
        with pytest.raises(PermissionDeniedError):
            raise_for_status(_make_response(403, {"detail": "insufficient scope"}))

    def test_404(self) -> None:
        with pytest.raises(NotFoundError):
            raise_for_status(_make_response(404, {"detail": "not found"}))

    def test_429_rate_limit(self) -> None:
        headers = {
            "Retry-After": "60",
            "X-RateLimit-Limit": "100",
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": "1700000000",
        }
        with pytest.raises(RateLimitError) as exc_info:
            raise_for_status(_make_response(429, {"detail": "rate limited"}, headers=headers))
        err = exc_info.value
        assert err.retry_after == 60
        assert err.limit == 100
        assert err.remaining == 0
        assert err.reset == 1700000000

    def test_500(self) -> None:
        with pytest.raises(InternalServerError):
            raise_for_status(_make_response(500, {"detail": "server error"}))
