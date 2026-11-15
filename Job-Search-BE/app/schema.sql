CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_url TEXT UNIQUE NOT NULL,
    site TEXT,
    title TEXT,
    company TEXT,
    location TEXT,
    date_posted TEXT,
    min_amount REAL,
    max_amount REAL,
    description TEXT,
    saved_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Favorites belong to an anonymous browser id (no user accounts).
CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT NOT NULL,
    job_url TEXT NOT NULL REFERENCES jobs (job_url) ON DELETE CASCADE,
    saved_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (client_id, job_url)
);

-- Remembers which jobs each search found, so repeating a search can skip scraping.
CREATE TABLE IF NOT EXISTS searches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    search_key TEXT UNIQUE NOT NULL,
    search_term TEXT NOT NULL,
    searched_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS search_jobs (
    search_id INTEGER NOT NULL REFERENCES searches (id) ON DELETE CASCADE,
    job_url TEXT NOT NULL REFERENCES jobs (job_url) ON DELETE CASCADE,
    PRIMARY KEY (search_id, job_url)
);
