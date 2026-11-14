from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from jobspy import scrape_jobs
from pydantic import BaseModel, Field

from app.db import get_conn, init_db
from app.resume import ResumeParseError, parse_pdf

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

FRONTEND_ORIGIN = "http://localhost:5173"
MAX_RESUME_BYTES = 10 * 1024 * 1024  # 10 MB

# Columns of the `jobs` table that we fill from scraped results (see schema.sql).
JOB_COLUMNS = [
    "job_url",
    "site",
    "title",
    "company",
    "location",
    "date_posted",
    "min_amount",
    "max_amount",
    "description",
]


# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the database tables on startup."""
    init_db()
    yield


app = FastAPI(title="Job Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------


class ScrapeRequest(BaseModel):
    search_term: str
    location: str | None = None
    site_name: list[str] = ["indeed"]
    results_wanted: int = Field(default=20, ge=1, le=100)
    hours_old: int | None = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def dataframe_to_rows(df) -> list[tuple]:
    """Turn a scraped jobs DataFrame into tuples ordered like JOB_COLUMNS.

    Missing columns and NaN values become None so SQLite stores them as NULL,
    and the posting date is converted to a string.
    """
    for column in JOB_COLUMNS:
        if column not in df.columns:
            df[column] = None

    jobs = df[JOB_COLUMNS].astype(object)
    jobs = jobs.where(jobs.notna(), None)

    rows = []
    for values in jobs.itertuples(index=False, name=None):
        job = dict(zip(JOB_COLUMNS, values))
        if job["date_posted"] is not None:
            job["date_posted"] = str(job["date_posted"])
        rows.append(tuple(job.values()))
    return rows


def save_jobs(rows: list[tuple]) -> int:
    """Insert jobs, skipping ones already saved (same job_url). Returns how many were new."""
    columns = ", ".join(JOB_COLUMNS)
    placeholders = ", ".join("?" * len(JOB_COLUMNS))

    with get_conn() as conn:
        changes_before = conn.total_changes
        conn.executemany(
            f"INSERT OR IGNORE INTO jobs ({columns}) VALUES ({placeholders})",
            rows,
        )
        return conn.total_changes - changes_before


# ---------------------------------------------------------------------------
# Routes: health
# ---------------------------------------------------------------------------


@app.get("/api/health")
def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Routes: resume
# ---------------------------------------------------------------------------


@app.post("/api/resume/parse")
async def parse_resume(file: UploadFile = File(...)):
    """Extract the text from an uploaded PDF resume."""
    # Read one byte past the limit so we can tell "too big" from "exactly at the limit".
    data = await file.read(MAX_RESUME_BYTES + 1)
    if len(data) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB limit.")

    try:
        result = parse_pdf(data)
    except ResumeParseError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return {"filename": file.filename, **result}


# ---------------------------------------------------------------------------
# Routes: jobs
# ---------------------------------------------------------------------------


@app.post("/api/jobs/scrape")
def scrape_and_save(req: ScrapeRequest):
    """Scrape job boards and save any new postings to the database."""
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

    rows = dataframe_to_rows(df)
    saved = save_jobs(rows)
    return {"scraped": len(rows), "saved": saved}


@app.get("/api/jobs")
def list_jobs(limit: int = 50, offset: int = 0):
    """List saved jobs, newest first."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY saved_at DESC, id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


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
        cursor = conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Job not found")
