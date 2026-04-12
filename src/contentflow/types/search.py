from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SearchResultItem(BaseModel):
    """A video-level search result."""

    job_id: str
    title: str | None = None
    youtube_video_id: str | None = None
    rrf_score: float
    best_chunk_text: str
    matched_topics: list[Any] = Field(default_factory=list)
    matched_entities: list[Any] = Field(default_factory=list)


class SegmentResultItem(BaseModel):
    """A segment-level search result."""

    segment_id: str
    job_id: str
    title: str | None = None
    text: str
    start: float
    stop: float
    speakers: list[Any] | None = None
    video_title: str | None = None
    rrf_score: float


class HybridSearchResponse(BaseModel):
    """Response for hybrid keyword + semantic search."""

    query: str
    found: int
    search_time_ms: int
    results: list[SearchResultItem]
    segment_results: list[SegmentResultItem]


class SemanticSearchResultItem(BaseModel):
    """A single semantic search result."""

    job_id: str
    score: float
    similarity_score: float
    title: str | None = None
    youtube_video_id: str | None = None
    best_chunk_text: str
    best_chunk_start: float
    best_chunk_speaker: str | None = None


class SemanticSearchResponse(BaseModel):
    """Response for pure semantic search."""

    query: str
    found: int
    reranked: bool
    results: list[SemanticSearchResultItem]
