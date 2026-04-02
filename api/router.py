from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from api import auth_router, tasks_router
from core.config import settings
from core.database import get_db
from core.storage import MinioStorage, get_storage


common_router = APIRouter()
v1_router = APIRouter(prefix="/v1")


@common_router.get("/")
async def root():
    return JSONResponse({"message": settings.app_name}, status_code=status.HTTP_200_OK)


@common_router.get("/health")
async def health(
    db: AsyncSession = Depends(get_db),
    storage: MinioStorage = Depends(get_storage),
):
    db_ok = True
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    minio_ok = await storage.check_health()
    is_healthy = db_ok and minio_ok

    return JSONResponse(
        {
            "status": "ok" if is_healthy else "error",
            "database": "ok" if db_ok else "error",
            "minio": "ok" if minio_ok else "error",
        },
        status_code=(
            status.HTTP_200_OK
            if is_healthy
            else status.HTTP_503_SERVICE_UNAVAILABLE
        ),
    )


@common_router.get("/info")
async def info():
    return {
        "version": settings.app_version,
        "environment": settings.app_env,
    }


v1_router.include_router(auth_router)
v1_router.include_router(tasks_router)
