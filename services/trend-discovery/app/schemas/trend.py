from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional


class TrendOut(BaseModel):
    id: UUID
    title: str
    source: str
    score: float
    url: Optional[str] = None
    status: str
    niche_id: Optional[int] = None
    fetched_at: datetime

    class Config:
        from_attributes = True


class TrendFetchRequest(BaseModel):
    niche: Optional[str] = None
    sources: Optional[list[str]] = None  # google_trends, reddit, hackernews, rss


class NicheOut(BaseModel):
    id: int
    name: str
    is_active: bool

    class Config:
        from_attributes = True
