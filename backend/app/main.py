from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import employees, jobs, matching, hr
from app.core.database import engine, Base

app = FastAPI(title="UChicago Career Match")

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


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    return {"status": "ok"}
