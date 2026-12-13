from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import favorites, health, jobs, resume
from app.db.connection import init_db

# Vite dev server, plus the nginx container served on port 80.
FRONTEND_ORIGINS = ["http://localhost:5174", "http://localhost"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the database tables on startup."""
    init_db()
    yield


app = FastAPI(title="Job Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

for controller in (health, resume, jobs, favorites):
    app.include_router(controller.router)
