import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware

from app.db.session import SessionLocal,engine
from app.db.base import Base

from app.core.config import get_settings
from app.core.admin import create_admin
from app.modules.register.router import router as register_router
from app.modules.auth.router import router as auth_router
from app.modules.admin.router import router as admin_router

from app.modules.admin.service import MovieNotFound
from app.modules.admin.exception import (
    InvalidRequestPayload,InvalidSessionOrder,
    SessionNotScheduledInAdvance,InsufficientSessionInterval
)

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


@app.exception_handler(HTTPException)
async def _http_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})



# --- Admin exception --- #

@app.exception_handler(InvalidRequestPayload)
async def invalid_request_payload(
    request: Request,exc: InvalidRequestPayload
) -> JSONResponse:
    return JSONResponse(status_code=422,content={"detail": str(exc)})

@app.exception_handler(InvalidSessionOrder)
async def invalid_session_order(
    request: Request,exc: InvalidSessionOrder
) -> JSONResponse:
    return JSONResponse(status_code=400,content={"detail": str(exc)})

@app.exception_handler(SessionNotScheduledInAdvance)
async def session_not_schedule_in_advance(
    request: Request,exc: SessionNotScheduledInAdvance
) -> JSONResponse:
    return JSONResponse(status_code=400,content={"detail": str(exc)})

@app.exception_handler(InsufficientSessionInterval)
async def session_not_schedule_in_advance(
    request: Request,exc: InsufficientSessionInterval
) -> JSONResponse:
    return JSONResponse(status_code=400,content={"detail": str(exc)})





@app.exception_handler(MovieNotFound)
async def movie_not_found_handler(request: Request,exc: MovieNotFound) -> JSONResponse:
    return JSONResponse(status_code=404,content={"detail": str(exc)})

app.add_middleware(GZipMiddleware)

app.include_router(register_router,prefix=settings.app_prefix)
app.include_router(auth_router,prefix=settings.app_prefix)
app.include_router(admin_router,prefix=settings.app_prefix)

