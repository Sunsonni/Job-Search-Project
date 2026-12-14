from app.db.connection import get_conn

# A repeated search within this many hours is answered from the database instead of
# scraping the job boards again.
SEARCH_CACHE_HOURS = 24


class SearchCacheRepository:
    """Queries that remember which jobs each search found."""

    def load(self, search_key: str) -> tuple[str, list[dict]] | None:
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

    def record(self, search_key: str, search_term: str, jobs: list[dict]) -> str:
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
            row = conn.execute(
                "SELECT searched_at FROM searches WHERE id = ?", (search_id,)
            ).fetchone()
        return row["searched_at"]
