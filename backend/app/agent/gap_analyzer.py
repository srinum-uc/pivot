import json
import anthropic
from app.core.config import settings

client = anthropic.AnthropicBedrock(
    aws_access_key=settings.aws_access_key_id,
    aws_secret_key=settings.aws_secret_access_key,
    aws_region=settings.aws_region,
)

SYSTEM_PROMPT = """You are a career advisor at the University of Chicago.
Given an employee's resume and a target job description, identify skill gaps and provide
actionable steps to close them.

Return a JSON object with these keys:
- matched_skills: list of skills the employee already has that match the role
- missing_skills: list of skills needed but not present
- learning_path: ordered list of steps to close the gaps (courses, certs, experience)
- readiness_score: integer 0-100 representing current fit
- summary: one sentence summary of the gap analysis
"""


async def analyze_gap(resume_text: str, job_description: str) -> dict:
    message = client.messages.create(
        model=settings.bedrock_model_id,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Resume:\n{resume_text}\n\nJob Description:\n{job_description}",
            }
        ],
    )
    raw = message.content[0].text.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}
