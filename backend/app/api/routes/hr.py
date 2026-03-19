from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from app.core.database import get_db
from app.models.job import Job
from app.models.employee import Employee
from app.models.interest import Interest

router = APIRouter()


@router.get("/jobs/{job_id}/candidates")
async def get_candidates_for_job(
    job_id: int, limit: int = 10, db: AsyncSession = Depends(get_db)
):
    """Top internal candidates ranked by semantic fit to this job."""
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.description_embedding is None:
        return []

    rows = await db.execute(
        text("""
            SELECT id, name, email, department, current_role,
                   1 - (resume_embedding <=> CAST(:embedding AS vector)) AS score
            FROM employees
            WHERE resume_embedding IS NOT NULL
            ORDER BY resume_embedding <=> CAST(:embedding AS vector)
            LIMIT :limit
        """),
        {"embedding": str(job.description_embedding), "limit": limit},
    )

    return [
        {
            "employee": {
                "id": r.id,
                "name": r.name,
                "email": r.email,
                "department": r.department,
                "current_role": r.current_role,
            },
            "fit_score": round(float(r.score), 3),
        }
        for r in rows.fetchall()
    ]


@router.get("/jobs/{job_id}/interested")
async def get_interested_employees(job_id: int, db: AsyncSession = Depends(get_db)):
    """Employees who explicitly expressed interest in this job."""
    result = await db.execute(
        select(Employee)
        .join(Interest, Interest.employee_id == Employee.id)
        .where(Interest.job_id == job_id)
    )
    return [
        {
            "id": e.id,
            "name": e.name,
            "email": e.email,
            "department": e.department,
            "current_role": e.current_role,
        }
        for e in result.scalars().all()
    ]


@router.get("/jobs")
async def list_all_jobs_with_stats(db: AsyncSession = Depends(get_db)):
    """All jobs with interested-employee counts for HR dashboard."""
    rows = await db.execute(
        text("""
            SELECT j.id, j.title, j.department, j.status, j.posted_at,
                   COUNT(i.id) AS interest_count
            FROM jobs j
            LEFT JOIN interests i ON i.job_id = j.id
            GROUP BY j.id
            ORDER BY j.posted_at DESC
        """)
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "department": r.department,
            "status": r.status,
            "posted_at": r.posted_at,
            "interest_count": r.interest_count,
        }
        for r in rows.fetchall()
    ]
