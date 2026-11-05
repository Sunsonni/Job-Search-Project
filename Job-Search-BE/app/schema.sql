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
