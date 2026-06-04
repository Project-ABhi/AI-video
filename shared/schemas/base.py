from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional


class APIResponse(BaseModel):
    success: bool = True
    message: str = "OK"
    data: Optional[dict | list] = None


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int


class HealthResponse(BaseModel):
    service: str
    status: str = "healthy"
    version: str = "1.0.0"
    timestamp: datetime
