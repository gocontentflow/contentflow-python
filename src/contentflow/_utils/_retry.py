from __future__ import annotations

import random

from contentflow._constants import INITIAL_RETRY_DELAY, MAX_RETRY_DELAY, RETRY_JITTER


def calculate_retry_delay(attempt: int, retry_after: int | None = None) -> float:
    """Calculate delay before next retry with exponential backoff and jitter."""
    if retry_after is not None and retry_after > 0:
        return float(retry_after)
    delay = min(INITIAL_RETRY_DELAY * (2**attempt), MAX_RETRY_DELAY)
    delay += random.uniform(0, RETRY_JITTER * delay)  # noqa: S311
    return delay
