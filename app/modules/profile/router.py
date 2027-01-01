from fastapi import APIRouter, Depends, File, UploadFile, status,Request
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from app.db.session import get_db
from app.modules.profile.repository import ProfileRepository
from app.modules.users.repository import UserRepository
from app.modules.register.repository import PendingRepository
from app.modules.storage_service.service import StorageService

from app.modules.profile.service import ProfileService
from app.modules.users.model import User
from app.modules.profile.schema import UpdateProfile,UpdateProfileResponse
from app.shared.dependencies.auth import get_current_user

router = APIRouter(prefix="/profiles", tags=["profiles"])


def _profile_service(db: AsyncSession = Depends(get_db)) -> ProfileService:
    return ProfileService(
        repo=ProfileRepository(db),user_repo=UserRepository(db),
        pending_repo=PendingRepository(db),
        picture_service=StorageService()
    )


@router.patch(
    "/update_profile",
    response_model=UpdateProfileResponse,
    status_code=status.HTTP_200_OK,
)
async def update_profile(
    request : Request,
    payload : UpdateProfile,
    picture: UploadFile | None = File(None),
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(_profile_service),
) -> UpdateProfileResponse:

    result= service.update_profile(
        current_user=current_user,
        payload=payload,
        picture=picture,
    )
    return UpdateProfileResponse.model_validate(result)


@router.delete(
    "/delete_picture",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_picture_profile(
    current_user : User = Depends(get_current_user),
    service : ProfileService = Depends(_profile_service)
) -> None:
    
    return await service.delete_picture_service(current_user)

