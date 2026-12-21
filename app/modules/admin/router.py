from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.admin.repository import MovieRepository
from app.modules.admin.schema import (
    AddMovie, AddMovieResponse,MovieTitle,MovieTitleResponse
    )
from app.modules.admin.service import MovieService
from app.modules.users.repository import UserRepository
from app.shared.dependencies.auth import require_admin

import uuid

router = APIRouter(prefix="/admin", tags=["admin"])


def _movie_service(db: AsyncSession = Depends(get_db)) -> MovieService:
    return MovieService(UserRepository(db), MovieRepository(db))


def _parse_payload(
    payload: str = Form(
        ...,
        examples=[
            '{"title": "Mon film", "seance1": "20/12/2026 22:55:00", "seance2": "20/12/2026 23:55:00"}'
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


@router.post(
    "/add_movie",
    response_model=AddMovieResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def admin_add_movie(
    payload: AddMovie = Depends(_parse_payload),
    video: UploadFile = File(...),
    service: MovieService = Depends(_movie_service),
) -> AddMovieResponse:
    result = await service.add_movie(payload, video)
    return AddMovieResponse.model_validate(result)


@router.patch(
    "/update_movie_title/{movie_title_id}",
    response_model=MovieTitleResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_admin)]
)
async def movie_title(
    movie_title_id: uuid.UUID,
    payload : MovieTitle,
    service : MovieService = Depends(_movie_service)
) -> MovieTitleResponse:
    
    result = await service.update_movie_title(movie_title_id,payload)
    return MovieTitleResponse.model_validate(result)