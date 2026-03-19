from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.job import JobStatus


class JobCreate(BaseModel):
    title: str
    department: str
    description: str
    workday_id: Optional[str] = None


class JobOut(BaseModel):
    id: int
    title: str
    department: str
    description: str
    status: JobStatus
    workday_id: Optional[str] = None
    posted_at: datetime

    class Config:
        from_attributes = True


class JobMatch(BaseModel):
    job: JobOut
    similarity_score: float
    match_type: str  # "direct" | "lateral" | "vertical"
