from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from app.core.database import get_db
from app.models.job import Job
from app.models.employee import Employee
from app.models.interest import Interest
from app.services.notification_service import notify_employee
from app.agent.matcher import to_pgvector

router = APIRouter()


@router.get("/jobs/{job_id}/candidates")
async def get_candidates_for_job(
    job_id: int, limit: int = 10, db: AsyncSession = Depends(get_db)
):
    """Top internal candidates ranked by Claude LLM score, falling back to vector similarity."""
    from app.models.match_result import MatchResult

    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.description_embedding is None:
        return []

    # Use Claude re-ranked scores if available
    cached = await db.execute(
        select(MatchResult, Employee)
        .join(Employee, Employee.id == MatchResult.employee_id)
        .where(MatchResult.job_id == job_id)
        .order_by(MatchResult.llm_score.desc())
        .limit(limit)
    )
    cached_rows = cached.all()

    if cached_rows:
        return [
            {
                "employee": {
                    "id": emp.id,
                    "name": emp.name,
                    "email": emp.email,
                    "department": emp.department,
                    "current_role": emp.current_role,
                },
                "fit_score": round((mr.llm_score or 0) / 100.0, 3),
            }
            for mr, emp in cached_rows
        ]

    # Fallback: pgvector cosine similarity
    rows = await db.execute(
        text("""
            SELECT id, name, email, department, current_role,
                   1 - (resume_embedding <=> CAST(:embedding AS vector)) AS score
            FROM employees
            WHERE resume_embedding IS NOT NULL
            ORDER BY resume_embedding <=> CAST(:embedding AS vector)
            LIMIT :limit
        """),
        {"embedding": to_pgvector(job.description_embedding), "limit": limit},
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


@router.get("/jobs/{job_id}/candidates/{employee_id}/breakdown")
async def get_candidate_breakdown(
    job_id: int, employee_id: int, db: AsyncSession = Depends(get_db)
):
    """AI-generated detailed match breakdown for a specific candidate and job."""
    from app.agent.candidate_breakdown import analyze_candidate_breakdown

    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    emp_result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = emp_result.scalar_one_or_none()

    if not job or not emp:
        raise HTTPException(status_code=404, detail="Job or employee not found")
    if not emp.resume_text:
        raise HTTPException(status_code=400, detail="Employee has no resume uploaded")

    return await analyze_candidate_breakdown(emp.resume_text, job.description)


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


from pydantic import BaseModel as PydanticBase


class OutreachRequest(PydanticBase):
    message: str


@router.post("/jobs/{job_id}/outreach/{employee_id}")
async def send_outreach(
    job_id: int,
    employee_id: int,
    body: OutreachRequest,
    db: AsyncSession = Depends(get_db),
):
    """HR sends an outreach message to a candidate. Persists outreach and notifies the employee."""
    from app.models.outreach import Outreach
    from app.services.notification_service import notify_employee

    outreach = Outreach(employee_id=employee_id, job_id=job_id, message=body.message)
    db.add(outreach)
    await db.commit()

    # Notify the employee via the notification system
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    job_title = job.title if job else "a role"

    await notify_employee(
        db,
        employee_id=employee_id,
        job_id=job_id,
        message=f"HR reached out about: {job_title} — \"{body.message[:80]}\"",
    )

    return {"message": "Outreach sent"}
