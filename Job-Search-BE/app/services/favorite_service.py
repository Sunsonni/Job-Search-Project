from typing import Protocol

from app.errors import JobNotFoundError
from app.services.job_service import JobLookup


class FavoriteStore(Protocol):
    """Anything that can remember which jobs each client has favorited."""

    def list(self, client_id: str) -> list[dict]: ...

    def add(self, client_id: str, job_url: str) -> None: ...

    def remove(self, client_id: str, job_url: str) -> None: ...


class FavoriteService:
    def __init__(self, favorites: FavoriteStore, jobs: JobLookup):
        self.favorites = favorites
        self.jobs = jobs

    def list(self, client_id: str) -> list[dict]:
        return self.favorites.list(client_id)

    def add(self, client_id: str, job_url: str) -> None:
        """Favorite a job saved by an earlier search. Doing it twice is harmless."""
        if self.jobs.get(job_url) is None:
            raise JobNotFoundError(job_url)
        self.favorites.add(client_id, job_url)

    def remove(self, client_id: str, job_url: str) -> None:
        """Un-favorite a job. Removing one that isn't favorited is harmless."""
        self.favorites.remove(client_id, job_url)
