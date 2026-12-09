"""Job search logic.

SearchService only knows the three interfaces below. It is handed the real scraper and
storage from outside (see controllers/dependencies.py), so either can be swapped
without changing this file.
"""

from typing import Protocol

from app.helpers.search_keys import build_search_key, build_search_term
from app.models.job import JOB_COLUMNS
from app.models.requests import SearchRequest
from app.services.matching import score_job


class JobScraper(Protocol):
    def scrape(self, req: SearchRequest, search_term: str) -> list[dict]: ...


class JobStore(Protocol):
    def save(self, jobs: list[dict]) -> int: ...


class SearchCache(Protocol):
    def load(self, search_key: str) -> tuple[str, list[dict]] | None: ...

    def record(self, search_key: str, search_term: str, jobs: list[dict]) -> str: ...


class SearchService:
    def __init__(self, scraper: JobScraper, jobs: JobStore, cache: SearchCache):
        self.scraper = scraper
        self.jobs = jobs
        self.cache = cache

    def search(self, req: SearchRequest) -> dict:
        """Find jobs for the user's keywords, best match first.

        Repeated searches are answered from the cache, unless `refresh` is set.
        """
        search_term = build_search_term(req.keywords)
        search_key = build_search_key(req, search_term)

        cached = None if req.refresh else self.cache.load(search_key)
        if cached:
            searched_at, jobs = cached
        else:
            jobs = self.scraper.scrape(req, search_term)
            self.jobs.save(jobs)
            # Don't remember empty searches, so trying again will scrape again.
            searched_at = self.cache.record(search_key, search_term, jobs) if jobs else None

        return {
            "search_term": search_term,
            "count": len(jobs),
            "cached": bool(cached),
            "searched_at": searched_at,
            "jobs": self._rank(req.keywords, jobs),
        }

    def _rank(self, keywords: list[str], jobs: list[dict]) -> list[dict]:
        """Score each job against the keywords and sort the best matches first."""
        results = []
        for job in jobs:
            job_text = f"{job['title'] or ''} {job['description'] or ''}"
            match = score_job(keywords, job_text)

            listing = {column: job[column] for column in JOB_COLUMNS if column != "description"}
            results.append({**listing, **match})

        return sorted(results, key=lambda result: result["score"], reverse=True)
