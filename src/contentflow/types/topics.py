from __future__ import annotations

from pydantic import BaseModel


class TopicItem(BaseModel):
    """A topic assigned to segments in the content."""

    id: str
    name: str
    slug: str | None = None
    confidence: float | None = None
    is_primary: bool | None = None


class JobTopicsResponse(BaseModel):
    """Response containing topics assigned to a job."""

    job_id: str
    topics: list[TopicItem]
