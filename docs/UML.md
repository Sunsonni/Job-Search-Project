# UML Diagrams

Both diagrams are written in [Mermaid](https://mermaid.js.org/) and render directly on GitHub.
The same source is in `class-diagram.mmd` and `sequence-diagram.mmd` in this folder.

## Class diagram

The dashed arrows with an open triangle (`<|..`) show each real class implementing a
`Protocol`. Services hold the Protocols, not the real classes. That is Dependency
Inversion. Only `Dependencies` (the composition root) knows the real classes.

```mermaid
classDiagram
    direction TB

    %% ---------- Controllers (HTTP) ----------
    class JobsController {
        <<router>>
        +search_jobs(req, service) dict
        +preview_job(job_url, service) dict
    }
    class FavoritesController {
        <<router>>
        +list_favorites(client_id, service) list
        +add_favorite(req, client_id, service) dict
        +remove_favorite(job_url, client_id, service) Response
    }
    class ResumeController {
        <<router>>
        +parse_resume(file) dict
    }
    class Dependencies {
        <<composition root>>
        +get_search_service() SearchService
        +get_job_service() JobService
        +get_favorite_service() FavoriteService
        +get_client_id(x_client_id) str
    }

    %% ---------- Abstractions (Protocols) ----------
    class JobScraper {
        <<Protocol>>
        +scrape(req, search_term) list~dict~
    }
    class JobStore {
        <<Protocol>>
        +save(jobs) int
    }
    class SearchCache {
        <<Protocol>>
        +load(search_key) tuple
        +record(search_key, search_term, jobs) str
    }
    class JobLookup {
        <<Protocol>>
        +get(job_url) dict
    }
    class FavoriteStore {
        <<Protocol>>
        +list(client_id) list~dict~
        +add(client_id, job_url)
        +remove(client_id, job_url)
    }

    %% ---------- Services (business rules) ----------
    class SearchService {
        -scraper: JobScraper
        -jobs: JobStore
        -cache: SearchCache
        +search(req) dict
        -_rank(keywords, jobs) list
    }
    class JobService {
        -jobs: JobLookup
        +get(job_url) dict
    }
    class FavoriteService {
        -favorites: FavoriteStore
        -jobs: JobLookup
        +list(client_id) list
        +add(client_id, job_url)
        +remove(client_id, job_url)
    }

    %% ---------- Implementations ----------
    class JobSpyScraper {
        +scrape(req, search_term) list~dict~
    }
    class JobRepository {
        +save(jobs) int
        +get(job_url) dict
    }
    class SearchCacheRepository {
        +load(search_key) tuple
        +record(search_key, search_term, jobs) str
    }
    class FavoriteRepository {
        +list(client_id) list~dict~
        +add(client_id, job_url)
        +remove(client_id, job_url)
    }

    %% ---------- Pure logic, models, errors ----------
    class Matching {
        <<module>>
        +extract_keywords(text) list
        +score_job(keywords, job_text) dict
    }
    class ResumeParser {
        <<module>>
        +parse_pdf(data) dict
    }
    class SearchRequest {
        <<pydantic model>>
        +keywords: list~str~
        +location: str
        +is_remote: bool
        +job_type: str
        +distance: int
        +site_name: list~str~
        +results_wanted: int
        +hours_old: int
        +refresh: bool
        +search_location() str
    }
    class FavoriteRequest {
        <<pydantic model>>
        +job_url: str
    }
    class ScrapeError {
        <<exception>>
    }
    class JobNotFoundError {
        <<exception>>
    }

    %% ---------- Relationships ----------
    JobsController ..> SearchService : uses
    JobsController ..> JobService : uses
    FavoritesController ..> FavoriteService : uses
    ResumeController ..> ResumeParser : uses
    ResumeController ..> Matching : uses
    JobsController ..> Dependencies : Depends()
    FavoritesController ..> Dependencies : Depends()

    Dependencies ..> SearchService : creates
    Dependencies ..> JobService : creates
    Dependencies ..> FavoriteService : creates
    Dependencies ..> JobSpyScraper : creates
    Dependencies ..> JobRepository : creates
    Dependencies ..> SearchCacheRepository : creates
    Dependencies ..> FavoriteRepository : creates

    SearchService o-- JobScraper
    SearchService o-- JobStore
    SearchService o-- SearchCache
    SearchService ..> Matching : score_job
    SearchService ..> SearchRequest
    JobService o-- JobLookup
    FavoriteService o-- FavoriteStore
    FavoriteService o-- JobLookup

    JobScraper <|.. JobSpyScraper : implements
    JobStore <|.. JobRepository : implements
    JobLookup <|.. JobRepository : implements
    SearchCache <|.. SearchCacheRepository : implements
    FavoriteStore <|.. FavoriteRepository : implements

    JobSpyScraper ..> ScrapeError : raises
    JobService ..> JobNotFoundError : raises
    FavoriteService ..> JobNotFoundError : raises
    JobsController ..> SearchRequest
    FavoritesController ..> FavoriteRequest
```

## Sequence diagram: `POST /api/jobs/search`

```mermaid
sequenceDiagram
    actor User
    participant FE as Vue Frontend
    participant C as JobsController
    participant D as Dependencies
    participant S as SearchService
    participant Cache as SearchCacheRepository
    participant Scr as JobSpyScraper
    participant Jobs as JobRepository
    participant M as Matching

    User->>FE: Confirm keywords, click Search
    FE->>C: POST /api/jobs/search (SearchRequest)
    C->>D: get_search_service()
    D-->>C: SearchService(JobSpyScraper, JobRepository, SearchCacheRepository)
    C->>S: search(req)
    S->>S: build_search_term(), build_search_key()

    alt refresh is false
        S->>Cache: load(search_key)
        Cache-->>S: (searched_at, jobs) or None
    end

    alt cache miss, or refresh requested
        S->>Scr: scrape(req, search_term)
        Scr-->>S: list of jobs
        Note over Scr,S: on failure Scr raises ScrapeError
        S->>Jobs: save(jobs)
        Jobs-->>S: number of new jobs
        opt jobs is not empty
            S->>Cache: record(search_key, search_term, jobs)
            Cache-->>S: searched_at
        end
    end

    loop each job
        S->>M: score_job(keywords, job_text)
        M-->>S: score and matched terms
    end
    S->>S: sort by score, best first
    S-->>C: result dict
    C-->>FE: 200 JSON (jobs, count, cached, searched_at)
    FE-->>User: Ranked job list

    Note over C,FE: ScrapeError becomes HTTP 502
```
