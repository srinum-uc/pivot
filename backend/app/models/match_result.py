from sqlalchemy import Column, Integer, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False, index=True)
    vector_score = Column(Float)
    llm_score = Column(Float)
    reasoning = Column(Text)
    matched_skills = Column(JSON)
    missing_skills = Column(JSON)
    next_steps = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="match_results")
    job = relationship("Job", back_populates="match_results")
