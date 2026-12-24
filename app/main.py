import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.encoders import jsonable_encoder
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db.session import SessionLocal,engine
from app.db.base import Base

from app.core.config import get_settings
from app.core.admin import create_admin
from app.modules.register.router import router as register_router
from app.modules.auth.router import router as auth_router
from app.modules.admin.router import router as admin_router

from app.modules.admin.service import MovieNotFound


settings=get_settings()

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.auto_create_tables:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        try:
            await create_admin(session)
        except Exception:
            logger.exception("Echec de creation de l'administrateur au demarrage")
            await session.rollback()

    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
    docs_url=f"{settings.app_prefix}/docs" if settings.environment=="development" else None,
    redoc_url=f"{settings.app_prefix}/redocs" if settings.environment=="development" else None,
)

@app.exception_handler(RequestValidationError)
async def _validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"message": "Invalid request payload"})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "message": "Validation error.",
            "errors": jsonable_encoder(exc.errors()),
        },
    )

@app.exception_handler(MovieNotFound)
async def movie_not_found_handler(request: Request,exc: MovieNotFound) -> JSONResponse:
    return JSONResponse(status_code=404,content={"detail": str(exc)})

app.add_middleware(GZipMiddleware)

app.include_router(register_router,prefix=settings.app_prefix)
app.include_router(auth_router,prefix=settings.app_prefix)
app.include_router(admin_router,prefix=settings.app_prefix)

