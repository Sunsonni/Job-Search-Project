from app.db.connection import get_conn
from app.models.job import JOB_COLUMNS


class FavoriteRepository:
    """Queries for the `favorites` table."""

    def list(self, client_id: str) -> list[dict]:
        """This browser's favorite jobs, most recently favorited first."""
        columns = ", ".join(f"jobs.{column}" for column in JOB_COLUMNS if column != "description")

        with get_conn() as conn:
            rows = conn.execute(
                f"SELECT {columns} FROM favorites "
                "JOIN jobs ON jobs.job_url = favorites.job_url "
                "WHERE favorites.client_id = ? "
                "ORDER BY favorites.saved_at DESC, favorites.id DESC",
                (client_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add(self, client_id: str, job_url: str) -> None:
        with get_conn() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO favorites (client_id, job_url) VALUES (?, ?)",
                (client_id, job_url),
            )

    def remove(self, client_id: str, job_url: str) -> None:
        with get_conn() as conn:
            conn.execute(
                "DELETE FROM favorites WHERE client_id = ? AND job_url = ?",
                (client_id, job_url),
            )
