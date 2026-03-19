import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import employees, jobs, matching, hr, notifications
from sqlalchemy import text
from app.core.database import engine, Base

logging.basicConfig(level=logging.INFO)
logging.getLogger("boxsdk").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)

    # Seed sample employees
    from sqlalchemy import select
    from app.models.employee import Employee
    from app.core.database import AsyncSessionLocal
    SAMPLE_EMPLOYEES = [
        Employee(id=1, name="Alex Johnson",     email="ajohnson@uchicago.edu",  department="IT",        current_role="Software Engineer"),
        Employee(id=2, name="Maria Garcia",     email="mgarcia@uchicago.edu",   department="Finance",   current_role="Financial Analyst"),
        Employee(id=3, name="David Chen",       email="dchen@uchicago.edu",     department="Research",  current_role="Research Scientist"),
        Employee(id=4, name="Sarah Williams",   email="swilliams@uchicago.edu", department="HR",        current_role="HR Specialist"),
        Employee(id=5, name="James Okafor",     email="jokafor@uchicago.edu",   department="IT",        current_role="Data Analyst"),
        Employee(id=6, name="Jordan Lee",       email="jlee@uchicago.edu",      department="IT",        current_role="Senior Data Engineer"),
    ]
    async with AsyncSessionLocal() as session:
        for emp in SAMPLE_EMPLOYEES:
            result = await session.execute(select(Employee).where(Employee.id == emp.id))
            if not result.scalar_one_or_none():
                session.add(emp)
        await session.commit()
        # Advance sequence past any hardcoded IDs to prevent conflicts on new inserts
        await session.execute(text("SELECT setval('employees_id_seq', (SELECT MAX(id) FROM employees))"))

    from app.agent.background_agent import start_background_agent
    start_background_agent()
    yield
    # Shutdown
    from app.agent.background_agent import stop_background_agent
    stop_background_agent()


app = FastAPI(title="UChicago Career Match — Pivot", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employees.router, prefix="/api/employees", tags=["employees"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
app.include_router(matching.router, prefix="/api/matching", tags=["matching"])
app.include_router(hr.router, prefix="/api/hr", tags=["hr"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])


@app.get("/health")
async def health():
    return {"status": "ok"}
