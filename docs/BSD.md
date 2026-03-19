# Business System Diagram (BSD)
## Pivot — Internal Career Mobility Platform

> Render with any Mermaid-compatible viewer (VS Code Mermaid extension, GitHub, mermaid.live)

---

## Swimlane Diagram — End-to-End Business Flow

```mermaid
flowchart TD
    subgraph EMP["👤 EMPLOYEE"]
        E1([Register Profile])
        E2([Upload Resume PDF])
        E5([View Job Matches])
        E6([Click Job → View Skill Gap])
        E7([Express Interest in Role])
        E8([View Career Path Suggestions])
        E9([Receive Match Notification])
    end

    subgraph HR["🏢 HR / TALENT ACQUISITION"]
        H2([View Jobs + Interest Counts])
        H3([View AI-Ranked Candidates])
        H4([View Interested Employees])
        H5([Send Outreach to Candidate])
        H6([Receive Internal Candidate Alert])
    end

    subgraph AGENT["⚙️ BACKGROUND AGENT"]
        A1[Ingest Job PDFs from Box]
        A2[Parse + Embed Job Descriptions]
        A3[Embed Employee Resumes]
        T1{Trigger:\nNew resume uploaded}
        T2{Trigger:\nNew job ingested from Box}
        A5[Step 1: Vector Pre-filter\npgvector cosine search\nTop 30 candidates ≥ 0.65 score\n~50-100ms]
        A6[Step 2: LLM Re-ranking\nClaude via AWS Bedrock\nBusiness impact · Domain fit\nCareer logic · Achievements\nTop 10 with score + reasoning\n~1-3 seconds]
        A7[Persist Match Results\nScore · Reasoning · Gaps]
        A8[Trigger Notifications\nEmployee + HR]
    end

    subgraph EXT["🌐 EXTERNAL SYSTEMS"]
        W1[(Workday\nJob Source)]
        B1[(Box\nFile Storage)]
        LLM[(AWS Bedrock\nClaude Sonnet 4.6)]
        DB[(PostgreSQL\n+ pgvector)]
    end

    %% Employee flows
    E1 --> E2
    E2 -->|PDF uploaded| B1
    B1 -->|File stored, ID returned| A3
    A3 --> DB
    E5 -->|Reads match results| DB
    E6 -->|On-demand gap analysis| LLM
    E7 --> DB
    E8 -->|On-demand career path| LLM
    E9 -.->|Notification from agent| A8

    %% HR flows
    H2 -->|Reads from| DB
    H3 -->|Reads ranked candidates| DB
    H4 -->|Reads interest flags| DB
    H5 -.->|Sends notification| E9
    H6 -.->|Notification from agent| A8

    %% Agent flows
    W1 -->|PDF exports in Box folder| B1
    B1 -->|Polls for new PDFs| A1
    A1 --> A2
    A2 --> DB
    A3 --> DB
    T1 -->|Match against all open jobs| A5
    T2 -->|Match against all existing resumes| A5
    DB -->|Resume uploaded event| T1
    DB -->|Job ingested event| T2
    A5 --> A6
    A6 --> A7
    A7 --> DB
    A7 --> A8
    A8 -.->|Notify| E9
    A8 -.->|Notify| H6

    %% Claude connections
    A6 -->|Re-rank prompt| LLM
    LLM -->|Scores + reasoning| A6

    style EMP fill:#fff8f0,stroke:#800000,stroke-width:2px
    style HR fill:#f0f4ff,stroke:#1a3a8f,stroke-width:2px
    style AGENT fill:#f0fff4,stroke:#276749,stroke-width:2px
    style EXT fill:#fafafa,stroke:#666,stroke-width:1px,stroke-dasharray: 5 5
```

---

## Key Business Interactions Summary

```mermaid
sequenceDiagram
    participant Emp as Employee
    participant HRUser as HR
    participant App as Pivot App
    participant Agent as Background Agent
    participant Claude as Claude (Bedrock)
    participant BoxSvc as Box Storage
    participant DB as PostgreSQL + pgvector

    Note over Emp,DB: Resume Upload Flow
    Emp->>App: Upload resume PDF
    App->>BoxSvc: Store PDF, get file_id
    App->>App: Parse text (PyMuPDF)
    App->>App: Generate embedding (384-dim)
    App->>DB: Save resume_text + embedding + box_file_id

    Note over Agent,DB: Continuous Matching Loop
    Agent->>DB: Poll for unmatched resume/job pairs
    Agent->>DB: Cosine search, Top 30 candidates
    Agent->>Claude: Re-rank prompt with Top 30 context
    Claude-->>Agent: Top 10 with scores + reasoning
    Agent->>DB: Persist match results
    Agent->>Emp: Notify about new matches
    Agent->>HRUser: Notify about internal candidates

    Note over Emp,Claude: On-Demand Skill Gap
    Emp->>App: Click job, request gap analysis
    App->>Claude: Resume text + Job description
    Claude-->>App: matched_skills, missing_skills, learning_path, readiness_score
    App->>Emp: Display gap analysis

    Note over Agent,DB: Trigger 2 — New Job Ingested from Box
    Agent->>BoxSvc: Poll /jobs folder for new PDFs
    BoxSvc-->>Agent: New job PDF found
    Agent->>Agent: Parse + embed job description
    Agent->>DB: Store job + embedding
    Agent->>DB: Cosine search all employee resumes vs new job
    Agent->>Claude: Re-rank top 30 to top 10
    Claude-->>Agent: Scores + reasoning
    Agent->>DB: Persist match results
    Agent->>HRUser: Notify — internal candidates available

    Note over HRUser,DB: HR Candidate View
    HRUser->>App: View candidates for a job
    App->>DB: Rank employees by vector similarity
    App->>HRUser: Top 10 candidates with fit scores
```
