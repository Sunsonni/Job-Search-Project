# Architecture

## Level 1: System context

```mermaid
flowchart LR
    U[User] -->|PDF resume + filters| FE[Vue frontend]
    FE -->|JSON over HTTP| BE[FastAPI backend]
    BE -->|scrape| JB[(Indeed via JobSpy)]
    BE <-->|read / write| DB[(SQLite jobs.db)]
```

## Level 2: Containers and modules

```mermaid
flowchart TB
    subgraph FE[Job-Search-FE - Vue 3]
        Steps[Upload / Review / Results steps]
        Flow[useSearchFlow composable<br/>shared state]
        Fav[useFavorites composable]
        Api[api.js - API_URL]
        Steps --> Flow
        Steps --> Fav
        Flow --> Api
        Fav --> Api
    end

    subgraph BE[Job-Search-BE - FastAPI]
        Main[main.py<br/>app setup]
        Controllers[controllers/<br/>HTTP routes]
        Services[services/<br/>search, favorites, resume, matching]
        Helpers[helpers/<br/>small pure functions]
        Scraper[services/job_scraper.py]
        Repos[repositories/<br/>SQL queries]
        Dbpy[db/<br/>connection + schema.sql]
        Main --> Controllers
        Controllers --> Services
        Services --> Helpers
        Controllers -->|builds| Scraper
        Controllers -->|builds| Repos
        Services -->|uses| Repos
        Repos --> Dbpy
    end

    Api -->|HTTP| Controllers
    Scraper -->|scrape_jobs| JobSpy[python-jobspy]
    Dbpy --> SQLite[(jobs.db)]
```

| Module | Responsibility |
| --- | --- |
| `controllers/` | HTTP routes. Turn service errors into status codes. `dependencies.py` chooses the real scraper and repositories. |
| `services/search_service.py` | Cache check, scrape, save, score and rank. Depends only on the `JobScraper`, `JobStore` and `SearchCache` interfaces. |
| `services/job_service.py`, `services/favorite_service.py` | Job preview and favorites rules. |
| `services/job_scraper.py` | Collects postings with JobSpy. |
| `services/resume_parser.py` | Validates a PDF and extracts text with PyMuPDF. Raises `ResumeParseError` for bad files. |
| `services/skills.py` | Curated vocabulary: canonical skill/title mapped to aliases (`vue` -> `vue.js`, `vuejs`). |
| `services/generic_terms.py` | Fallback extractor for any field: counts repeated words and two-word phrases in the resume, minus stopwords and resume filler. |
| `services/matching.py` | Pure functions. `extract_keywords` finds curated terms first, then fills remaining slots from `generic_terms.py`. `score_job` scores a job against keywords. |
| `helpers/` | DataFrame cleanup and search term / cache key building. |
| `repositories/` | All SQL queries: jobs, search cache, favorites. |
| `models/` | Request models and the job column list. |
| `db/` | SQLite connection (foreign keys on) and table definitions. |
| `useSearchFlow.js` | State for the 3-step flow: file, keywords, filters, results. |

## Level 3: Data flow for one search

```mermaid
sequenceDiagram
    actor U as User
    participant FE as Frontend
    participant BE as Backend
    participant DB as SQLite
    participant JB as Indeed (JobSpy)

    U->>FE: Upload resume.pdf
    FE->>BE: POST /api/resume/parse
    BE->>BE: parse_pdf, then extract_keywords
    BE-->>FE: text + suggested keywords
    U->>FE: Edit keywords, set filters
    FE->>BE: POST /api/jobs/search
    BE->>DB: searches lookup (search_key, last 24h)
    alt cache hit
        DB-->>BE: saved jobs
    else cache miss or refresh
        BE->>JB: scrape_jobs(search term, location, ...)
        JB-->>BE: job postings
        BE->>DB: INSERT OR IGNORE jobs, record search
    end
    BE->>BE: score_job for every job, sort by score
    BE-->>FE: ranked jobs
    FE-->>U: results
```

1. **Parse.** The PDF is read in memory and turned into text. The text is scanned against the vocabulary in `skills.py` (titles first, then skills), and up to 10 repeated words and phrases from the resume itself fill the remaining slots, up to 20 suggestions in total. The curated list makes tech resumes precise; the generic extractor makes other fields (nursing, finance...) work too. The resume itself is never saved.
2. **Confirm.** The user edits the keywords and picks filters. Keeping a human in the loop means a bad extraction can be fixed before searching.
3. **Collect.** The first 3 keywords become the job-board search text (boards handle long queries badly). Results are saved in `jobs`, deduplicated by `job_url`. An identical search within 24 hours reuses saved jobs instead of scraping.
4. **Match.** Every collected job is scored against *all* keywords (see below) and sorted best first.
5. **Show.** The frontend displays the ranked list.

## How matching works

Keyword-overlap scoring, not embeddings:

```
score = 100 * (keywords found in job title + description) / (total keywords)
```

- Matching is whole-term and case-insensitive, with alias support (`k8s` counts as `kubernetes`).
- Ambiguous short terms (`c`, `r`, `go`, `excel`, `spark`, `swift`, `rest`) only match when capitalized, so "go to market" is not a Go match.
- Regexes handle `c++`, `c#`, `.net` and avoid matching `js` inside `Vue.js`.

Trade-offs: it is explainable (each result lists `matched_keywords`), fast, and free, but it can't understand synonyms outside the vocabulary or weight skills by importance.

## Database

```mermaid
erDiagram
    jobs ||--o{ search_jobs : "found by"
    searches ||--o{ search_jobs : "contains"
    jobs ||--o{ favorites : "favorited as"

    jobs { int id PK; text job_url UK; text title; text company; text location; text description }
    searches { int id PK; text search_key UK; text search_term; text searched_at }
    search_jobs { int search_id FK; text job_url FK }
    favorites { int id PK; text client_id; text job_url FK }
```

- `jobs`: every posting ever collected, unique by `job_url`.
- `searches` + `search_jobs`: which jobs each search returned (the 24h cache). `search_key` is a normalized JSON of the search parameters.
- `favorites`: tied to an anonymous `client_id` the browser generates; there are no user accounts.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/resume/parse` | PDF to text + suggested keywords |
| POST | `/api/jobs/search` | Collect (or reuse) jobs and return them ranked |
| GET | `/api/jobs/preview?job_url=` | Full posting incl. description |
| GET/POST/DELETE | `/api/favorites` | Per-browser favorites (`X-Client-Id` header) |
| GET | `/api/health` | Health check |

## Key decisions

- **SQLite:** zero setup, one file, plenty for a single-user app.
- **JobSpy instead of a paid API:** real postings with no key or cost.
- **Keyword scoring instead of embeddings:** explainable in an interview and no model download.
- **Scoring in Python at request time:** scores depend on the user's keywords, so they are not stored.
