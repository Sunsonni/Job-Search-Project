import math

import pandas as pd

from app.db.connection import get_conn
from app.helpers.dataframe import dataframe_to_jobs
from app.helpers.search_keys import build_search_key
from app.models.job import JOB_COLUMNS
from app.models.requests import SearchRequest
from app.repositories.job_repository import JobRepository
from app.services import job_scraper

SEARCH = {"keywords": ["python", "vue"], "location": "Austin, TX"}


def make_request(**overrides):
    return SearchRequest(**{**SEARCH, **overrides})


def count_rows(table):
    with get_conn() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


# --- dataframe_to_jobs ------------------------------------------------------


def test_dataframe_to_jobs_fills_missing_columns_with_none():
    df = pd.DataFrame([{"job_url": "https://example.com/1", "title": "Cook"}])

    job = dataframe_to_jobs(df)[0]

    assert job["title"] == "Cook"
    assert job["company"] is None
    assert set(job) == set(JOB_COLUMNS)


def test_dataframe_to_jobs_turns_nan_into_none():
    df = pd.DataFrame([{"job_url": "https://example.com/1", "min_amount": math.nan}])

    assert dataframe_to_jobs(df)[0]["min_amount"] is None


def test_dataframe_to_jobs_converts_date_to_string():
    df = pd.DataFrame([{"job_url": "https://example.com/1", "date_posted": pd.Timestamp("2026-01-05")}])

    assert dataframe_to_jobs(df)[0]["date_posted"] == "2026-01-05 00:00:00"


# --- Scrape parameters ------------------------------------------------------


def test_scrape_receives_the_users_filters(client, fake_scrape):
    client.post(
        "/api/jobs/search",
        json={**SEARCH, "job_type": "fulltime", "distance": 25, "results_wanted": 7, "hours_old": 48},
    )

    call = fake_scrape[0]
    assert call["site_name"] == ["indeed"]
    assert call["search_term"] == "python vue"
    assert call["location"] == "Austin, TX"
    assert call["job_type"] == "fulltime"
    assert call["distance"] == 25
    assert call["results_wanted"] == 7
    assert call["hours_old"] == 48


def test_scrape_uses_default_distance_when_none_given(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)

    assert fake_scrape[0]["distance"] == job_scraper.DEFAULT_DISTANCE_MILES


def test_blank_location_is_sent_as_none(client, fake_scrape):
    client.post("/api/jobs/search", json={**SEARCH, "location": "   "})

    assert fake_scrape[0]["location"] is None


# --- Saving scraped jobs ----------------------------------------------------


def test_scraped_jobs_are_saved_to_the_database(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)

    assert count_rows("jobs") == 2
    assert count_rows("searches") == 1
    assert count_rows("search_jobs") == 2


def test_jobs_without_a_url_are_dropped(client, monkeypatch):
    scraped = pd.DataFrame(
        [
            {"job_url": "https://example.com/1", "title": "Python Developer"},
            {"job_url": None, "title": "No link"},
        ]
    )
    monkeypatch.setattr(job_scraper, "scrape_jobs", lambda **kwargs: scraped)

    body = client.post("/api/jobs/search", json=SEARCH).json()

    assert [job["title"] for job in body["jobs"]] == ["Python Developer"]
    assert count_rows("jobs") == 1


def test_same_job_from_two_searches_is_stored_once(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    client.post("/api/jobs/search", json={**SEARCH, "keywords": ["python", "django"]})

    assert len(fake_scrape) == 2
    assert count_rows("jobs") == 2
    assert count_rows("searches") == 2


def test_save_jobs_counts_only_new_jobs(client):
    job = {**dict.fromkeys(JOB_COLUMNS), "job_url": "https://example.com/1", "title": "Cook"}

    assert JobRepository().save([job]) == 1
    assert JobRepository().save([job]) == 0


def test_refresh_replaces_the_saved_search(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    client.post("/api/jobs/search", json={**SEARCH, "refresh": True})

    assert count_rows("searches") == 1
    assert count_rows("search_jobs") == 2


# --- Empty results ----------------------------------------------------------


def test_empty_scrape_returns_no_jobs_and_is_not_remembered(client, monkeypatch):
    calls = []

    def empty(**kwargs):
        calls.append(kwargs)
        return pd.DataFrame()

    monkeypatch.setattr(job_scraper, "scrape_jobs", empty)

    first = client.post("/api/jobs/search", json=SEARCH).json()
    client.post("/api/jobs/search", json=SEARCH)

    assert first["count"] == 0
    assert first["searched_at"] is None
    assert count_rows("searches") == 0
    assert len(calls) == 2  # not cached, so the second search scraped again


# --- Cache ------------------------------------------------------------------


def test_expired_cache_scrapes_again(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    with get_conn() as conn:
        conn.execute("UPDATE searches SET searched_at = datetime('now', '-25 hours')")

    second = client.post("/api/jobs/search", json=SEARCH).json()

    assert second["cached"] is False
    assert len(fake_scrape) == 2


def test_cache_is_used_just_inside_the_window(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    with get_conn() as conn:
        conn.execute("UPDATE searches SET searched_at = datetime('now', '-23 hours')")

    second = client.post("/api/jobs/search", json=SEARCH).json()

    assert second["cached"] is True
    assert len(fake_scrape) == 1


def test_different_filters_do_not_share_a_cache_entry(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    client.post("/api/jobs/search", json={**SEARCH, "job_type": "contract"})

    assert len(fake_scrape) == 2


def test_search_key_ignores_keyword_case_and_site_order():
    first = make_request(keywords=["Python"], site_name=["indeed", "linkedin"])
    second = make_request(keywords=["python"], site_name=["linkedin", "indeed"])

    assert build_search_key(first, "Python") == build_search_key(second, "python")


def test_search_key_ignores_location_when_remote():
    first = make_request(is_remote=True, location="Austin")
    second = make_request(is_remote=True, location="Dallas")

    assert build_search_key(first, "python") == build_search_key(second, "python")


def test_cached_results_are_still_scored(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)

    cached = client.post("/api/jobs/search", json=SEARCH).json()

    assert cached["cached"] is True
    assert cached["jobs"][0]["score"] == 100
    assert cached["jobs"][0]["matched_keywords"] == ["python", "vue"]
