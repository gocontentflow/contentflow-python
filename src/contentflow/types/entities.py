from __future__ import annotations

from pydantic import BaseModel


class EntityItem(BaseModel):
    """An entity (company, person, product) mentioned in the content."""

    id: str
    canonical_name: str
    entity_type: str | None = None
    mention_count: int | None = None


class JobEntitiesResponse(BaseModel):
    """Response containing entities mentioned in a job."""

    job_id: str
    entities: list[EntityItem]
