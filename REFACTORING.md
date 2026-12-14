# Refactoring Report

This project turns a working prototype into code that is easier to change and test.
It applies two SOLID principles:

- **S: Single Responsibility Principle**
- **D: Dependency Inversion Principle**

## 1. Starting point (the problem)

In Project 1 the entire backend lived in one 363-line file, `Job-Search-BE/app/main.py`
(see commit `6f0d1df^`). That one file:

- defined the HTTP routes,
- wrote raw SQL for jobs, favorites and the search cache,
- called the JobSpy scraper directly,
- built cache keys, cleaned DataFrames, and scored and ranked jobs.

Two things went wrong because of that:

- Changing one concern meant editing the same file as every other concern.
- Nothing could be tested alone. A test of the search logic needed a real database and
  would call the real job boards unless `scrape_jobs` was monkeypatched.

## 2. Principle S: Single Responsibility

**Why:** `main.py` had many reasons to change: the API shape, the database schema,
the scraper library, the ranking rules.

**What I did:** I split it so each module has one job.

| Layer | Folder | Its one job |
| --- | --- | --- |
| Controllers | `app/controllers/` | Translate HTTP to service calls and errors to status codes |
| Services | `app/services/` | Business rules (search, favorites, matching, resume parsing) |
| Repositories | `app/repositories/` | SQL for one table or feature each |
| Helpers | `app/helpers/` | Small pure functions (cache keys, DataFrame cleanup) |
| Models | `app/models/` | Request shapes and column definitions |
| `main.py` | `app/main.py` | Create the app, add CORS, register the routers (30 lines) |

**Before** (`main.py`, one route doing routing, SQL, scraping and ranking):

```python
@app.post("/api/jobs/search")
def search_jobs(req: SearchRequest):
    search_term = build_search_term(req.keywords)
    search_key = build_search_key(req, search_term)

    cached = None if req.refresh else load_cached_search(search_key)   # raw SQL
    if cached:
        searched_at, jobs = cached
    else:
        jobs = scrape_new_jobs(req, search_term)                       # calls JobSpy
        searched_at = record_search(search_key, search_term, jobs) if jobs else None

    results = []
    for job in jobs:
        ...score and build each result...
    results.sort(key=lambda result: result["score"], reverse=True)
    return {...}
```

**After** (`controllers/jobs.py`, the route only handles HTTP):

```python
@router.post("/api/jobs/search")
def search_jobs(req: SearchRequest, service: SearchService = Depends(get_search_service)):
    try:
        return service.search(req)
    except ScrapeError as e:
        raise HTTPException(status_code=502, detail=f"Scrape failed: {e}")
```

The search rules moved to `SearchService`, the SQL to `SearchCacheRepository` and
`JobRepository`, and the scraping to `JobSpyScraper`.

## 3. Principle D: Dependency Inversion

**Why:** Even after splitting the file, a service that imports a concrete repository
or scraper is still tied to it. You cannot test the service without a real database
or real job boards, and you cannot swap a storage or scraper without editing it.

**What I did:** Each service now depends on small `Protocol` interfaces that it
defines itself. The real classes satisfy them without inheriting from anything.
One function, `controllers/dependencies.py`, chooses the real classes.

| Service | Interfaces it depends on | Real class supplied |
| --- | --- | --- |
| `SearchService` | `JobScraper`, `JobStore`, `SearchCache` | `JobSpyScraper`, `JobRepository`, `SearchCacheRepository` |
| `FavoriteService` | `FavoriteStore`, `JobLookup` | `FavoriteRepository`, `JobRepository` |
| `JobService` | `JobLookup` | `JobRepository` |

**Before** (a service that names the concrete class):

```python
from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.job_repository import JobRepository


class FavoriteService:
    def __init__(self, favorites: FavoriteRepository, jobs: JobRepository):
        ...
```

**After** (a service that names only an abstraction it owns):

```python
class FavoriteStore(Protocol):
    def list(self, client_id: str) -> list[dict]: ...
    def add(self, client_id: str, job_url: str) -> None: ...
    def remove(self, client_id: str, job_url: str) -> None: ...


class FavoriteService:
    def __init__(self, favorites: FavoriteStore, jobs: JobLookup):
        ...
```

**Where the real classes are chosen** (`controllers/dependencies.py`, the only place):

```python
def get_search_service() -> SearchService:
    return SearchService(JobSpyScraper(), JobRepository(), SearchCacheRepository())
```

No file in `app/services/` imports anything from `app/repositories/` or `app/db/`.
The scraper is imported only by `dependencies.py`.

```
Before:  Service ───▶ concrete Repository / Scraper

After:   Service ───▶ Protocol ◀─── concrete Repository / Scraper
```

## 4. Proof: the code is now testable

Because services accept any object with the right methods, tests hand them fakes
instead of a database or the network:

```python
class FakeScraper:
    def scrape(self, req, search_term):
        return [make_job("https://example.com/1", "Cook"), ...]

service = SearchService(FakeScraper(), FakeJobStore(), FakeCache())
```

- `tests/test_search_service.py` runs `SearchService` with a fake scraper, store and cache.
  No job-board call is made.
- `tests/test_favorite_and_job_services.py` runs `FavoriteService` and `JobService`
  with in-memory fakes, with no SQLite.
- The full suite has 74 tests: `cd Job-Search-BE && pytest`.

## 5. Bonus: Interface Segregation

The interfaces are small on purpose. `JobService` needs only `get`, so it depends on
`JobLookup` (one method) and not on the whole repository.
