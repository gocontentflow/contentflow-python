from __future__ import annotations

import httpx
import pytest
import respx

from contentflow import ContentFlow
from contentflow._exceptions import JobFailedError, JobTimeoutError
from tests.conftest import load_fixture

BASE = "https://api.gocontentflow.com/api/external/v1"


@pytest.fixture()
def client() -> ContentFlow:
    return ContentFlow(api_key="pk_test_123")


class TestJobsWait:
    @respx.mock
    def test_wait_completes(self, client: ContentFlow) -> None:
        pending = load_fixture("job_pending.json")
        completed = load_fixture("job_completed.json")

        route = respx.get(f"{BASE}/jobs/job-abc123")
        route.side_effect = [
            httpx.Response(200, json=pending),
            httpx.Response(200, json=completed),
        ]

        job = client.jobs.wait("job-abc123", poll_interval=0.01, timeout=5)
        assert job.is_completed
        assert route.call_count == 2

    @respx.mock
    def test_wait_fails(self, client: ContentFlow) -> None:
        failed = dict(load_fixture("job_pending.json"))  # type: ignore[arg-type]
        failed["status"] = "FAILED"
        failed["error_message"] = "Download error"

        respx.get(f"{BASE}/jobs/job-abc123").mock(return_value=httpx.Response(200, json=failed))

        with pytest.raises(JobFailedError, match="Download error"):
            client.jobs.wait("job-abc123", poll_interval=0.01, timeout=5)

    @respx.mock
    def test_wait_timeout(self, client: ContentFlow) -> None:
        pending = load_fixture("job_pending.json")
        respx.get(f"{BASE}/jobs/job-abc123").mock(return_value=httpx.Response(200, json=pending))

        with pytest.raises(JobTimeoutError, match="Timed out"):
            client.jobs.wait("job-abc123", poll_interval=0.01, timeout=0.05)
