from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class SegmentItem(BaseModel):
    """A topical section of the video."""

    id: str
    title: str | None = None
    segment_type: str | None = None
    start: float | None = None
    stop: float | None = None
    duration: float | None = None
    speakers: list[Any] | None = None
    topic_summary: str | None = None


class JobSegmentsResponse(BaseModel):
    """Response containing video segments for a job."""

    job_id: str
    segments: list[SegmentItem]
