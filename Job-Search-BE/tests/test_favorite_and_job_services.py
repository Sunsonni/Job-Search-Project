"""FavoriteService and JobService with in-memory stand-ins: no database needed."""

import pytest

from app.errors import JobNotFoundError
from app.services.favorite_service import FavoriteService
from app.services.job_service import JobService

JOB_URL = "https://example.com/1"


class FakeJobLookup:
    """Knows about the jobs it is given, like the jobs table would."""

    def __init__(self, jobs=None):
        self.jobs = {job["job_url"]: job for job in (jobs or [])}

    def get(self, job_url):
        return self.jobs.get(job_url)


class FakeFavoriteStore:
    """Keeps favorites in a set instead of the favorites table."""

    def __init__(self):
        self.pairs = set()

    def list(self, client_id):
        return [{"job_url": url} for owner, url in self.pairs if owner == client_id]

    def add(self, client_id, job_url):
        self.pairs.add((client_id, job_url))

    def remove(self, client_id, job_url):
        self.pairs.discard((client_id, job_url))


def make_favorite_service(known_jobs=None):
    store = FakeFavoriteStore()
    service = FavoriteService(store, FakeJobLookup(known_jobs))
    return service, store


# --- JobService -------------------------------------------------------------


def test_job_service_returns_a_saved_job():
    job = {"job_url": JOB_URL, "title": "Python Developer"}
    service = JobService(FakeJobLookup([job]))

    assert service.get(JOB_URL) == job


def test_job_service_raises_when_the_job_is_unknown():
    service = JobService(FakeJobLookup())

    with pytest.raises(JobNotFoundError):
        service.get(JOB_URL)


# --- FavoriteService --------------------------------------------------------


def test_favorite_service_adds_a_known_job():
    service, store = make_favorite_service([{"job_url": JOB_URL}])

    service.add("client-1", JOB_URL)

    assert store.pairs == {("client-1", JOB_URL)}


def test_favorite_service_refuses_an_unknown_job_and_saves_nothing():
    service, store = make_favorite_service()

    with pytest.raises(JobNotFoundError):
        service.add("client-1", JOB_URL)

    assert store.pairs == set()


def test_favorite_service_adding_twice_is_harmless():
    service, store = make_favorite_service([{"job_url": JOB_URL}])

    service.add("client-1", JOB_URL)
    service.add("client-1", JOB_URL)

    assert len(store.pairs) == 1


def test_favorite_service_lists_only_that_clients_favorites():
    service, _ = make_favorite_service([{"job_url": JOB_URL}, {"job_url": "https://example.com/2"}])
    service.add("client-1", JOB_URL)
    service.add("client-2", "https://example.com/2")

    assert service.list("client-1") == [{"job_url": JOB_URL}]


def test_favorite_service_removes_a_favorite():
    service, store = make_favorite_service([{"job_url": JOB_URL}])
    service.add("client-1", JOB_URL)

    service.remove("client-1", JOB_URL)

    assert store.pairs == set()


def test_favorite_service_removing_a_missing_favorite_is_harmless():
    service, store = make_favorite_service()

    service.remove("client-1", JOB_URL)

    assert store.pairs == set()
