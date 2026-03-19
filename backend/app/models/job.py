import enum
from sqlalchemy import Column, String, Integer, Text, DateTime, Enum
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from datetime import datetime
from app.core.database import Base


class JobStatus(str, enum.Enum):
    open = "open"
    closed = "closed"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    department = Column(String)
    description = Column(Text, nullable=False)
    description_embedding = Column(Vector(384))
    status = Column(Enum(JobStatus), default=JobStatus.open)
    workday_id = Column(String, unique=True, nullable=True)
    posted_at = Column(DateTime, default=datetime.utcnow)

    interests = relationship("Interest", back_populates="job")
    match_results = relationship("MatchResult", back_populates="job")
