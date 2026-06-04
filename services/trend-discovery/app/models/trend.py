from sqlalchemy import Column, String, Float, Integer, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from shared.models.base import Base


class Niche(Base):
    __tablename__ = "niches"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    keywords = Column(JSON, default=[])
    created_at = Column(DateTime, default=func.now())


class Trend(Base):
    __tablename__ = "trends"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    niche_id = Column(Integer, ForeignKey("niches.id"), nullable=True)
    title = Column(String(500), nullable=False)
    source = Column(String(50), nullable=False)
    score = Column(Float, default=0)
    url = Column(String, nullable=True)
    metadata_ = Column("metadata", JSON, default={})
    status = Column(String(20), default="new")
    fetched_at = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())
