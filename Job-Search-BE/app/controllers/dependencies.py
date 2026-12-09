"""Builds the objects the routes need. This is where the real implementations are chosen."""

from fastapi import Header

from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.job_repository import JobRepository
from app.repositories.search_cache_repository import SearchCacheRepository
from app.services.favorite_service import FavoriteService
from app.services.job_scraper import JobSpyScraper
from app.services.job_service import JobService
from app.services.search_service import SearchService


def get_client_id(x_client_id: str = Header(min_length=8, max_length=64)) -> str:
    """The anonymous id the browser generates and sends with every favorites request."""
    return x_client_id


def get_search_service() -> SearchService:
    return SearchService(JobSpyScraper(), JobRepository(), SearchCacheRepository())


def get_job_service() -> JobService:
    return JobService(JobRepository())


def get_favorite_service() -> FavoriteService:
    return FavoriteService(FavoriteRepository(), JobRepository())
