from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.admin.repository import MovieRepository
from app.modules.users.repository import UserRepository
from app.modules.users.model import User
from app.modules.admin.schema import (
    AddMovie, AddMovieResponse,UpdateMovie,
    UpateMovieResponse,DeleteMovieResponse,
    AllMovieRead
)
from app.modules.admin.service import MovieService
from app.shared.dependencies.auth import require_admin

import uuid

router = APIRouter(prefix="/admin", tags=["admin"])


def _movie_service(db: AsyncSession = Depends(get_db)) -> MovieService:
    return MovieService(MovieRepository(db),UserRepository(db))


def _parse_payload_add_movie(
    payload: str = Form(
        ...,
        examples=[
            '{"title": "Mon film", "seance1": "20/12/2026 09:00:00", "seance2": "20/12/2026 14:00:00"}'
        ],
    ),
) -> AddMovie:
    try:
        return AddMovie.model_validate_json(payload)
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(include_url=False, include_context=False),
        )

def _parse_payload_update_movie(
    payload: str = Form(
        None,
        examples=[
            '{"title": "Mon film", "seance1": "20/12/2026 09:00:00", "seance2": "20/12/2026 14:00:00"}'
        ],
    ),
) -> UpdateMovie:

    if payload is None:
        return UpdateMovie()
    
    try:
        return UpdateMovie.model_validate_json(payload)
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=exc.errors(include_url=False, include_context=False),
        )

@router.get(
   "/get_all_movie",
   response_model=list[AllMovieRead],
   status_code=status.HTTP_200_OK 
)
async def get_list_movie(
    current_admin: User = Depends(require_admin),
    service: MovieService = Depends(_movie_service),
) -> list[AllMovieRead]:
    return await service.get_all_movie(current_admin.id)

@router.post(
    "/add_movie",
    response_model=AddMovieResponse,
    status_code=status.HTTP_201_CREATED,
)
async def admin_add_movie(
    payload: AddMovie = Depends(_parse_payload_add_movie),
    current_admin : User = Depends(require_admin),
    video: UploadFile = File(...),
    service: MovieService = Depends(_movie_service),
) -> AddMovieResponse:
    result = await service.add_movie(current_admin.id,payload, video)
    return AddMovieResponse.model_validate(result)


@router.patch(
    "/update_movie/{movie_id}",
    response_model=UpateMovieResponse,
    status_code=status.HTTP_200_OK,
)
async def update_movie(
    movie_id: uuid.UUID,
    current_admin : User = Depends(require_admin),
    payload : UpdateMovie = Depends(_parse_payload_update_movie),
    video: UploadFile = File(None),
    service : MovieService = Depends(_movie_service)
) -> UpateMovieResponse:
    
    result = await service.update_movie_content(movie_id,current_admin.id,payload,video)
    return UpateMovieResponse.model_validate(result)


@router.delete(
    "/cancel_movie/{movie_id}",
    response_model=DeleteMovieResponse,
    status_code=status.HTTP_200_OK
)
async def cancel_movie(
    movie_id: uuid.UUID,
    current_admin : User = Depends(require_admin),
    service : MovieService = Depends(_movie_service)
) -> DeleteMovieResponse:
    
    return await service.cancel(movie_id,current_admin.id)
    