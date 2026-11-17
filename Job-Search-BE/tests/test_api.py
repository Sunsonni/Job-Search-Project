from app import main
from tests.test_resume import make_pdf

CLIENT = {"X-Client-Id": "client-12345"}
SEARCH = {"keywords": ["python", "vue"], "location": "Austin, TX"}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


# --- Resume -----------------------------------------------------------------


def test_parse_resume_returns_text_and_keywords(client):
    pdf = make_pdf("Software Engineer using Python")

    res = client.post("/api/resume/parse", files={"file": ("cv.pdf", pdf, "application/pdf")})

    body = res.json()
    assert res.status_code == 200
    assert body["filename"] == "cv.pdf"
    assert [k["term"] for k in body["keywords"]] == ["software engineer", "python"]


def test_parse_resume_rejects_bad_file(client):
    res = client.post("/api/resume/parse", files={"file": ("cv.pdf", b"nope", "application/pdf")})

    assert res.status_code == 422


def test_parse_resume_rejects_oversized_file(client, monkeypatch):
    monkeypatch.setattr(main, "MAX_RESUME_BYTES", 10)

    res = client.post("/api/resume/parse", files={"file": ("cv.pdf", b"%PDF" + b"x" * 20, "application/pdf")})

    assert res.status_code == 413


# --- Search -----------------------------------------------------------------


def test_search_scores_sorts_and_hides_descriptions(client, fake_scrape):
    body = client.post("/api/jobs/search", json=SEARCH).json()

    assert body["search_term"] == "python vue"
    assert body["cached"] is False
    assert [job["title"] for job in body["jobs"]] == ["Python Developer", "Cook"]
    assert body["jobs"][0]["score"] == 100
    assert body["jobs"][0]["matched_keywords"] == ["python", "vue"]
    assert body["jobs"][1]["score"] == 0
    assert "description" not in body["jobs"][0]


def test_search_uses_only_first_keywords_in_search_term(client, fake_scrape):
    client.post("/api/jobs/search", json={"keywords": ["a", "b", "c", "d"]})

    assert fake_scrape[0]["search_term"] == "a b c"


def test_repeat_search_is_served_from_cache(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    second = client.post("/api/jobs/search", json=SEARCH).json()

    assert len(fake_scrape) == 1
    assert second["cached"] is True
    assert second["count"] == 2


def test_refresh_scrapes_again(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    client.post("/api/jobs/search", json={**SEARCH, "refresh": True})

    assert len(fake_scrape) == 2


def test_remote_search_ignores_location(client, fake_scrape):
    client.post("/api/jobs/search", json={**SEARCH, "is_remote": True})

    assert fake_scrape[0]["location"] is None
    assert fake_scrape[0]["is_remote"] is True


def test_search_requires_keywords(client):
    assert client.post("/api/jobs/search", json={"keywords": []}).status_code == 422


def test_scrape_failure_is_a_502(client, monkeypatch):
    def broken(**kwargs):
        raise RuntimeError("blocked")

    monkeypatch.setattr(main, "scrape_jobs", broken)

    res = client.post("/api/jobs/search", json=SEARCH)

    assert res.status_code == 502
    assert "blocked" in res.json()["detail"]


# --- Jobs -------------------------------------------------------------------


def test_preview_returns_full_description(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)

    res = client.get("/api/jobs/preview", params={"job_url": "https://example.com/1"})

    assert res.json()["description"] == "We use Python and Vue."


def test_preview_unknown_job_is_404(client):
    assert client.get("/api/jobs/preview", params={"job_url": "nope"}).status_code == 404


def test_get_and_delete_job(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    job_id = client.get("/api/jobs").json()[0]["id"]

    assert client.get(f"/api/jobs/{job_id}").status_code == 200
    assert client.delete(f"/api/jobs/{job_id}").status_code == 204
    assert client.get(f"/api/jobs/{job_id}").status_code == 404
    assert client.delete(f"/api/jobs/{job_id}").status_code == 404


# --- Favorites --------------------------------------------------------------


def test_favorite_lifecycle(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    url = "https://example.com/1"

    assert client.post("/api/favorites", json={"job_url": url}, headers=CLIENT).status_code == 201
    # Favoriting twice is harmless
    assert client.post("/api/favorites", json={"job_url": url}, headers=CLIENT).status_code == 201

    favorites = client.get("/api/favorites", headers=CLIENT).json()
    assert [job["job_url"] for job in favorites] == [url]
    assert "description" not in favorites[0]

    assert client.delete("/api/favorites", params={"job_url": url}, headers=CLIENT).status_code == 204
    assert client.get("/api/favorites", headers=CLIENT).json() == []


def test_favorites_are_per_client(client, fake_scrape):
    client.post("/api/jobs/search", json=SEARCH)
    client.post("/api/favorites", json={"job_url": "https://example.com/1"}, headers=CLIENT)

    other = client.get("/api/favorites", headers={"X-Client-Id": "someone-else-1"})

    assert other.json() == []


def test_favoriting_unknown_job_is_404(client):
    res = client.post("/api/favorites", json={"job_url": "nope"}, headers=CLIENT)

    assert res.status_code == 404


def test_favorites_require_client_id(client):
    assert client.get("/api/favorites").status_code == 422
