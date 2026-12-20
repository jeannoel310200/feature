from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware


from app.core.config import get_settings
from app.modules.register.router import router as register_router
from app.modules.auth.router import router as auth_router

settings=get_settings()

app = FastAPI(
    title=settings.app_name,
    docs_url=f"{settings.app_prefix}/docs" if settings.environment=="development" else None,
    redoc_url=f"{settings.app_prefix}/redocs" if settings.environment=="development" else None,
)

@app.exception_handler(RequestValidationError)
async def _validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"message": "Invalid request payload"})


@app.exception_handler(HTTPException)
async def _http_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})


app.add_middleware(GZipMiddleware)

app.include_router(register_router,prefix=settings.app_prefix)
app.include_router(auth_router,prefix=settings.app_prefix)

