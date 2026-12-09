from app.errors import JobNotFoundError
from app.repositories.job_repository import JobRepository


class JobService:
    def __init__(self, jobs: JobRepository):
        self.jobs = jobs

    def get(self, job_url: str) -> dict:
        """The saved posting for a job, including its full description."""
        job = self.jobs.get(job_url)
        if job is None:
            raise JobNotFoundError(job_url)
        return job
