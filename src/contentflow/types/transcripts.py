from __future__ import annotations

from pydantic import BaseModel


class TranscriptSegment(BaseModel):
    """A single transcript segment with speaker and timing."""

    text: str
    start: float
    stop: float
    speaker: str | None = None


class TranscriptResponse(BaseModel):
    """Response containing transcript segments (JSON format)."""

    segments: list[TranscriptSegment]
