from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from jobspy import scrape_jobs
from pydantic import BaseModel, Field

from app.db import get_conn, init_db
from app.resume import ResumeParseError, parse_pdf


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Job Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOB_COLUMNS = [
    "job_url", "site", "title", "company", "location",
    "date_posted", "min_amount", "max_amount", "description",
]


class ScrapeRequest(BaseModel):
    search_term: str
    location: str | None = None
    site_name: list[str] = ["indeed"]
    results_wanted: int = Field(default=20, ge=1, le=100)
    hours_old: int | None = None


@app.get("/api/health")
def health():
    return {"status": "ok"}


MAX_RESUME_BYTES = 10 * 1024 * 1024


@app.post("/api/resume/parse")
async def parse_resume(file: UploadFile = File(...)):
    data = await file.read(MAX_RESUME_BYTES + 1)
    if len(data) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB limit.")
    try:
        result = parse_pdf(data)
    except ResumeParseError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"filename": file.filename, **result}


@app.post("/api/jobs/scrape")
def scrape_and_save(req: ScrapeRequest):
    try:
        df = scrape_jobs(
            site_name=req.site_name,
            search_term=req.search_term,
            location=req.location,
            results_wanted=req.results_wanted,
            hours_old=req.hours_old,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Scrape failed: {e}")

    if df.empty:
        return {"scraped": 0, "saved": 0}

    for col in JOB_COLUMNS:
        if col not in df.columns:
            df[col] = None
    rows = df[JOB_COLUMNS].astype(object).where(df[JOB_COLUMNS].notna(), None)
    rows = [
        tuple(str(v) if c == "date_posted" and v is not None else v for c, v in zip(JOB_COLUMNS, r))
        for r in rows.itertuples(index=False, name=None)
    ]

    with get_conn() as conn:
        before = conn.total_changes
        conn.executemany(
            f"INSERT OR IGNORE INTO jobs ({', '.join(JOB_COLUMNS)}) "
            f"VALUES ({', '.join('?' * len(JOB_COLUMNS))})",
            rows,
        )
        saved = conn.total_changes - before
    return {"scraped": len(rows), "saved": saved}


@app.get("/api/jobs")
def list_jobs(limit: int = 50, offset: int = 0):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY saved_at DESC, id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(r) for r in rows]


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return dict(row)


@app.delete("/api/jobs/{job_id}", status_code=204)
def delete_job(job_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Job not found")
