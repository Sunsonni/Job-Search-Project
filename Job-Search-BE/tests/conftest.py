import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import main
from app.db import connection
from app.services import job_scraper


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client backed by an empty throwaway database."""
    monkeypatch.setattr(connection, "DB_PATH", tmp_path / "test.db")
    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def fake_scrape(monkeypatch):
    """Replace the real job board scraper. Returns the list of calls it received."""
    calls = []
    scraped = pd.DataFrame(
        [
            {
                "job_url": "https://example.com/1",
                "site": "indeed",
                "title": "Python Developer",
                "company": "Acme",
                "location": "Austin, TX",
                "date_posted": "2026-01-01",
                "min_amount": 100000.0,
                "max_amount": None,
                "description": "We use Python and Vue.",
            },
            {
                "job_url": "https://example.com/2",
                "site": "indeed",
                "title": "Cook",
                "company": "Diner",
                "location": "Austin, TX",
                "description": "Flip burgers.",
            },
        ]
    )

    def scrape(**kwargs):
        calls.append(kwargs)
        return scraped

    monkeypatch.setattr(job_scraper, "scrape_jobs", scrape)
    return calls
