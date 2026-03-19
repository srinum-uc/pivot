from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.job import Job
from app.schemas.job import JobCreate, JobOut
from app.agent.matcher import embed_text

router = APIRouter()


@router.post("/", response_model=JobOut)
async def create_job(job: JobCreate, db: AsyncSession = Depends(get_db)):
    embedding = await embed_text(job.description)
    db_job = Job(**job.model_dump(), description_embedding=embedding)
    db.add(db_job)
    await db.commit()
    await db.refresh(db_job)
    return db_job


@router.get("/", response_model=list[JobOut])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Job).where(Job.status == "open"))
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
