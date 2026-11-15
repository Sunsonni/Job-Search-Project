import json
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, File, Header, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from jobspy import scrape_jobs
from pydantic import BaseModel, Field

from app.db import get_conn, init_db
from app.matching import extract_keywords, score_job
from app.resume import ResumeParseError, parse_pdf

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

FRONTEND_ORIGIN = "http://localhost:5174"
MAX_RESUME_BYTES = 10 * 1024 * 1024  # 10 MB

# How many of the user's keywords go into the job board search text. Job boards
# do poorly with long queries, so the rest of the keywords are used only for scoring.
SEARCH_TERM_KEYWORDS = 3

# A repeated search within this many hours is answered from the database instead of
# scraping the job boards again.
SEARCH_CACHE_HOURS = 24

DEFAULT_DISTANCE_MILES = 50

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


class SearchRequest(BaseModel):
    """What the user confirmed on the review step."""

    keywords: list[str] = Field(min_length=1)
    location: str | None = None
    is_remote: bool = False
    job_type: Literal["fulltime", "parttime", "contract", "internship"] | None = None
    distance: int | None = Field(default=None, ge=5, le=200)  # miles from the location
    site_name: list[str] = ["indeed"]
    results_wanted: int = Field(default=20, ge=1, le=100)
    hours_old: int | None = None  # only jobs posted within this many hours
    refresh: bool = False  # True skips the saved results and scrapes again


class FavoriteRequest(BaseModel):
    job_url: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def get_client_id(x_client_id: str = Header(min_length=8, max_length=64)) -> str:
    """The anonymous id the browser generates and sends with every favorites request."""
    return x_client_id



def dataframe_to_jobs(df) -> list[dict]:
    """Turn a scraped jobs DataFrame into one dict per job, keyed by JOB_COLUMNS.

    Missing columns and NaN values become None so SQLite stores them as NULL,
    and the posting date is converted to a string.
    """
    for column in JOB_COLUMNS:
        if column not in df.columns:
            df[column] = None

    table = df[JOB_COLUMNS].astype(object)
    table = table.where(table.notna(), None)

    jobs = []
    for values in table.itertuples(index=False, name=None):
        job = dict(zip(JOB_COLUMNS, values))
        if job["date_posted"] is not None:
            job["date_posted"] = str(job["date_posted"])
        jobs.append(job)
    return jobs


def jobs_to_rows(jobs: list[dict]) -> list[tuple]:
    """Order each job's values like JOB_COLUMNS, ready for a database insert."""
    return [tuple(job[column] for column in JOB_COLUMNS) for job in jobs]


def build_search_term(keywords: list[str]) -> str:
    """Use the first few keywords as the job board search text."""
    return " ".join(keywords[:SEARCH_TERM_KEYWORDS])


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


def search_location(req: "SearchRequest") -> str | None:
    """The location to search in. Remote jobs have no city, and combining "remote only"
    with a city returns nothing, so the location is ignored when remote is on."""
    if req.is_remote:
        return None
    return (req.location or "").strip() or None


def build_search_key(req: "SearchRequest", search_term: str) -> str:
    """A string that is the same for searches that would return the same jobs."""
    return json.dumps(
        {
            "term": search_term.lower(),
            "location": (search_location(req) or "").lower(),
            "remote": req.is_remote,
            "job_type": req.job_type,
            "distance": req.distance,
            "sites": sorted(req.site_name),
            "results_wanted": req.results_wanted,
            "hours_old": req.hours_old,
        },
        sort_keys=True,
    )


def load_cached_search(search_key: str) -> tuple[str, list[dict]] | None:
    """Return (when it was searched, jobs) for a recent identical search, or None."""
    with get_conn() as conn:
        search = conn.execute(
            "SELECT id, searched_at FROM searches "
            "WHERE search_key = ? AND searched_at > datetime('now', ?)",
            (search_key, f"-{SEARCH_CACHE_HOURS} hours"),
        ).fetchone()
        if search is None:
            return None

        rows = conn.execute(
            "SELECT jobs.* FROM search_jobs "
            "JOIN jobs ON jobs.job_url = search_jobs.job_url "
            "WHERE search_jobs.search_id = ?",
            (search["id"],),
        ).fetchall()
    return search["searched_at"], [dict(row) for row in rows]


def record_search(search_key: str, search_term: str, jobs: list[dict]) -> str:
    """Remember which jobs a search found. Returns when it was recorded.

    The jobs must already be saved in the jobs table.
    """
    with get_conn() as conn:
        conn.execute("DELETE FROM searches WHERE search_key = ?", (search_key,))
        cursor = conn.execute(
            "INSERT INTO searches (search_key, search_term) VALUES (?, ?)",
            (search_key, search_term),
        )
        search_id = cursor.lastrowid
        conn.executemany(
            "INSERT OR IGNORE INTO search_jobs (search_id, job_url) VALUES (?, ?)",
            [(search_id, job["job_url"]) for job in jobs],
        )
        row = conn.execute("SELECT searched_at FROM searches WHERE id = ?", (search_id,)).fetchone()
    return row["searched_at"]


def scrape_new_jobs(req: "SearchRequest", search_term: str) -> list[dict]:
    """Scrape the job boards and save what they return."""
    try:
        df = scrape_jobs(
            site_name=req.site_name,
            search_term=search_term,
            location=search_location(req),
            is_remote=req.is_remote,
            job_type=req.job_type,
            distance=req.distance or DEFAULT_DISTANCE_MILES,
            results_wanted=req.results_wanted,
            hours_old=req.hours_old,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Scrape failed: {e}")

    jobs = dataframe_to_jobs(df) if not df.empty else []
    jobs = [job for job in jobs if job["job_url"]]
    save_jobs(jobs_to_rows(jobs))
    return jobs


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

    keywords = extract_keywords(result["text"])
    return {"filename": file.filename, **result, "keywords": keywords}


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

    jobs = dataframe_to_jobs(df)
    saved = save_jobs(jobs_to_rows(jobs))
    return {"scraped": len(jobs), "saved": saved}


@app.post("/api/jobs/search")
def search_jobs(req: SearchRequest):
    """Find jobs for the user's keywords, best match first.

    Repeated searches are answered from the database for SEARCH_CACHE_HOURS,
    unless `refresh` is set.
    """
    search_term = build_search_term(req.keywords)
    search_key = build_search_key(req, search_term)

    cached = None if req.refresh else load_cached_search(search_key)
    if cached:
        searched_at, jobs = cached
    else:
        jobs = scrape_new_jobs(req, search_term)
        # Don't remember empty searches, so trying again will scrape again.
        searched_at = record_search(search_key, search_term, jobs) if jobs else None

    results = []
    for job in jobs:
        job_text = f"{job['title'] or ''} {job['description'] or ''}"
        match = score_job(req.keywords, job_text)

        listing = {column: job[column] for column in JOB_COLUMNS if column != "description"}
        results.append({**listing, **match})

    results.sort(key=lambda result: result["score"], reverse=True)
    return {
        "search_term": search_term,
        "count": len(results),
        "cached": bool(cached),
        "searched_at": searched_at,
        "jobs": results,
    }


# ---------------------------------------------------------------------------
# Routes: favorites
# ---------------------------------------------------------------------------


@app.get("/api/favorites")
def list_favorites(client_id: str = Depends(get_client_id)):
    """The jobs this browser has favorited, most recently favorited first."""
    columns = ", ".join(f"jobs.{column}" for column in JOB_COLUMNS if column != "description")

    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT {columns} FROM favorites "
            "JOIN jobs ON jobs.job_url = favorites.job_url "
            "WHERE favorites.client_id = ? "
            "ORDER BY favorites.saved_at DESC, favorites.id DESC",
            (client_id,),
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/favorites", status_code=201)
def add_favorite(req: FavoriteRequest, client_id: str = Depends(get_client_id)):
    """Favorite a job that was saved by an earlier search. Doing it twice is harmless."""
    with get_conn() as conn:
        job = conn.execute("SELECT 1 FROM jobs WHERE job_url = ?", (req.job_url,)).fetchone()
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")

        conn.execute(
            "INSERT OR IGNORE INTO favorites (client_id, job_url) VALUES (?, ?)",
            (client_id, req.job_url),
        )
    return {"favorited": True}


@app.delete("/api/favorites", status_code=204)
def remove_favorite(job_url: str, client_id: str = Depends(get_client_id)):
    """Un-favorite a job. Removing one that isn't favorited is harmless."""
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM favorites WHERE client_id = ? AND job_url = ?",
            (client_id, job_url),
        )
    return Response(status_code=204)


@app.get("/api/jobs")
def list_jobs(limit: int = 50, offset: int = 0):
    """List saved jobs, newest first."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY saved_at DESC, id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/jobs/preview")
def preview_job(job_url: str):
    """The saved posting for a job, including its full description.

    Declared before /api/jobs/{job_id} so "preview" isn't read as a job id.
    """
    with get_conn() as conn:
        row = conn.execute(
            f"SELECT {', '.join(JOB_COLUMNS)} FROM jobs WHERE job_url = ?", (job_url,)
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return dict(row)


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
