# Change Log: differences from the Project 1A design

The 1A design: Vue 3 frontend, FastAPI backend, PyMuPDF for resumes, JobSpy for job
collection, keyword matching, and SQLite to store favorite jobs.
The core stack did not change. The changes below are what I learned while building it.

## Changes to the design

| # | 1A design said | Final implementation | Why it changed |
| --- | --- | --- | --- |
| 1 | SQLite stores **favorite jobs** only. | SQLite stores **every collected job** (`jobs`), which searches found them (`searches`, `search_jobs`), and favorites (`favorites`). | The assignment requires collecting jobs *and storing them*. Saving every job also means favorites and the preview page can read a job's full description from the database without scraping again. |
| 2 | Workflow: upload, parse, collect jobs, match. | Added a **review step** between parsing and searching. The user confirms or edits the keywords and picks filters (location, remote, job type, posted within, distance) before the search runs. | Automatic keyword extraction is sometimes wrong or incomplete. Letting the user fix the keywords gives better searches than trusting the extraction blindly. |
| 3 | Keywords are taken from the resume and compared to job descriptions (method not specified). | Two-part extraction: a **curated list** of tech skills and job titles with aliases (`skills.py`), plus a **generic extractor** for repeated words and phrases (`generic_terms.py`). A job's score is the percentage of the confirmed keywords that appear in its title or description. A keyword counts as found if it **or any of its aliases** appears as a whole word (`k8s` counts for `kubernetes`). Short ambiguous terms (`c`, `r`, `go`, `excel`, `spark`, `swift`, `rest`) only count when **capitalized**. Every keyword has equal weight. | The curated list alone found almost nothing on a non-tech (healthcare) test resume. The generic extractor makes it work for any field and stays explainable and free (no model, no embeddings). Aliases and the capitalization rule reduce false matches such as "go to market". |
| 4 | Job collection runs on each search. | Each search is remembered by a normalized `search_key`. Repeating the same search within **24 hours** reads from the database instead of scraping. When results come from the saved copy, a "Search again" button appears to force a fresh scrape. A search that returns **no jobs is not saved**, so repeating it scrapes again. | Scraping job boards is slow and can get rate-limited. Caching makes repeat searches instant and keeps the live demo reliable. Empty results aren't saved so a failed or empty search can be retried right away. |
| 5 | Results are ranked and shown. | Results show the **top 5** by score, with a "Show N more" button. Favorited jobs appear in their own section above and don't count toward the 5. | Meets the assignment's top-5 requirement while still letting the user see everything. |
| 6 | A separate **Favorites Manager** module and separate collection/matching modules ("logical modules"). | Modules are separate Python files in **one** FastAPI app (`resume.py`, `matching.py`, `skills.py`, `generic_terms.py`, `db.py`). Job collection, searching, and favorites are functions and routes in `main.py`, not their own files. It is not a microservices design. | Keeps the project simple to run and explain. Collection and favorites were small enough that extra files added no clarity. |
| 7 | Favorites belong to a user. | Favorites belong to an **anonymous browser id** (stored in localStorage and sent in an `X-Client-Id` header). There are no accounts or login. | Accounts were outside the scope. An anonymous id gives per-browser favorites without storing personal data. |
| 8 | Styling: HTML / CSS. | Vite, Vue Router, Tailwind, and the BSDS component library for UI components, with scoped CSS. | A component library gave consistent, accessible buttons, cards, inputs and modals, so more time went into the matching logic. |

## Additions not in 1A

- Job preview modal with the full description and the match score
- Match score badge on each result card
- Favorites page and per-browser favorites
- Automated tests: pytest (backend) and Vitest (frontend)
- `dev.sh` to start the backend and frontend together

## Known limitations

- Scoring is keyword overlap, not true semantic similarity. TF-IDF or embeddings would be the next step (considered in 1A, left out to avoid model dependencies).
- Only text-based PDFs are supported. Scanned or image-only resumes are rejected.
- The only job source used is Indeed (via JobSpy).
- **Stale results:** saved searches are reused for 24 hours even if a posting has since been removed or filled, and scores are calculated from the description saved at scrape time. "Search again" fetches fresh jobs.
- **Result size:** each search asks the job board for at most 20 jobs by default (up to 100 through the API), so the top 5 are the best of that batch, not of every posting on the board.
- **No authentication:** the API is open (anyone who can reach the server can call it). Favorites are separated per browser by an anonymous id, not by a login, so this is fine for a local single-user project but would need real accounts before any deployment.

---

# Change Log: Part Two (SOLID refactor)

This part cleans up the backend so it follows two of the SOLID principles:

- **Single Responsibility:** each file has one job.
- **Dependency Inversion:** the search logic is handed the tools it needs instead of choosing them itself.

## Changes

| # | Before | After | Why it changed |
| --- | --- | --- | --- |
| 1 | `main.py` did almost everything. | `main.py` only starts the app and connects the routes. | One giant file was hard to read and risky to change. |
| 2 | The routes were in `main.py`. | They are in `controllers/`. | Controllers only deal with the web side: taking a request and sending back an answer. |
| 3 | The search, favorites and scraping logic was mixed in with the routes. | It is in `services/`, along with resume reading and matching. | This is what the app actually does, kept apart from how it is reached. |
| 4 | Database queries were written inside the routes and helper functions. | They are in `repositories/`, one file for each kind of data. | A change to a query now happens in one obvious place. |
| 5 | The database setup was a loose file. | The connection and table layout are in `db/`. | Keeps database setup separate from the queries. |
| 6 | Small helper functions sat in `main.py`. | They are in `helpers/`. | They can be found and tested on their own. |
| 7 | Request shapes and the job column list were in `main.py`. | They are in `models/`. `search_location` is now part of `SearchRequest`. | Gives one clear place that describes the data. |
| 8 | The search code used the job board scraper and database directly. | `SearchService` is given a scraper, job storage and cache. It only cares what they can do, not what they are. | This is **Dependency Inversion**. The scraper or database can be swapped without changing the search logic. |
| 9 | Testing a search meant temporarily overwriting parts of the app. | A new test hands `SearchService` fake versions instead. | Shows the benefit of change 8: no real job boards or database needed. |

The app still works the same way as before, and all 66 backend tests pass.
