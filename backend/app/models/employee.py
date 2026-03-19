from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from datetime import datetime
from app.core.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    department = Column(String)
    current_role = Column(String)
    resume_text = Column(Text)
    resume_embedding = Column(Vector(384))  # all-MiniLM-L6-v2 outputs 384 dims
    box_file_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    interests = relationship("Interest", back_populates="employee")
    certifications = relationship("Certification", back_populates="employee")
    match_results = relationship("MatchResult", back_populates="employee")
