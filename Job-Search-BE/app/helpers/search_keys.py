import json

from app.models.requests import SearchRequest

# How many of the user's keywords go into the job board search text. Job boards
# do poorly with long queries, so the rest of the keywords are used only for scoring.
SEARCH_TERM_KEYWORDS = 3


def build_search_term(keywords: list[str]) -> str:
    """Use the first few keywords as the job board search text."""
    return " ".join(keywords[:SEARCH_TERM_KEYWORDS])


def build_search_key(req: SearchRequest, search_term: str) -> str:
    """A string that is the same for searches that would return the same jobs."""
    return json.dumps(
        {
            "term": search_term.lower(),
            "location": (req.search_location() or "").lower(),
            "remote": req.is_remote,
            "job_type": req.job_type,
            "distance": req.distance,
            "sites": sorted(req.site_name),
            "results_wanted": req.results_wanted,
            "hours_old": req.hours_old,
        },
        sort_keys=True,
    )
