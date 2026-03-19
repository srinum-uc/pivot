from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EmployeeCreate(BaseModel):
    name: str
    email: str
    department: str
    current_role: str


class EmployeeOut(BaseModel):
    id: int
    name: str
    email: str
    department: str
    current_role: str
    box_file_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CertificationCreate(BaseModel):
    name: str
    issuer: Optional[str] = None
    obtained_at: Optional[datetime] = None


class CertificationOut(CertificationCreate):
    id: int
    employee_id: int

    class Config:
        from_attributes = True
