from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.routes.health import router as health_router
from app.routes.employees import router as employee_router
from app.routes.auth import router as auth_router
from app.core.settings import settings
from app.db.mongo_db import get_db, ensure_indexes, close_client
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI): # startup and shutdown events
    db = await get_db()
    await ensure_indexes(db)
    yield
    await close_client()


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.state.settings = settings
    app.add_middleware(CORSMiddleware, 
                       allow_origins=["http://localhost:5173"], 
                       allow_methods=["*"], 
                       allow_headers=["*"])
    app.include_router(health_router)
    app.include_router(employee_router)
    app.include_router(auth_router)
    return app

app = create_app()
