from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.alerts import router as alerts_router
from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.detect import router as detect_router
from app.api.health import router as health_router
from app.api.model import router as model_router
from app.config import settings
from app.database.base import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, version=settings.app_version,
              lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (health_router, auth_router, detect_router, alerts_router,
          dashboard_router, model_router):
    app.include_router(r, prefix="/api")


@app.get("/")
def root():
    return {"service": settings.app_name, "version": settings.app_version,
            "docs": "/docs"}
