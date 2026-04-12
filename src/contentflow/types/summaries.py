from __future__ import annotations

from pydantic import BaseModel


class CitationItem(BaseModel):
    """A citation linking summary text to source material."""

    id: str
    transcript_id: str | None = None
    chunk_id: str | None = None
    summary_text: str
    relevance_score: float | None = None
    citation_type: str | None = None


class SummaryItem(BaseModel):
    """An AI-generated content summary with citations."""

    model_config = {"protected_namespaces": ()}

    id: str
    prompt_type: str
    content: str
    model_used: str | None = None
    citations: list[CitationItem]


class JobSummaryResponse(BaseModel):
    """Response containing AI summaries and citations for a job."""

    job_id: str
    summaries: list[SummaryItem]
