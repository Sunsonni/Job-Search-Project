from app.db.connection import get_conn
from app.models.job import JOB_COLUMNS


class JobRepository:
    """Queries for the `jobs` table."""

    def save(self, jobs: list[dict]) -> int:
        """Insert jobs, skipping ones already saved (same job_url). Returns how many were new."""
        columns = ", ".join(JOB_COLUMNS)
        placeholders = ", ".join("?" * len(JOB_COLUMNS))
        rows = [tuple(job[column] for column in JOB_COLUMNS) for job in jobs]

        with get_conn() as conn:
            changes_before = conn.total_changes
            conn.executemany(
                f"INSERT OR IGNORE INTO jobs ({columns}) VALUES ({placeholders})",
                rows,
            )
            return conn.total_changes - changes_before

    def get(self, job_url: str) -> dict | None:
        """The saved job with this URL, or None."""
        with get_conn() as conn:
            row = conn.execute(
                f"SELECT {', '.join(JOB_COLUMNS)} FROM jobs WHERE job_url = ?", (job_url,)
            ).fetchone()
        return dict(row) if row else None
