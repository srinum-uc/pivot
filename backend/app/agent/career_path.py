import json
import anthropic
from app.core.config import settings

client = anthropic.AnthropicBedrock(
    aws_access_key=settings.aws_access_key_id,
    aws_secret_key=settings.aws_secret_access_key,
    aws_region=settings.aws_region,
)

SYSTEM_PROMPT = """You are a career advisor at the University of Chicago.
Given an employee's current role and resume, suggest three career paths.

Return a JSON object with these keys:
- vertical: promotion track (same domain, higher level)
- lateral: same level, different domain that fits their skills
- stretch: aspirational role in 3-5 years

Each path should have:
- title: suggested job title
- department: likely department at UChicago
- skills_needed: list of key skills to develop
- timeline: estimated time to be ready (e.g. "6-12 months")
- rationale: one sentence explaining why this fits them
"""


async def suggest_career_path(current_role: str, resume_text: str) -> dict:
    message = client.messages.create(
        model=settings.bedrock_model_id,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Current Role: {current_role}\n\nResume:\n{resume_text}",
            }
        ],
    )
    raw = message.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}
