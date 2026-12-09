from typing import Literal

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """What the user confirmed on the review step."""

    keywords: list[str] = Field(min_length=1)
    location: str | None = None
    is_remote: bool = False
    job_type: Literal["fulltime", "parttime", "contract", "internship"] | None = None
    distance: int | None = Field(default=None, ge=5, le=200)  # miles from the location
    site_name: list[str] = ["indeed"]
    results_wanted: int = Field(default=20, ge=1, le=100)
    hours_old: int | None = None  # only jobs posted within this many hours
    refresh: bool = False  # True skips the saved results and scrapes again

    def search_location(self) -> str | None:
        """The location to search in. Remote jobs have no city, and combining "remote only"
        with a city returns nothing, so the location is ignored when remote is on."""
        if self.is_remote:
            return None
        return (self.location or "").strip() or None


class FavoriteRequest(BaseModel):
    job_url: str
