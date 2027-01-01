from fastapi import APIRouter,status,Depends
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from app.shared.dependencies.auth import get_current_user
from app.modules.admin.schema import MovieRead,OneMovieRead
from app.modules.users.service import UserService
from app.db.session import get_db
from app.modules.users.model import User
from app.modules.admin.repository import MovieRepository


router = APIRouter(prefix="/users", tags=["users"])

def _get_user_service(db:AsyncSession=Depends(get_db)) -> UserService:
    UserService(MovieRepository(db))


@router.get(
   "/movies",
   response_model=list[MovieRead],
   status_code=status.HTTP_200_OK 
)
async def get_list_movie(
    current_current: User = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> list[MovieRead]:
    movies = await service.get_all_movie()
    return [
        MovieRead.model_validate(movie) for movie in movies
    ]


@router.get(
    "/movie/{movie_id}",
    status_code=status.HTTP_200_OK,
    response_model=OneMovieRead   
)
async def get_a_movie(
    movie_id: uuid.UUID,
    current_user : User = Depends(get_current_user),
    service : UserService = Depends(_get_user_service)
) -> OneMovieRead:
    movie = await service.get_a_movie(movie_id)
    return OneMovieRead.model_validate(movie)


@router.get(
    "/movie/{movie_id}",
    status_code=status.HTTP_200_OK,
    response_model=OneMovieRead   
)
async def get_a_movie(
    movie_id: uuid.UUID,
    current_user : User = Depends(get_current_user),
    service : UserService = Depends(_get_user_service)
) -> OneMovieRead:
    movie = await service.get_a_movie(movie_id)
    return OneMovieRead.model_validate(movie)
