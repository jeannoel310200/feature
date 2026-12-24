from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.admin.repository import MovieRepository
from app.modules.admin.video_storage_service import VideoStorageService
from app.modules.users.model import User
from app.modules.admin.schema import (
    AddMovie, AddMovieResponse,UpdateMovie,
    UpdateMovieResponse,MovieRead,OneMovieRead
)
from app.modules.admin.service import MovieService
from app.shared.dependencies.auth import require_admin

from app.modules.exception.service import HTTPExceptionError

import uuid

router = APIRouter(prefix="/admin", tags=["admin"])

error = HTTPExceptionError()

def _movie_service(db: AsyncSession = Depends(get_db)) -> MovieService:
    return MovieService(MovieRepository(db),VideoStorageService())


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
        raise error.build(
            status.HTTP_422_UNPROCESSABLE_CONTENT,exc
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
        raise error.build(
            status.HTTP_422_UNPROCESSABLE_CONTENT,exc
        )

    
# -- get all movie -- #
@router.get(
   "/movies",
   response_model=list[MovieRead],
   status_code=status.HTTP_200_OK 
)
async def get_list_movie(
    current_admin: User = Depends(require_admin),
    service: MovieService = Depends(_movie_service),
) -> list[MovieRead]:
    movies = await service.get_all_movie()
    return [
        MovieRead.model_validate(movie) for movie in movies
    ]


# -- get one movie -- #
@router.get(
    "/movie/{movie_id}",
    status_code=status.HTTP_200_OK,
    response_model=OneMovieRead   
)
async def get_a_movie(
    movie_id: uuid.UUID,
    current_admin : User = Depends(require_admin),
    service : MovieService = Depends(_movie_service)
) -> OneMovieRead:
    movie = await service.get_a_movie(movie_id)
    return OneMovieRead.model_validate(movie)


# -- add a movie -- #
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
    result = await service.add_movie(payload, video)
    return AddMovieResponse.model_validate(result)


# -- update a movie -- #
@router.patch(
    "/update_movie/{movie_id}",
    response_model=UpdateMovieResponse,
    status_code=status.HTTP_200_OK,
)
async def update_movie(
    movie_id: uuid.UUID,
    current_admin : User = Depends(require_admin),
    payload : UpdateMovie = Depends(_parse_payload_update_movie),
    video: UploadFile = File(None),
    service : MovieService = Depends(_movie_service)
) -> UpdateMovieResponse:
    
    result = await service.update_movie_content(movie_id,payload,video)
    return UpdateMovieResponse.model_validate(result)


# -- delete a movie -- #
@router.delete(
    "/movies/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def cancel_movie(
    movie_id: uuid.UUID,
    current_admin : User = Depends(require_admin),
    service : MovieService = Depends(_movie_service)
) -> None:
    
    await service.delete_movie(movie_id)
    