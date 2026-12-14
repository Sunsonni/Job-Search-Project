from jobspy import scrape_jobs

from app.errors import ScrapeError
from app.helpers.dataframe import dataframe_to_jobs
from app.models.requests import SearchRequest

DEFAULT_DISTANCE_MILES = 50


class JobSpyScraper:
    """Collects jobs from the job boards using JobSpy."""

    def scrape(self, req: SearchRequest, search_term: str) -> list[dict]:
        """Scrape the job boards and return the jobs that have a URL."""
        try:
            df = scrape_jobs(
                site_name=req.site_name,
                search_term=search_term,
                location=req.search_location(),
                is_remote=req.is_remote,
                job_type=req.job_type,
                distance=req.distance or DEFAULT_DISTANCE_MILES,
                results_wanted=req.results_wanted,
                hours_old=req.hours_old,
            )
        except Exception as e:
            raise ScrapeError(str(e)) from e

        jobs = dataframe_to_jobs(df) if not df.empty else []
        return [job for job in jobs if job["job_url"]]
