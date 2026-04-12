from __future__ import annotations

import httpx


class ContentFlowError(Exception):
    """Base exception for all SDK errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class APIError(ContentFlowError):
    """Base for all API-related errors."""

    def __init__(self, message: str, *, request: httpx.Request, body: object = None) -> None:
        super().__init__(message)
        self.request = request
        self.body = body


class APIConnectionError(APIError):
    """Network-level failure (DNS, connection refused, etc.)."""


class APITimeoutError(APIConnectionError):
    """Request timed out."""


class APIStatusError(APIError):
    """API returned a non-success HTTP status code."""

    status_code: int

    def __init__(
        self,
        message: str,
        *,
        response: httpx.Response,
        body: object = None,
    ) -> None:
        super().__init__(message, request=response.request, body=body)
        self.response = response
        self.status_code = response.status_code


class BadRequestError(APIStatusError):
    """400 Bad Request."""

    status_code = 400


class AuthenticationError(APIStatusError):
    """401 Unauthorized — invalid or missing API key."""

    status_code = 401


class PermissionDeniedError(APIStatusError):
    """403 Forbidden — API key lacks required scope."""

    status_code = 403


class NotFoundError(APIStatusError):
    """404 Not Found."""

    status_code = 404


class RateLimitError(APIStatusError):
    """429 Too Many Requests."""

    status_code = 429

    def __init__(
        self,
        message: str,
        *,
        response: httpx.Response,
        body: object = None,
    ) -> None:
        super().__init__(message, response=response, body=body)
        headers = response.headers
        self.retry_after: int | None = _parse_int(headers.get("Retry-After"))
        self.limit: int | None = _parse_int(headers.get("X-RateLimit-Limit"))
        self.remaining: int | None = _parse_int(headers.get("X-RateLimit-Remaining"))
        self.reset: int | None = _parse_int(headers.get("X-RateLimit-Reset"))


class InternalServerError(APIStatusError):
    """5xx Server Error."""

    status_code = 500


# Domain-specific exceptions


class JobFailedError(ContentFlowError):
    """Raised by jobs.wait() when the job reaches 'failed' status."""

    def __init__(self, job_id: str, error_message: str | None = None) -> None:
        msg = f"Job {job_id} failed"
        if error_message:
            msg += f": {error_message}"
        super().__init__(msg)
        self.job_id = job_id
        self.error_message = error_message


class JobTimeoutError(ContentFlowError):
    """Raised by jobs.wait() when polling exceeds the timeout."""

    def __init__(self, job_id: str, last_status: str) -> None:
        super().__init__(f"Timed out waiting for job {job_id} (last status: {last_status})")
        self.job_id = job_id
        self.last_status = last_status


# Helpers


def _parse_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


_STATUS_CODE_TO_EXCEPTION: dict[int, type[APIStatusError]] = {
    400: BadRequestError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    429: RateLimitError,
}


def raise_for_status(response: httpx.Response) -> None:
    """Raise an appropriate exception for non-2xx responses."""
    if response.is_success:
        return

    try:
        body = response.json()
    except Exception:
        body = response.text or None

    message = str(body.get("detail", body) if isinstance(body, dict) else body)

    exc_class = _STATUS_CODE_TO_EXCEPTION.get(response.status_code)
    if exc_class is None:
        exc_class = InternalServerError if response.status_code >= 500 else APIStatusError

    raise exc_class(message, response=response, body=body)
