from __future__ import annotations

from contentflow._constants import DEFAULT_POLL_INTERVAL, MAX_POLL_INTERVAL


def next_poll_delay(attempt: int, base_interval: float = DEFAULT_POLL_INTERVAL) -> float:
    """Calculate the next poll delay with exponential backoff, capped at MAX_POLL_INTERVAL."""
    delay = min(base_interval * (1.5**attempt), MAX_POLL_INTERVAL)
    return delay
