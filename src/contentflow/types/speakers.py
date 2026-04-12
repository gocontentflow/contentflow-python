from __future__ import annotations

from pydantic import BaseModel


class SpeakerItem(BaseModel):
    """An identified speaker in the content."""

    speaker_id: str
    speaker_name: str | None = None
    company_org: str | None = None
    role_in_content: str | None = None
    is_host: bool | None = None


class JobSpeakersResponse(BaseModel):
    """Response containing identified speakers for a job."""

    job_id: str
    speakers: list[SpeakerItem]
