from __future__ import annotations

import httpx
import pytest
import respx

from contentflow import ContentFlow, NotFoundError
from contentflow.types import JobResponse, JobSpeakersResponse, JobSummaryResponse

BASE = "https://api.gocontentflow.com/api/external/v1"


@pytest.fixture()
def client() -> ContentFlow:
    return ContentFlow(api_key="pk_test_123")


class TestJobsCreate:
    @respx.mock
    def test_create_job(self, client: ContentFlow, job_pending: dict) -> None:
        respx.post(f"{BASE}/jobs").mock(return_value=httpx.Response(201, json=job_pending))
        job = client.jobs.create(youtube_url="https://youtube.com/watch?v=dQw4w9WgXcQ")
        assert isinstance(job, JobResponse)
        assert job.id == "job-abc123"
        assert job.status == "PENDING"


class TestJobsGet:
    @respx.mock
    def test_get_job(self, client: ContentFlow, job_completed: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123").mock(return_value=httpx.Response(200, json=job_completed))
        job = client.jobs.get("job-abc123")
        assert job.is_completed
        assert job.speaker_count == 3

    @respx.mock
    def test_get_job_not_found(self, client: ContentFlow) -> None:
        respx.get(f"{BASE}/jobs/bad-id").mock(
            return_value=httpx.Response(404, json={"detail": "Job not found"})
        )
        with pytest.raises(NotFoundError):
            client.jobs.get("bad-id")


class TestJobsTranscript:
    @respx.mock
    def test_get_transcript_json(self, client: ContentFlow, transcript_json: list) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/transcript").mock(
            return_value=httpx.Response(200, json=transcript_json)
        )
        result = client.jobs.get_transcript("job-abc123", format="json")
        assert len(result.segments) == 2
        assert result.segments[0].text.startswith("Welcome")

    @respx.mock
    def test_get_transcript_srt(self, client: ContentFlow) -> None:
        srt_content = "1\n00:00:00,000 --> 00:00:05,500\nHello world\n"
        respx.get(f"{BASE}/jobs/job-abc123/transcript").mock(
            return_value=httpx.Response(200, text=srt_content)
        )
        result = client.jobs.get_transcript("job-abc123", format="srt")
        assert isinstance(result, str)
        assert "Hello world" in result


class TestJobsSummary:
    @respx.mock
    def test_get_summary(self, client: ContentFlow, summary_json: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/summary").mock(
            return_value=httpx.Response(200, json=summary_json)
        )
        result = client.jobs.get_summary("job-abc123")
        assert isinstance(result, JobSummaryResponse)
        assert len(result.summaries) == 1
        assert len(result.summaries[0].citations) == 1


class TestJobsSpeakers:
    @respx.mock
    def test_get_speakers(self, client: ContentFlow, speakers_json: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/speakers").mock(
            return_value=httpx.Response(200, json=speakers_json)
        )
        result = client.jobs.get_speakers("job-abc123")
        assert isinstance(result, JobSpeakersResponse)
        assert result.speakers[0].speaker_name == "Alice Johnson"


class TestJobsEntities:
    @respx.mock
    def test_get_entities(self, client: ContentFlow, entities_json: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/entities").mock(
            return_value=httpx.Response(200, json=entities_json)
        )
        result = client.jobs.get_entities("job-abc123")
        assert result.entities[0].canonical_name == "OpenAI"


class TestJobsTopics:
    @respx.mock
    def test_get_topics(self, client: ContentFlow, topics_json: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/topics").mock(
            return_value=httpx.Response(200, json=topics_json)
        )
        result = client.jobs.get_topics("job-abc123")
        assert result.topics[0].name == "Artificial Intelligence"


class TestJobsSegments:
    @respx.mock
    def test_get_segments(self, client: ContentFlow, segments_json: dict) -> None:
        respx.get(f"{BASE}/jobs/job-abc123/segments").mock(
            return_value=httpx.Response(200, json=segments_json)
        )
        result = client.jobs.get_segments("job-abc123")
        assert len(result.segments) == 2
