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

## Privacy

No resume is stored: the PDF is read in memory and only its extracted text is
used during the request. `jobs.db` and `.env` files are git-ignored. Don't commit
a real resume.

## Project docs

- [ARCHITECTURE.md](ARCHITECTURE.md): modules, data flow, database
- [CHANGELOG.md](CHANGELOG.md): differences from the Project 1A design
