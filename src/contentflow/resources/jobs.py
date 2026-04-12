from __future__ import annotations

import time
from typing import Literal, overload

from contentflow._constants import DEFAULT_POLL_INTERVAL, DEFAULT_POLL_TIMEOUT
from contentflow._exceptions import JobFailedError, JobTimeoutError
from contentflow._utils._polling import next_poll_delay
from contentflow.resources._base import AsyncResource, SyncResource
from contentflow.types.entities import JobEntitiesResponse
from contentflow.types.jobs import JobResponse
from contentflow.types.segments import JobSegmentsResponse
from contentflow.types.speakers import JobSpeakersResponse
from contentflow.types.summaries import JobSummaryResponse
from contentflow.types.topics import JobTopicsResponse
from contentflow.types.transcripts import TranscriptResponse, TranscriptSegment


class Jobs(SyncResource):
    """Manage transcription jobs."""

    def create(self, *, youtube_url: str, email: str | None = None) -> JobResponse:
        """Submit a YouTube video for transcription.

        Args:
            youtube_url: YouTube video URL to transcribe.
            email: Optional email for completion notification.

        Returns:
            Job details with an ``id`` for status polling.
        """
        body: dict = {"youtube_url": youtube_url}
        if email:
            body["email"] = email
        return self._post("/jobs", json=body, response_model=JobResponse)

    def get(self, job_id: str) -> JobResponse:
        """Get the current status and details of a job.

        Args:
            job_id: The job ID returned by :meth:`create`.
        """
        return self._get(f"/jobs/{job_id}", response_model=JobResponse)

    def wait(
        self,
        job_id: str,
        *,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        timeout: float = DEFAULT_POLL_TIMEOUT,
    ) -> JobResponse:
        """Poll a job until it reaches a terminal state.

        Uses exponential backoff starting at *poll_interval*, capped at 10 s.

        Args:
            job_id: The job ID to poll.
            poll_interval: Initial seconds between polls (default 2).
            timeout: Maximum seconds to wait (default 600).

        Returns:
            The completed :class:`~contentflow.types.JobResponse`.

        Raises:
            JobFailedError: If the job fails.
            JobTimeoutError: If *timeout* is exceeded.
        """
        deadline = time.monotonic() + timeout
        attempt = 0
        while True:
            job = self.get(job_id)
            if job.is_completed:
                return job
            if job.is_failed:
                raise JobFailedError(job_id, job.error_message)
            if time.monotonic() >= deadline:
                raise JobTimeoutError(job_id, job.status)
            delay = next_poll_delay(attempt, poll_interval)
            remaining = deadline - time.monotonic()
            time.sleep(min(delay, max(remaining, 0)))
            attempt += 1

    def create_and_wait(
        self,
        *,
        youtube_url: str,
        email: str | None = None,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        timeout: float = DEFAULT_POLL_TIMEOUT,
    ) -> JobResponse:
        """Submit a video and wait for transcription to complete.

        Convenience method combining :meth:`create` and :meth:`wait`.
        """
        job = self.create(youtube_url=youtube_url, email=email)
        return self.wait(job.id, poll_interval=poll_interval, timeout=timeout)

    @overload
    def get_transcript(self, job_id: str, *, format: Literal["json"] = "json") -> TranscriptResponse: ...

    @overload
    def get_transcript(self, job_id: str, *, format: Literal["srt", "markdown", "plain"]) -> str: ...

    def get_transcript(
        self, job_id: str, *, format: str = "json"
    ) -> TranscriptResponse | str:
        """Download the transcript for a completed job.

        Args:
            job_id: The job ID.
            format: Output format — ``"json"``, ``"srt"``, ``"markdown"``, or ``"plain"``.

        Returns:
            :class:`~contentflow.types.TranscriptResponse` for JSON format,
            or a ``str`` for text formats.
        """
        if format == "json":
            response = self._client._request("GET", f"/jobs/{job_id}/transcript", params={"format": "json"})
            data = response.json()
            if isinstance(data, list):
                segments = [TranscriptSegment.model_validate(s) for s in data]
                return TranscriptResponse(segments=segments)
            return TranscriptResponse.model_validate(data)
        return self._get_text(f"/jobs/{job_id}/transcript", params={"format": format})

    def get_summary(self, job_id: str) -> JobSummaryResponse:
        """Get AI-generated summaries with citations for a completed job."""
        return self._get(f"/jobs/{job_id}/summary", response_model=JobSummaryResponse)

    def get_speakers(self, job_id: str) -> JobSpeakersResponse:
        """Get identified speakers for a completed job."""
        return self._get(f"/jobs/{job_id}/speakers", response_model=JobSpeakersResponse)

    def get_segments(self, job_id: str) -> JobSegmentsResponse:
        """Get video segments (topical sections) for a completed job."""
        return self._get(f"/jobs/{job_id}/segments", response_model=JobSegmentsResponse)

    def get_entities(self, job_id: str) -> JobEntitiesResponse:
        """Get entities (companies, people, products) mentioned in a completed job."""
        return self._get(f"/jobs/{job_id}/entities", response_model=JobEntitiesResponse)

    def get_topics(self, job_id: str) -> JobTopicsResponse:
        """Get topic classifications for a completed job."""
        return self._get(f"/jobs/{job_id}/topics", response_model=JobTopicsResponse)


class AsyncJobs(AsyncResource):
    """Manage transcription jobs (async)."""

    async def create(self, *, youtube_url: str, email: str | None = None) -> JobResponse:
        """Submit a YouTube video for transcription."""
        body: dict = {"youtube_url": youtube_url}
        if email:
            body["email"] = email
        return await self._post("/jobs", json=body, response_model=JobResponse)

    async def get(self, job_id: str) -> JobResponse:
        """Get the current status and details of a job."""
        return await self._get(f"/jobs/{job_id}", response_model=JobResponse)

    async def wait(
        self,
        job_id: str,
        *,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        timeout: float = DEFAULT_POLL_TIMEOUT,
    ) -> JobResponse:
        """Poll a job until it reaches a terminal state."""
        import anyio

        deadline = anyio.current_time() + timeout
        attempt = 0
        while True:
            job = await self.get(job_id)
            if job.is_completed:
                return job
            if job.is_failed:
                raise JobFailedError(job_id, job.error_message)
            if anyio.current_time() >= deadline:
                raise JobTimeoutError(job_id, job.status)
            delay = next_poll_delay(attempt, poll_interval)
            remaining = deadline - anyio.current_time()
            await anyio.sleep(min(delay, max(remaining, 0)))
            attempt += 1

    async def create_and_wait(
        self,
        *,
        youtube_url: str,
        email: str | None = None,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        timeout: float = DEFAULT_POLL_TIMEOUT,
    ) -> JobResponse:
        """Submit a video and wait for transcription to complete."""
        job = await self.create(youtube_url=youtube_url, email=email)
        return await self.wait(job.id, poll_interval=poll_interval, timeout=timeout)

    @overload
    async def get_transcript(self, job_id: str, *, format: Literal["json"] = "json") -> TranscriptResponse: ...

    @overload
    async def get_transcript(self, job_id: str, *, format: Literal["srt", "markdown", "plain"]) -> str: ...

    async def get_transcript(
        self, job_id: str, *, format: str = "json"
    ) -> TranscriptResponse | str:
        """Download the transcript for a completed job."""
        if format == "json":
            response = await self._client._request("GET", f"/jobs/{job_id}/transcript", params={"format": "json"})
            data = response.json()
            if isinstance(data, list):
                segments = [TranscriptSegment.model_validate(s) for s in data]
                return TranscriptResponse(segments=segments)
            return TranscriptResponse.model_validate(data)
        return await self._get_text(f"/jobs/{job_id}/transcript", params={"format": format})

    async def get_summary(self, job_id: str) -> JobSummaryResponse:
        """Get AI-generated summaries with citations for a completed job."""
        return await self._get(f"/jobs/{job_id}/summary", response_model=JobSummaryResponse)

    async def get_speakers(self, job_id: str) -> JobSpeakersResponse:
        """Get identified speakers for a completed job."""
        return await self._get(f"/jobs/{job_id}/speakers", response_model=JobSpeakersResponse)

    async def get_segments(self, job_id: str) -> JobSegmentsResponse:
        """Get video segments (topical sections) for a completed job."""
        return await self._get(f"/jobs/{job_id}/segments", response_model=JobSegmentsResponse)

    async def get_entities(self, job_id: str) -> JobEntitiesResponse:
        """Get entities (companies, people, products) mentioned in a completed job."""
        return await self._get(f"/jobs/{job_id}/entities", response_model=JobEntitiesResponse)

    async def get_topics(self, job_id: str) -> JobTopicsResponse:
        """Get topic classifications for a completed job."""
        return await self._get(f"/jobs/{job_id}/topics", response_model=JobTopicsResponse)
