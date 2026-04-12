from __future__ import annotations

from pydantic import BaseModel


class JobResponse(BaseModel):
    """Job details response."""

    id: str
    youtube_url: str | None = None
    youtube_video_id: str | None = None
    status: str
    progress: int | None = None
    audio_duration: float | None = None
    speaker_count: int | None = None
    segment_count: int | None = None
    error_message: str | None = None
    created_at: str
    completed_at: str | None = None

    @property
    def is_completed(self) -> bool:
        return self.status.lower() == "completed"

    @property
    def is_failed(self) -> bool:
        return self.status.lower() in ("failed", "permanently_failed")

    @property
    def is_terminal(self) -> bool:
        return self.is_completed or self.is_failed
