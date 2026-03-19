import enum
from sqlalchemy import Column, Integer, Text, DateTime, Boolean, Enum, ForeignKey
from datetime import datetime
from app.core.database import Base


class RecipientType(str, enum.Enum):
    employee = "employee"
    hr = "hr"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    recipient_id = Column(Integer, nullable=False, index=True)
    recipient_type = Column(Enum(RecipientType), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
