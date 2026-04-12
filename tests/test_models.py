from __future__ import annotations

from contentflow.types import (
    HybridSearchResponse,
    JobEntitiesResponse,
    JobResponse,
    JobSegmentsResponse,
    JobSpeakersResponse,
    JobSummaryResponse,
    JobTopicsResponse,
    SemanticSearchResponse,
    TranscriptResponse,
    TranscriptSegment,
)


class TestJobResponse:
    def test_parse_pending(self, job_pending: dict) -> None:
        job = JobResponse.model_validate(job_pending)
        assert job.id == "job-abc123"
        assert job.status == "PENDING"
        assert not job.is_completed
        assert not job.is_failed
        assert not job.is_terminal

    def test_parse_completed(self, job_completed: dict) -> None:
        job = JobResponse.model_validate(job_completed)
        assert job.is_completed
        assert job.is_terminal
        assert job.audio_duration == 3612.5
        assert job.speaker_count == 3

    def test_is_failed(self) -> None:
        job = JobResponse(id="x", status="FAILED", created_at="2025-01-01T00:00:00Z")
        assert job.is_failed
        assert job.is_terminal


class TestTranscriptResponse:
    def test_parse_list(self, transcript_json: list) -> None:
        segments = [TranscriptSegment.model_validate(s) for s in transcript_json]
        resp = TranscriptResponse(segments=segments)
        assert len(resp.segments) == 2
        assert resp.segments[0].speaker == "Alice Johnson"
        assert resp.segments[1].start == 5.5


class TestSummaryResponse:
    def test_parse(self, summary_json: dict) -> None:
        resp = JobSummaryResponse.model_validate(summary_json)
        assert resp.job_id == "job-abc123"
        assert len(resp.summaries) == 1
        assert resp.summaries[0].prompt_type == "executive_summary"
        assert len(resp.summaries[0].citations) == 1
        assert resp.summaries[0].citations[0].relevance_score == 0.92


class TestSpeakersResponse:
    def test_parse(self, speakers_json: dict) -> None:
        resp = JobSpeakersResponse.model_validate(speakers_json)
        assert len(resp.speakers) == 2
        assert resp.speakers[0].is_host is True
        assert resp.speakers[1].company_org == "StartupCo"


class TestSegmentsResponse:
    def test_parse(self, segments_json: dict) -> None:
        resp = JobSegmentsResponse.model_validate(segments_json)
        assert len(resp.segments) == 2
        assert resp.segments[0].segment_type == "topic"
        assert resp.segments[1].duration == 329.5


class TestEntitiesResponse:
    def test_parse(self, entities_json: dict) -> None:
        resp = JobEntitiesResponse.model_validate(entities_json)
        assert len(resp.entities) == 2
        assert resp.entities[0].canonical_name == "OpenAI"
        assert resp.entities[0].mention_count == 5


class TestTopicsResponse:
    def test_parse(self, topics_json: dict) -> None:
        resp = JobTopicsResponse.model_validate(topics_json)
        assert len(resp.topics) == 2
        assert resp.topics[0].is_primary is True
        assert resp.topics[1].slug == "venture-capital"


class TestHybridSearchResponse:
    def test_parse(self, search_hybrid_json: dict) -> None:
        resp = HybridSearchResponse.model_validate(search_hybrid_json)
        assert resp.found == 2
        assert resp.search_time_ms == 150
        assert len(resp.results) == 1
        assert resp.results[0].rrf_score == 0.95
        assert len(resp.segment_results) == 1


class TestSemanticSearchResponse:
    def test_parse(self, search_semantic_json: dict) -> None:
        resp = SemanticSearchResponse.model_validate(search_semantic_json)
        assert resp.found == 1
        assert resp.reranked is True
        assert resp.results[0].best_chunk_speaker == "Bob Smith"
