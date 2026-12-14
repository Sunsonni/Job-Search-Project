from fastapi import APIRouter, Depends, HTTPException

from app.controllers.dependencies import get_job_service, get_search_service
from app.errors import JobNotFoundError, ScrapeError
from app.models.requests import SearchRequest
from app.services.job_service import JobService
from app.services.search_service import SearchService

router = APIRouter()


@router.post("/api/jobs/search")
def search_jobs(req: SearchRequest, service: SearchService = Depends(get_search_service)):
    try:
        return service.search(req)
    except ScrapeError as e:
        raise HTTPException(status_code=502, detail=f"Scrape failed: {e}")


@router.get("/api/jobs/preview")
def preview_job(job_url: str, service: JobService = Depends(get_job_service)):
    try:
        return service.get(job_url)
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")
