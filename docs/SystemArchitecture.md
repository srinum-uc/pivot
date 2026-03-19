# System Architecture Diagram
## Pivot — Internal Career Mobility Platform

> Render with any Mermaid-compatible viewer (VS Code Mermaid extension, GitHub, mermaid.live)

---

## Full System Architecture

```mermaid
flowchart TB
    subgraph FRONTEND["🖥️ Frontend — React + Vite + TypeScript + Tailwind"]
        EmpPortal["Employee Portal
        ─────────────────
        • Resume Upload
        • Job Matches (fit score + type)
        • Skill Gap Modal
        • Career Path (vertical/lateral/stretch)
        • Express Interest"]

        HRPortal["HR Portal
        ─────────────────
        • Jobs Dashboard (interest counts)
        • AI-Ranked Candidates
        • Interested Employees
        • Send Outreach"]
    end

    subgraph API["⚡ API Layer — Python FastAPI (async)"]
        R1["/api/employees
        POST / — create profile
        POST /{id}/resume — upload + embed
        POST /{id}/certifications"]

        R2["/api/jobs
        GET / — list open jobs
        (POST — internal, agent only)"]

        R3["/api/matching
        GET /{id}/jobs — ranked matches
        GET /{id}/gap/{job_id} — skill gap
        GET /{id}/career-path — paths
        POST /{id}/interest/{job_id}"]

        R4["/api/hr
        GET /jobs — all jobs + stats
        GET /jobs/{id}/candidates — ranked
        GET /jobs/{id}/interested"]
    end

    subgraph AGENT["🤖 Agent Layer — Event-Triggered Background Process"]
        TR1["Trigger 1: New resume uploaded\nRuns matching vs all open jobs"]
        TR2["Trigger 2: New job ingested from Box\nRuns matching vs all employee resumes"]

        subgraph STEP1["Step 1 · Fast Pre-filter (~50-100ms)"]
            EMB["Embedding Model
            sentence-transformers
            all-MiniLM-L6-v2
            → 384-dim vectors"]
            VS["pgvector Cosine Search
            resume_embedding <=> job_embedding
            threshold: 0.65+
            → Top 30 candidates"]
        end

        subgraph STEP2["Step 2 · LLM Deep Analysis (~1-3s)"]
            RERANK["Claude Sonnet 4.6
            via AWS Bedrock
            ─────────────────
            Evaluates:
            • Business impact alignment
            • Problem-solving fit
            • Domain expertise
            • Career progression logic
            • Quantitative achievements
            ─────────────────
            → Top 10 re-ranked
            → Score (0-100)
            → Reasoning
            → Skill match/gap
            → Learning path"]
        end

        NOTIFY["Notification Dispatcher
        → Employee: new match alert
        → HR: internal candidate alert"]
    end

    subgraph STORAGE["💾 Storage Layer"]
        PG[("PostgreSQL 16 + pgvector
        ─────────────────
        employees
          id, name, email, department
          current_role, resume_text
          resume_embedding vector(384)
          box_file_id
        ─────────────────
        jobs
          id, title, department
          description, status
          description_embedding vector(384)
          workday_id
        ─────────────────
        interests
          employee_id, job_id
        ─────────────────
        certifications
          employee_id, name, issuer")]

        BOX[("Box (Cloud Storage)
        ─────────────────
        /resumes/
          employee_{id}_{filename}.pdf
        /jobs/
          workday_export_*.pdf
        ─────────────────
        Auth: Client Credentials
        Grant (CCG)
        Service Account")]
    end

    subgraph EXTERNAL["☁️ External Services"]
        WORKDAY["Workday
        Job Descriptions
        (PDF export to Box)"]

        BEDROCK["AWS Bedrock
        us.anthropic.claude-sonnet-4-6
        ─────────────
        • Skill gap analysis
        • Career path suggestions
        • Match re-ranking"]
    end

    %% Frontend ↔ API
    EmpPortal <-->|HTTP/JSON via Vite proxy| R1
    EmpPortal <-->|HTTP/JSON| R3
    HRPortal <-->|HTTP/JSON| R4

    %% API ↔ Storage
    R1 <-->|SQLAlchemy async| PG
    R2 <-->|SQLAlchemy async| PG
    R3 <-->|SQLAlchemy async| PG
    R4 <-->|SQLAlchemy async| PG
    R1 <-->|boxsdk CCGAuth| BOX

    %% API ↔ Agent (on-demand)
    R3 -->|resume_text + job_desc| RERANK
    RERANK -->|gap/path result| R3

    %% Agent triggers
    PG -->|resume uploaded event| TR1
    BOX -->|new job PDF detected| TR2
    TR1 --> EMB
    TR2 --> EMB

    %% Agent internal flow
    EMB --> VS
    VS --> RERANK
    RERANK --> NOTIFY

    %% Agent ↔ Storage
    PG -->|resume + job vectors| VS
    RERANK -->|persist top matches| PG
    BOX -->|poll new job PDFs| TR2

    %% External connections
    WORKDAY -->|PDF export| BOX
    RERANK <-->|inference| BEDROCK

    %% Styling
    style FRONTEND fill:#fff8f0,stroke:#800000,stroke-width:2px
    style API fill:#f0f4ff,stroke:#1a3a8f,stroke-width:2px
    style AGENT fill:#f0fff4,stroke:#276749,stroke-width:2px
    style STORAGE fill:#fdf6e3,stroke:#b7860b,stroke-width:2px
    style EXTERNAL fill:#fafafa,stroke:#666,stroke-width:1px,stroke-dasharray: 5 5
    style STEP1 fill:#e8f5e9,stroke:#388e3c,stroke-width:1px
    style STEP2 fill:#e3f2fd,stroke:#1976d2,stroke-width:1px
```

---

## Deployment Architecture

```mermaid
flowchart LR
    subgraph DEV["Local / Docker Compose"]
        FE["Frontend
        Vite Dev Server
        :5173"]
        BE["Backend
        FastAPI + Uvicorn
        :8000"]
        DB2["PostgreSQL 16
        + pgvector
        :5432"]
    end

    subgraph CLOUD["Cloud Services"]
        B2["Box
        (UChicago tenant)"]
        AWS["AWS Bedrock
        us-east-1"]
    end

    FE -->|proxy /api → :8000| BE
    BE --> DB2
    BE --> B2
    BE --> AWS
```

---

## Technology Stack Summary

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18 + Vite + TypeScript | Employee & HR portals |
| Styling | Tailwind CSS | UChicago maroon theme |
| Routing | React Router v6 | SPA navigation |
| HTTP Client | Axios | API calls |
| Backend | Python 3.11 + FastAPI | Async REST API |
| ORM | SQLAlchemy 2.0 (async) | DB access |
| Validation | Pydantic v2 | Request/response schemas |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) | 384-dim semantic vectors |
| Vector Search | pgvector (PostgreSQL extension) | Cosine similarity matching |
| LLM | Claude Sonnet 4.6 via AWS Bedrock | Re-ranking, gap analysis, career paths |
| File Storage | Box (CCG service account) | Resume PDFs + job description PDFs |
| Database | PostgreSQL 16 | Structured data + vector storage |
| Containerization | Docker + Docker Compose | Local development |
