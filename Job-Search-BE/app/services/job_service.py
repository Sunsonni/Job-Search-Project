from typing import Protocol

from app.errors import JobNotFoundError


class JobLookup(Protocol):
    """Anything that can find a saved job by its URL."""

    def get(self, job_url: str) -> dict | None: ...


class JobService:
    def __init__(self, jobs: JobLookup):
        self.jobs = jobs

    def get(self, job_url: str) -> dict:
        """The saved posting for a job, including its full description."""
        job = self.jobs.get(job_url)
        if job is None:
            raise JobNotFoundError(job_url)
        return job
