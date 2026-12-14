"""SearchService with stand-ins: no job boards, no database, no monkeypatching."""

from app.models.job import JOB_COLUMNS
from app.models.requests import SearchRequest
from app.services.search_service import SearchService


def make_job(url, title):
    return {**dict.fromkeys(JOB_COLUMNS), "job_url": url, "title": title}


class FakeScraper:
    def scrape(self, req, search_term):
        return [make_job("https://example.com/1", "Cook"), make_job("https://example.com/2", "Python Developer")]


class FakeJobStore:
    def __init__(self):
        self.saved = []

    def save(self, jobs):
        self.saved.extend(jobs)
        return len(jobs)


class FakeCache:
    def load(self, search_key):
        return None

    def record(self, search_key, search_term, jobs):
        return "2026-01-01 00:00:00"


def test_search_saves_the_jobs_and_ranks_the_best_match_first():
    store = FakeJobStore()
    service = SearchService(FakeScraper(), store, FakeCache())

    result = service.search(SearchRequest(keywords=["python"]))

    assert [job["title"] for job in result["jobs"]] == ["Python Developer", "Cook"]
    assert len(store.saved) == 2
