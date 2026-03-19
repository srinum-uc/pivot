# Business Requirements Document (BRD)
## Pivot — Internal Career Mobility Platform
**University of Chicago | IT Hackathon IP-10**
**Version:** 1.0 | **Date:** March 2026

---

## 1. Executive Summary

University of Chicago employees currently rely on Workday to discover internal job openings — a process that requires manually reading through hundreds of postings with no intelligent filtering, no career guidance, and no visibility into whether they are qualified. HR faces the mirror problem: no proactive way to identify internal candidates when a new role opens.

**Pivot** is an AI-powered internal talent mobility platform that continuously matches employee profiles to open roles, surfaces career paths, identifies skill gaps, and connects HR directly with the best internal candidates — before looking externally.

---

## 2. Business Problem

| Problem | Impact |
|---|---|
| Employees can't efficiently discover relevant openings in Workday | Missed internal opportunities; employees leave for external roles |
| Similar roles across departments are hard to compare | Employees don't know about lateral moves that fit their skills |
| HR has no way to proactively identify internal candidates | Roles filled externally at higher cost and longer timelines |
| No skill-gap or career path visibility for employees | Employees can't plan development toward a target role |
| No capture of employee interest signals | HR is blind to who is passively interested in moving |

---

## 3. Business Objectives

1. Increase internal hire rate by surfacing qualified internal candidates to HR before external posting
2. Reduce time-to-fill for open roles by pre-computing internal candidate rankings
3. Improve employee retention by making career growth paths visible and actionable
4. Capture employee interest signals to enable proactive HR outreach
5. Give employees a personalized view of their career options (vertical, lateral, stretch)

---

## 4. Stakeholders

| Stakeholder | Role | Needs |
|---|---|---|
| **Employee** | Primary user | See matching jobs, understand gaps, plan career moves |
| **HR / Talent Acquisition** | Primary user | Find internal candidates, send outreach, reduce external hiring |
| **Department Manager** | Secondary | Aware of internal interest in their posted roles |
| **IT / Platform Team** | Owner | Maintain integrations (Box, Workday, AWS Bedrock) |

---

## 5. Functional Requirements

### Employee Portal

| ID | Requirement |
|---|---|
| FR1 | Employee can register a profile (name, email, department, current role) |
| FR2 | Employee can upload a resume (PDF); system parses, embeds, and stores it |
| FR3 | Employee can view AI-matched job openings ranked by fit score with match type (Direct / Lateral / Vertical) |
| FR4 | Employee can click a job to view: matched skills, skill gaps, learning path, and readiness score (0–100) |
| FR5 | Employee can express interest in a role; this is recorded and surfaced to HR |
| FR6 | Employee can view 3 AI-generated career path suggestions: Vertical Promotion, Lateral Move, Stretch Goal |
| FR7 | Each career path shows: target title, department, skills to develop, estimated timeline, and rationale |

### HR Portal

| ID | Requirement |
|---|---|
| FR8 | HR can view all open roles with interest counts per role |
| FR9 | HR can click a role to see top 10 AI-ranked internal candidates with fit scores |
| FR10 | HR can see which employees explicitly expressed interest in a role |
| FR11 | HR can send an outreach notification to a candidate about an opportunity |

### Background Agent

| ID | Requirement |
|---|---|
| FR13 | Agent is triggered on two events: (1) a new resume is uploaded — agent runs matching against all existing open jobs; (2) a new job is ingested from Box — agent runs matching against all existing employee resumes. Both triggers ensure no match is ever missed regardless of which side arrives first. |
| FR14 | Agent runs hybrid matching: vector pre-filter (top 30) → LLM re-rank (top 10) |
| FR15 | LLM re-ranking evaluates: business impact alignment, problem-solving fit, domain expertise, career progression logic, quantitative achievements |
| FR16 | Agent persists top match results with scores and reasoning in the database |
| FR17 | Agent sends notifications to matched employees and HR when new top matches are identified |
| FR18 | Job descriptions are ingested from a Box folder (PDF exports from Workday) |

---

## 6. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR1 | Vector pre-filter (top 30) must complete in < 100ms |
| NFR2 | LLM re-ranking (top 10 with reasoning) must complete in < 3 seconds |
| NFR3 | Resume files are stored in Box; only Box file IDs are stored in the database |
| NFR4 | The system shall not store AWS credentials or Box secrets in version control |
| NFR5 | Architecture must support future Workday REST API integration without structural changes |
| NFR6 | The UI must be responsive and work in modern browsers |

---

## 7. Hybrid Matching Pipeline

The core matching engine uses a two-step approach to balance speed with intelligence:

```
Step 1 — Vector Pre-filter (fast, ~50-100ms)
  Resume Embedding → pgvector cosine search → Top 30 candidates (score ≥ 0.65)

Step 2 — LLM Re-ranking (intelligent, ~1-3 seconds)
  Top 30 → Claude (Bedrock) evaluates:
    • Business impact alignment (projects, cost savings, efficiency gains)
    • Problem-solving fit (types of problems solved vs. role needs)
    • Domain expertise (supply chain, finance, research, etc.)
    • Career progression logic (does this make sense as a next step?)
    • Quantitative achievements (numbers that signal impact level)
  → Top 10 re-ranked with: score (0-100), reasoning, matched skills, gaps, next steps

Step 3 — Results Display
  Employee sees: match %, why you match, what you're missing, training plan
  HR sees: ranked candidates with fit scores, can drill in per candidate
```

---

## 8. Out of Scope (Hackathon Phase)

- SSO / UChicago Shibboleth authentication
- LinkedIn, GitHub, or other profile integrations
- Manager approval workflows for internal transfers
- Real-time Workday API sync (Box PDF folder used instead)
- Mobile app
- Email/SMS notification delivery (in-app only for now)

---

## 9. Assumptions

- Job descriptions are exported from Workday as PDFs and placed in the project Box folder
- Employees self-register and upload their own resumes for the hackathon
- AWS Bedrock with Claude Sonnet 4.6 (`us.anthropic.claude-sonnet-4-6`) is accessible
- Box service account credentials (Client Credentials Grant) are available
- A single hardcoded `EMPLOYEE_ID = 1` is used for the hackathon demo (no auth)

---

## 10. Success Criteria

| Metric | Target |
|---|---|
| Employee gets relevant job matches after resume upload | Match results available within 60 seconds (agent runs async after upload) |
| Employee receives in-app notification when a new job is posted and matches their profile | Within 60 seconds of job being ingested by the agent |
| Skill gap analysis returned for a job | Within 3 seconds |
| HR sees ranked internal candidates for a new posting | Within 60 seconds of job ingestion (agent runs async) |
| Match reasoning is explainable and accurate | Validated by HR in demo |
