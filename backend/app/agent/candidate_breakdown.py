import json
import anthropic
from app.core.config import settings

client = anthropic.AnthropicBedrock(
    aws_access_key=settings.aws_access_key_id,
    aws_secret_key=settings.aws_secret_access_key,
    aws_region=settings.aws_region,
)

SYSTEM_PROMPT = """You are an expert recruiter and hiring manager at the University of Chicago.
Analyze a candidate's resume against a job description and return a structured JSON breakdown.

Return a JSON object with exactly these keys:

{
  "overall_score": <integer 0-100>,
  "summary": "<2-3 sentence overall assessment>",
  "breakdown": {
    "relevant_experience": {
      "score": <integer 0-100>,
      "reasoning": "<specific roles/responsibilities that match or are missing>"
    },
    "quantified_achievements": {
      "score": <integer 0-100>,
      "reasoning": "<specific numbers or impact statements found, or lack thereof>"
    },
    "skills_match": {
      "score": <integer 0-100>,
      "reasoning": "<technical and soft skills that align or are missing>"
    },
    "education": {
      "score": <integer 0-100>,
      "reasoning": "<degrees, certifications, relevant coursework>"
    },
    "formatting_clarity": {
      "score": <integer 0-100>,
      "reasoning": "<layout, consistency, length, typos>"
    },
    "tech_specifics": {
      "score": <integer 0-100>,
      "reasoning": "<specific technologies, GitHub/portfolio, projects, open source, ATS keywords>"
    }
  },
  "skill_gaps": ["<gap 1>", "<gap 2>", ...],
  "strengths": ["<strength 1>", "<strength 2>", ...]
}
"""


async def analyze_candidate_breakdown(resume_text: str, job_description: str) -> dict:
    message = client.messages.create(
        model=settings.bedrock_model_id,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Job Description:\n{job_description}\n\nCandidate Resume:\n{resume_text}",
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
