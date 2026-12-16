# Job Search Project: Resume-to-Job Matcher

Upload a PDF resume, confirm the skills and job titles found in it, and get a
ranked list of real job postings that match them.

- **Backend:** Python, FastAPI, SQLite (`Job-Search-BE/`)
- **Frontend:** Vue 3, Vite (`Job-Search-FE/`)
- **Job source:** Indeed, collected with the [python-jobspy](https://github.com/speedyapply/JobSpy) scraper (no API key needed)

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together.

## Requirements

- Python 3.10+
- Node.js 22.18+ (or 24.12+)

No API keys, accounts, or paid services are needed.

## Install

```bash
# Backend
cd Job-Search-BE
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Frontend
cd ../Job-Search-FE
npm install
```

## Run

From the project root, start both servers with one command:

```bash
./dev.sh
```

Then open http://localhost:5174. The API runs on
http://localhost:8000 (interactive docs at http://localhost:8000/docs).

Or run them separately: `Job-Search-BE/run.sh` and `npm run dev` inside `Job-Search-FE/`.

The SQLite database (`Job-Search-BE/jobs.db`) is created automatically on first start.

## Run with Docker

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/). From the
project root, build and start both containers:

```bash
docker compose up --build
```

Then open http://localhost. The API is at http://localhost:8000 (docs at
http://localhost:8000/docs). Stop everything with `docker compose down`.

The database lives in a Docker volume (`job-data`), so saved jobs and favorites
survive restarts. `docker compose down -v` deletes it.

To build and run a single image by hand:

```bash
# Backend
docker build -t job-search-be ./Job-Search-BE
docker run --rm -p 8000:8000 -v job-data:/data job-search-be

# Frontend (VITE_API_URL is baked in at build time and must be reachable from the browser)
docker build -t job-search-fe --build-arg VITE_API_URL=http://localhost:8000 ./Job-Search-FE
docker run --rm -p 80:80 job-search-fe
```

The backend allows requests from `http://localhost` and `http://localhost:5174`
(see `FRONTEND_ORIGINS` in `Job-Search-BE/app/main.py`). If you serve the frontend on
another port, add that origin there.

### Run from Docker Hub

Pull the prebuilt images instead of building them:

```bash
docker pull suneary/job-search-be
docker pull suneary/job-search-fe

docker run -d --name backend -p 8000:8000 -v job-data:/data suneary/job-search-be
docker run -d --name frontend -p 80:80 suneary/job-search-fe
```

Then open http://localhost.

## How to use it

1. **Upload** a text-based PDF resume (max 10 MB).
2. **Review** the suggested keywords. Remove or add any, then set location, remote, job type, and other filters.
3. **Jobs**: see the best matches first, each with a score and the keywords that matched. Click a job to preview it, or favorite it to find it later on the Favorites page.

Repeating an identical search within 24 hours is answered from the database. Use
the refresh button to scrape again.

## Tests

```bash
# Backend
cd Job-Search-BE
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest

# Frontend
cd Job-Search-FE
npm test
```

The backend suite has 74 tests. External services (the job boards, the database) are
replaced with fakes, so the tests need no network. GitHub Actions
(`.github/workflows/test.yml`) runs both suites on every push.

## Privacy

No resume is stored: the PDF is read in memory and only its extracted text is
used during the request. `jobs.db` and `.env` files are git-ignored. Don't commit
a real resume.

## Project docs

- [ARCHITECTURE.md](ARCHITECTURE.md): modules, data flow, database
- [REFACTORING.md](REFACTORING.md): which SOLID principles were applied, why, and how
- [docs/UML.md](docs/UML.md): class diagram and sequence diagram
- [CHANGELOG.md](CHANGELOG.md): differences from the Project 1A design



changing something here
