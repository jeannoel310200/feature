from datetime import date

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status,Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.bonus.repository import BonusRepository
from app.modules.users.schema import UserRead,ValidateCode
from app.modules.bonus.service import BonusService
from app.modules.profile.repository import ProfileRepository
from app.modules.notification.service import NotificationService
from app.modules.users.pending_repository import PendingRegistrationRepository
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService
from app.modules.notification.repository import NotificationRepository
from app.modules.profile.schema import (
    UpdateProfile,UpdateProfileResponse,UpdateUserMail
)
from app.modules.profile.service import ProfileService
from app.modules.users.model import User
from app.modules.wallet.repository import WalletRepository
from app.modules.wallet.service import WalletService
from app.shared.dependencies.auth import get_current_user

router = APIRouter(prefix="/profiles", tags=["profiles"])


def _profile_service(db: AsyncSession = Depends(get_db)) -> ProfileService:
    user_service = UserService(
        repo=user_repo,
        bonus_service=bonus_service,
        notif_service=notif_service,
        wallet_service=WalletService(repo=wallet_repo),
        pending_repo=PendingRegistrationRepository(db),
    )

    return ProfileService(
        repo=ProfileRepository(db),user_service=user_service,
        user_repo=user_repo,bonus=bonus_service
    )


@router.patch(
    "/update_profile",
    response_model=UpdateProfileResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def update_profile(
    request : Request,
    payload : UpdateProfile,
    picture: UploadFile | None = File(None),
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(_profile_service),
):

    return await service.update_profile(
        current_user=current_user,
        payload=payload,
        picture=picture,
    )


@router.delete(
    "/delete_picture",
    response_model=UpdateProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="delete profile picture",
)
async def delete_profile_picture(
    response: Response,
    current_user: User = Depends(get_current_user),
    service: ProfileService = Depends(_profile_service),
):
    return await service.delete_profile_picture(current_user)
