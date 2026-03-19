import fitz  # PyMuPDF
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.employee import Employee
from app.models.interest import Certification
from app.schemas.employee import EmployeeCreate, EmployeeOut, CertificationCreate, CertificationOut
from app.services.box_service import upload_resume_to_box
from app.agent.matcher import embed_text

router = APIRouter()


@router.post("/", response_model=EmployeeOut)
async def create_employee(employee: EmployeeCreate, db: AsyncSession = Depends(get_db)):
    db_emp = Employee(**employee.model_dump())
    db.add(db_emp)
    await db.commit()
    await db.refresh(db_emp)
    return db_emp


@router.get("/{employee_id}", response_model=EmployeeOut)
async def get_employee(employee_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp


@router.post("/{employee_id}/resume")
async def upload_resume(
    employee_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    contents = await file.read()

    # Parse text from PDF
    doc = fitz.open(stream=contents, filetype="pdf")
    resume_text = " ".join(page.get_text() for page in doc)

    # Upload to Box
    box_file_id = await upload_resume_to_box(contents, file.filename, employee_id)

    # Generate and store embedding
    embedding = await embed_text(resume_text)
    emp.resume_text = resume_text
    emp.resume_embedding = embedding
    emp.box_file_id = box_file_id

    await db.commit()
    return {"box_file_id": box_file_id, "message": "Resume uploaded and indexed"}


@router.post("/{employee_id}/certifications", response_model=CertificationOut)
async def add_certification(
    employee_id: int,
    cert: CertificationCreate,
    db: AsyncSession = Depends(get_db),
):
    db_cert = Certification(employee_id=employee_id, **cert.model_dump())
    db.add(db_cert)
    await db.commit()
    await db.refresh(db_cert)
    return db_cert
