import asyncio
import logging
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.employee import Employee
from app.models.job import Job
from app.services.job_ingestion_service import ingest_new_jobs
from app.agent.reranker import rerank_jobs_for_employee, rerank_employees_for_job
from app.agent.matcher import to_pgvector

logger = logging.getLogger(__name__)

# ── Trigger 1: called immediately after a resume is uploaded ─────────────────

async def on_resume_uploaded(employee_id: int) -> None:
    """
    Triggered when a new resume is uploaded.
    Runs matching for this employee against all open jobs.
    Imports notification_service inline to avoid circular imports.
    """
    from app.services.notification_service import notify_employee

    async with AsyncSessionLocal() as db:
        try:
            emp_result = await db.execute(select(Employee).where(Employee.id == employee_id))
            emp = emp_result.scalar_one_or_none()
            if not emp or not emp.resume_embedding:
                return

            # Step 1: vector pre-filter — top 30 open jobs
            rows = await db.execute(
                text("""
                    SELECT id, title, department, description
                    FROM jobs
                    WHERE status = 'open' AND description_embedding IS NOT NULL
                    ORDER BY description_embedding <=> CAST(:embedding AS vector)
                    LIMIT 30
                """),
                {"embedding": to_pgvector(emp.resume_embedding)},
            )
            top30 = [
                {"id": r.id, "title": r.title, "department": r.department, "description": r.description}
                for r in rows.fetchall()
            ]

            if not top30:
                return

            # Step 2: LLM re-rank to top 10, persist results
            results = await rerank_jobs_for_employee(employee_id, emp.resume_text, top30, db)

            # Step 3: notify employee
            if results:
                top = results[0]
                job_result = await db.execute(select(Job).where(Job.id == top.job_id))
                job = job_result.scalar_one_or_none()
                job_title = job.title if job else "a new role"
                await notify_employee(
                    db,
                    employee_id=employee_id,
                    job_id=top.job_id,
                    message=f"New match found: {job_title} — {int(top.llm_score or 0)}% fit",
                )

            logger.info(f"Resume trigger: matched {len(results)} jobs for employee {employee_id}")

        except Exception as e:
            logger.error(f"on_resume_uploaded error for employee {employee_id}: {e}")


# ── Trigger 2: called immediately after a job is manually posted ─────────────

async def on_job_posted(job_id: int) -> None:
    """
    Triggered when HR posts a new job via the UI.
    Runs matching against all employees with resumes and sends notifications.
    """
    from app.services.notification_service import notify_employee, notify_hr

    async with AsyncSessionLocal() as db:
        try:
            job_result = await db.execute(select(Job).where(Job.id == job_id))
            job = job_result.scalar_one_or_none()
            if not job or not job.description_embedding:
                return

            # Vector pre-filter — top 30 employees
            rows = await db.execute(
                text("""
                    SELECT id, name, department, current_role, resume_text
                    FROM employees
                    WHERE resume_embedding IS NOT NULL
                    ORDER BY resume_embedding <=> CAST(:embedding AS vector)
                    LIMIT 30
                """),
                {"embedding": to_pgvector(job.description_embedding)},
            )
            top30 = [
                {
                    "id": r.id,
                    "name": r.name,
                    "department": r.department,
                    "current_role": r.current_role,
                    "resume_text": r.resume_text,
                }
                for r in rows.fetchall()
            ]

            if not top30:
                return

            # LLM re-rank, persist results
            results = await rerank_employees_for_job(job_id, job.description, top30, db)

            # Notify each matched employee + HR
            for mr in results:
                await notify_employee(
                    db,
                    employee_id=mr.employee_id,
                    job_id=job_id,
                    message=f"New job match: {job.title} — {int(mr.llm_score or 0)}% fit",
                )

            await notify_hr(
                db,
                job_id=job_id,
                message=f"{len(results)} internal candidates found for: {job.title}",
            )

            logger.info(f"Job posted trigger: notified {len(results)} employees for job {job_id}")

        except Exception as e:
            logger.error(f"on_job_posted error for job {job_id}: {e}")


# ── Trigger 3: scheduled every 60s to poll Box for new job PDFs ──────────────

async def poll_box_for_new_jobs() -> None:
    """
    Polls the Box /jobs/ folder for new PDFs.
    For each new job: runs matching against all employees with resumes.
    """
    from app.services.notification_service import notify_employee, notify_hr

    async with AsyncSessionLocal() as db:
        try:
            new_job_ids = await ingest_new_jobs(db)
            if not new_job_ids:
                return

            logger.info(f"Box poll: ingested {len(new_job_ids)} new jobs: {new_job_ids}")

            # For each new job, match against all employees with resumes
            emp_rows = await db.execute(
                select(Employee).where(Employee.resume_embedding.isnot(None))
            )
            employees = emp_rows.scalars().all()

            for job_id in new_job_ids:
                job_result = await db.execute(select(Job).where(Job.id == job_id))
                job = job_result.scalar_one_or_none()
                if not job or not job.description_embedding:
                    continue

                # Step 1: vector pre-filter — top 30 employees
                rows = await db.execute(
                    text("""
                        SELECT id, name, department, current_role, resume_text
                        FROM employees
                        WHERE resume_embedding IS NOT NULL
                        ORDER BY resume_embedding <=> CAST(:embedding AS vector)
                        LIMIT 30
                    """),
                    {"embedding": to_pgvector(job.description_embedding)},
                )
                top30 = [
                    {
                        "id": r.id,
                        "name": r.name,
                        "department": r.department,
                        "current_role": r.current_role,
                        "resume_text": r.resume_text,
                    }
                    for r in rows.fetchall()
                ]

                if not top30:
                    continue

                # Step 2: LLM re-rank, persist results
                results = await rerank_employees_for_job(job_id, job.description, top30, db)

                # Step 3: notify each matched employee + HR
                for mr in results:
                    await notify_employee(
                        db,
                        employee_id=mr.employee_id,
                        job_id=job_id,
                        message=f"New job match: {job.title} — {int(mr.llm_score or 0)}% fit",
                    )

                await notify_hr(
                    db,
                    job_id=job_id,
                    message=f"{len(results)} internal candidates found for: {job.title}",
                )

            logger.info(f"Box poll: completed matching for {len(new_job_ids)} new jobs")

        except Exception as e:
            logger.error(f"poll_box_for_new_jobs error: {e}")


# ── Scheduler setup ───────────────────────────────────────────────────────────

_scheduler_task: asyncio.Task | None = None


async def _run_scheduler() -> None:
    """Runs the Box polling loop every 60 seconds."""
    while True:
        await poll_box_for_new_jobs()
        await asyncio.sleep(60)


def start_background_agent() -> None:
    """Start the background agent scheduler. Call once on app startup."""
    global _scheduler_task
    loop = asyncio.get_event_loop()
    _scheduler_task = loop.create_task(_run_scheduler())
    logger.info("Background agent started (60s Box polling interval)")


def stop_background_agent() -> None:
    global _scheduler_task
    if _scheduler_task:
        _scheduler_task.cancel()
        _scheduler_task = None
