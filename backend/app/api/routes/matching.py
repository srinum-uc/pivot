from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from app.core.database import get_db
from app.models.employee import Employee
from app.models.job import Job
from app.models.interest import Interest
from app.schemas.job import JobMatch, JobOut
from app.agent.gap_analyzer import analyze_gap
from app.agent.career_path import suggest_career_path

router = APIRouter()


@router.get("/{employee_id}/jobs", response_model=list[JobMatch])
async def match_jobs_for_employee(
    employee_id: int, limit: int = 10, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp or emp.resume_embedding is None:
        raise HTTPException(status_code=404, detail="Employee or resume not found")

    rows = await db.execute(
        text("""
            SELECT id, title, department, description, status, workday_id, posted_at,
                   1 - (description_embedding <=> CAST(:embedding AS vector)) AS score
            FROM jobs
            WHERE status = 'open' AND description_embedding IS NOT NULL
            ORDER BY description_embedding <=> CAST(:embedding AS vector)
            LIMIT :limit
        """),
        {"embedding": str(emp.resume_embedding), "limit": limit},
    )

    matches = []
    for row in rows.fetchall():
        job_out = JobOut(
            id=row.id,
            title=row.title,
            department=row.department,
            description=row.description,
            status=row.status,
            workday_id=row.workday_id,
            posted_at=row.posted_at,
        )
        score = float(row.score)
        match_type = "direct" if score > 0.85 else "lateral" if score > 0.70 else "vertical"
        matches.append(JobMatch(job=job_out, similarity_score=round(score, 3), match_type=match_type))

    return matches


@router.get("/{employee_id}/gap/{job_id}")
async def get_skill_gap(
    employee_id: int, job_id: int, db: AsyncSession = Depends(get_db)
):
    emp_result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = emp_result.scalar_one_or_none()
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()

    if not emp or not job:
        raise HTTPException(status_code=404, detail="Employee or job not found")

    return await analyze_gap(emp.resume_text, job.description)


@router.get("/{employee_id}/career-path")
async def get_career_path(employee_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    return await suggest_career_path(emp.current_role, emp.resume_text)


@router.post("/{employee_id}/interest/{job_id}")
async def express_interest(
    employee_id: int, job_id: int, db: AsyncSession = Depends(get_db)
):
    existing = await db.execute(
        select(Interest).where(
            Interest.employee_id == employee_id, Interest.job_id == job_id
        )
    )
    if existing.scalar_one_or_none():
        return {"message": "Interest already recorded"}

    db.add(Interest(employee_id=employee_id, job_id=job_id))
    await db.commit()
    return {"message": "Interest recorded"}
