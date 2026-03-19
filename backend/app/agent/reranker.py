import json
import anthropic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.core.config import settings
from app.models.match_result import MatchResult

client = anthropic.AnthropicBedrock(
    aws_access_key=settings.aws_access_key_id,
    aws_secret_key=settings.aws_secret_access_key,
    aws_region=settings.aws_region,
)

RERANK_PROMPT = """You are an expert talent matching advisor at the University of Chicago.

Given an employee's resume and a list of job openings, evaluate each job and return the TOP 10 best matches.

Score each job 0-100 considering:
- Business impact alignment: does the employee's past work (projects, cost savings, efficiency gains) align with what this role needs?
- Problem-solving fit: do the types of problems they solved match this role's challenges?
- Domain expertise: supply chain, finance, research, IT, etc.
- Career progression logic: is this a sensible next step from their current role?
- Quantitative achievements: do their measurable results ($ saved, % improvement, scale) match the role's expectations?

Return ONLY a JSON array of the top 10, ordered by score descending:
[
  {
    "job_id": <int>,
    "score": <int 0-100>,
    "reasoning": "<2-3 sentence explanation>",
    "matched_skills": ["skill1", "skill2"],
    "missing_skills": ["skill1", "skill2"],
    "next_steps": ["step1", "step2"]
  },
  ...
]
Return ONLY the JSON array, no other text."""


async def rerank_jobs_for_employee(
    employee_id: int,
    resume_text: str,
    top30_jobs: list[dict],
    db: AsyncSession,
) -> list[MatchResult]:
    """
    Takes top-30 vector-filtered jobs, re-ranks with Claude to top 10.
    Persists results to match_results table (replaces prior results for this employee).
    Returns list of MatchResult objects.
    """
    if not top30_jobs or not resume_text:
        return []

    jobs_context = "\n\n".join(
        f"JOB_ID={j['id']} | {j['title']} ({j['department']})\n{j['description'][:800]}"
        for j in top30_jobs
    )

    message = client.messages.create(
        model=settings.bedrock_model_id,
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": (
                    f"EMPLOYEE RESUME:\n{resume_text[:3000]}\n\n"
                    f"JOB OPENINGS TO EVALUATE:\n{jobs_context}\n\n"
                    f"{RERANK_PROMPT}"
                ),
            }
        ],
    )

    try:
        ranked = json.loads(message.content[0].text)
    except json.JSONDecodeError:
        return []

    # Delete existing match results for this employee before inserting fresh ones
    await db.execute(delete(MatchResult).where(MatchResult.employee_id == employee_id))

    results = []
    for item in ranked[:10]:
        mr = MatchResult(
            employee_id=employee_id,
            job_id=item["job_id"],
            vector_score=None,
            llm_score=item.get("score"),
            reasoning=item.get("reasoning"),
            matched_skills=item.get("matched_skills", []),
            missing_skills=item.get("missing_skills", []),
            next_steps=item.get("next_steps", []),
        )
        db.add(mr)
        results.append(mr)

    await db.commit()
    return results


async def rerank_employees_for_job(
    job_id: int,
    job_description: str,
    top30_employees: list[dict],
    db: AsyncSession,
) -> list[MatchResult]:
    """
    Takes top-30 vector-filtered employees for a job, re-ranks with Claude to top 10.
    Persists results to match_results table (replaces prior results for this job).
    Returns list of MatchResult objects.
    """
    if not top30_employees or not job_description:
        return []

    employees_context = "\n\n".join(
        f"EMPLOYEE_ID={e['id']} | {e['name']} — {e['current_role']} ({e['department']})\n{e['resume_text'][:800]}"
        for e in top30_employees
        if e.get("resume_text")
    )

    prompt = f"""You are an expert talent matching advisor at the University of Chicago.

Given this job opening and a list of internal employee profiles, identify the TOP 10 best internal candidates.

Score each candidate 0-100 considering business impact alignment, problem-solving fit, domain expertise, career progression logic, and quantitative achievements.

JOB OPENING:
{job_description[:1500]}

INTERNAL CANDIDATES:
{employees_context}

Return ONLY a JSON array of top 10 ordered by score descending:
[
  {{
    "employee_id": <int>,
    "score": <int 0-100>,
    "reasoning": "<2-3 sentence explanation>",
    "matched_skills": ["skill1"],
    "missing_skills": ["skill1"],
    "next_steps": ["step1"]
  }},
  ...
]
Return ONLY the JSON array, no other text."""

    message = client.messages.create(
        model=settings.bedrock_model_id,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    try:
        ranked = json.loads(message.content[0].text)
    except json.JSONDecodeError:
        return []

    # Delete existing match results for this job before inserting fresh ones
    await db.execute(delete(MatchResult).where(MatchResult.job_id == job_id))

    results = []
    for item in ranked[:10]:
        mr = MatchResult(
            employee_id=item["employee_id"],
            job_id=job_id,
            vector_score=None,
            llm_score=item.get("score"),
            reasoning=item.get("reasoning"),
            matched_skills=item.get("matched_skills", []),
            missing_skills=item.get("missing_skills", []),
            next_steps=item.get("next_steps", []),
        )
        db.add(mr)
        results.append(mr)

    await db.commit()
    return results
