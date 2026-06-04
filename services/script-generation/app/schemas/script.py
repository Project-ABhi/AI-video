from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class ScriptGenerateRequest(BaseModel):
    topic: str
    niche: str = "Technology News"
    video_type: str = "short"  # short, reel, long
    duration: int = 60  # 30, 60, 180, 600
    use_ollama: bool = False
    trend_id: Optional[str] = None


class ScriptOut(BaseModel):
    id: UUID
    title: str
    hook: Optional[str]
    body: str
    cta: Optional[str]
    video_type: str
    duration_seconds: int
    model_used: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
