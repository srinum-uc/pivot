# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

**UChicago Career Match** — an internal career mobility platform for University of Chicago employees.
Employees upload resumes to get AI-matched job recommendations and career path suggestions. HR sees
ranked internal candidates when posting new roles.

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite + TypeScript + Tailwind CSS |
| Backend | Python 3.11 + FastAPI (async) |
| AI Agent | Anthropic Claude API (`claude-sonnet-4-6`) |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`, 384 dims) |
| Database | PostgreSQL 16 + pgvector extension |
| File Storage | Box API (resumes stored in Box, `box_file_id` saved in DB) |
| Auth | None (hardcoded `EMPLOYEE_ID = 1` for hackathon) |

## Running the project

### Backend + DB (Docker)
```bash
cp .env.example .env   # fill in BOX_ACCESS_TOKEN, BOX_FOLDER_ID, ANTHROPIC_API_KEY
docker compose up
```
API available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
App available at `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`.

### Frontend build
```bash
cd frontend && npm run build
```

## Architecture

### Data flow
1. Employee uploads PDF resume → backend parses text (PyMuPDF) → uploads file to Box → generates
   384-dim embedding (sentence-transformers) → stores text + embedding in `employees` table
2. HR posts a job → description embedded and stored in `jobs` table
3. Matching uses pgvector cosine similarity (`<=>`) to rank jobs by semantic closeness to resume
4. Skill gap and career path are generated on-demand by calling the Claude API with the resume
   text and job description as context

### Key backend files
- `backend/app/agent/matcher.py` — embedding model (lazy-loaded singleton)
- `backend/app/agent/gap_analyzer.py` — Claude API: skill gap analysis, returns JSON
- `backend/app/agent/career_path.py` — Claude API: vertical/lateral/stretch path suggestions
- `backend/app/api/routes/matching.py` — pgvector similarity query + interest recording
- `backend/app/api/routes/hr.py` — candidate surfacing for HR, interest lists
- `backend/app/services/box_service.py` — Box SDK upload helper

### Database schema (auto-created on startup)
- `employees` — profile + `resume_text` + `resume_embedding vector(384)` + `box_file_id`
- `jobs` — title/dept/description + `description_embedding vector(384)` + `workday_id`
- `interests` — employee_id + job_id (junction table for expressed interest)
- `certifications` — employee_id + name/issuer/obtained_at

### Match types
Similarity score thresholds used in `matching.py`:
- `> 0.85` → `direct` (strong overlap)
- `> 0.70` → `lateral` (adjacent skills)
- `<= 0.70` → `vertical` (stretch/growth opportunity)

### Frontend routing
```
/           Employee job matches + skill gap modal
/resume     Resume upload
/career-path  AI-generated vertical/lateral/stretch paths
/hr         HR dashboard — all jobs with interest counts
/hr/jobs/new  Post a new job (auto-indexes for matching)
```

## Environment variables
See `.env.example`. Required at runtime:
- `DATABASE_URL` — asyncpg connection string
- `BOX_ACCESS_TOKEN` — Box developer token
- `BOX_FOLDER_ID` — Box folder ID where resumes are stored
- `ANTHROPIC_API_KEY` — for gap analysis and career path generation
