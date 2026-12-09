from fastapi import APIRouter, Depends, HTTPException, Response

from app.controllers.dependencies import get_client_id, get_favorite_service
from app.errors import JobNotFoundError
from app.models.requests import FavoriteRequest
from app.services.favorite_service import FavoriteService

router = APIRouter()


@router.get("/api/favorites")
def list_favorites(
    client_id: str = Depends(get_client_id),
    service: FavoriteService = Depends(get_favorite_service),
):
    return service.list(client_id)


@router.post("/api/favorites", status_code=201)
def add_favorite(
    req: FavoriteRequest,
    client_id: str = Depends(get_client_id),
    service: FavoriteService = Depends(get_favorite_service),
):
    try:
        service.add(client_id, req.job_url)
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"favorited": True}


@router.delete("/api/favorites", status_code=204)
def remove_favorite(
    job_url: str,
    client_id: str = Depends(get_client_id),
    service: FavoriteService = Depends(get_favorite_service),
):
    service.remove(client_id, job_url)
    return Response(status_code=204)
