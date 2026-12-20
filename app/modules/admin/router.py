from fastapi import APIRouter,Depends,status,UploadFile,File

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db

from app.modules.admin.schema import AddMovie,AddMovieResponse
from app.shared.dependencies.auth import require_admin
from app.modules.users.model import User
from app.modules.admin.service import MovieService
from app.modules.users.repository import UserRepository
from app.modules.admin.repository import MovieRepository

router=APIRouter(prefix="/admin",tags=["admin"])

def _movie_service(db: AsyncSession = Depends(get_db)) -> MovieService:
    return MovieService(
        UserRepository(db),
        MovieRepository(db)
    )

@router.post(
    "/admin/add_movie", 
    response_model=AddMovieResponse, 
    status_code=status.HTTP_201_CREATED)
async def admin_create_daily_question(
    payload: AddMovie,
    current_admin: User = Depends(require_admin),
    video: UploadFile = File(...),
    service: MovieService = Depends(_movie_service)
) -> AddMovieResponse:
    
    result = await service.add_movie(current_admin,payload,video)
    return AddMovieResponse.model_validate(result)

