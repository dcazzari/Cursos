from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app import crud, schemas
from app.config import get_settings
from app.database import get_db, init_db
from app.routers import auth, channels, comments, users
from app.scheduler import shutdown_scheduler, start_scheduler

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    settings = get_settings()
    if settings.scheduler_enabled:
        start_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(title="YouTube Comment Bot", version="0.1.0", lifespan=lifespan)

app.include_router(users.router)
app.include_router(channels.router)
app.include_router(comments.router)
app.include_router(auth.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.get("/users/{user_id}/logs", response_model=list[schemas.PostLogOut], tags=["logs"])
def user_logs(user_id: int, db: Session = Depends(get_db)):
    return crud.list_logs(db, user_id)
