import fitz  # PyMuPDF
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.job import Job
from app.services.box_service import list_jobs_folder, download_file
from app.agent.matcher import embed_text


def _extract_title_and_department(filename: str, text: str) -> tuple[str, str]:
    """
    Best-effort extraction of title and department from filename or PDF text.
    Filename format expected: 'Title_Department.pdf' or just 'Title.pdf'
    Falls back to first non-empty line of PDF text.
    """
    base = filename.replace(".pdf", "").replace("_", " ").replace("-", " ")
    parts = base.split("  ")
    if len(parts) >= 2:
        return parts[0].strip(), parts[1].strip()

    # Fall back to first line of PDF text
    first_lines = [l.strip() for l in text.splitlines() if l.strip()]
    title = first_lines[0] if first_lines else base
    department = first_lines[1] if len(first_lines) > 1 else "Unknown"
    return title, department


async def ingest_new_jobs(db: AsyncSession) -> list[int]:
    """
    Polls the Box /jobs/ folder for PDFs not yet in the DB.
    Parses, embeds, and inserts each new job.
    Returns list of newly created job IDs.
    """
    box_files = list_jobs_folder()
    new_job_ids = []

    for file_meta in box_files:
        box_file_id = file_meta["id"]
        filename = file_meta["name"]

        # Skip if already ingested (workday_id stores the Box file ID)
        existing = await db.execute(select(Job).where(Job.workday_id == box_file_id))
        if existing.scalar_one_or_none():
            continue

        # Download and parse PDF
        file_bytes = download_file(box_file_id)
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        description = " ".join(page.get_text() for page in doc)

        if not description.strip():
            continue

        title, department = _extract_title_and_department(filename, description)
        embedding = await embed_text(description)

        job = Job(
            title=title,
            department=department,
            description=description,
            description_embedding=embedding,
            workday_id=box_file_id,
        )
        db.add(job)
        await db.flush()  # get the id without full commit
        new_job_ids.append(job.id)

    if new_job_ids:
        await db.commit()

    return new_job_ids
