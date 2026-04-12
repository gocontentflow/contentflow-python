from __future__ import annotations

from contentflow._utils._retry import calculate_retry_delay


class TestRetryDelay:
    def test_respects_retry_after(self) -> None:
        delay = calculate_retry_delay(attempt=0, retry_after=30)
        assert delay == 30.0

    def test_exponential_backoff(self) -> None:
        d0 = calculate_retry_delay(attempt=0)
        d1 = calculate_retry_delay(attempt=1)
        d2 = calculate_retry_delay(attempt=2)
        # Each attempt should be roughly double (with jitter)
        assert d0 < d1 < d2

    def test_capped_at_max(self) -> None:
        delay = calculate_retry_delay(attempt=20)
        assert delay <= 10.0  # MAX_RETRY_DELAY(8) + jitter

    def test_first_attempt_small(self) -> None:
        delay = calculate_retry_delay(attempt=0)
        assert delay < 1.0  # INITIAL(0.5) + jitter
