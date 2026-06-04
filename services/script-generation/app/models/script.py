from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from shared.models.base import Base


class Script(Base):
    __tablename__ = "scripts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trend_id = Column(UUID(as_uuid=True), nullable=True)
    niche_id = Column(Integer, nullable=True)
    title = Column(String(500), nullable=False)
    hook = Column(Text)
    body = Column(Text, nullable=False)
    cta = Column(Text)
    video_type = Column(String(20), default="short")
    duration_seconds = Column(Integer, default=60)
    language = Column(String(10), default="en")
    model_used = Column(String(50))
    status = Column(String(20), default="draft")
    metadata_ = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
