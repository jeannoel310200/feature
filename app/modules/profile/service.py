import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, UploadFile, status

from app.modules.profile.model import Profile
from app.modules.profile.repository import ProfileRepository
from app.modules.profile.schema import UpdateProfile
from app.modules.users.model import User
from app.modules.users.repository import UserRepository
from app.modules.register.repository import PendingRepository
from app.modules.exception.service import HTTPExceptionError
from app.modules.storage_service.service import StorageService
from app.core.storage_file import get_storage


_NAME_CHANGE_COOLDOWN_DAYS = 60

_AVATAR_URL_PREFIX = "/uploads/picture"

exception = HTTPExceptionError()

def _storage():
    return get_storage()


class ProfileService:
    def __init__(
        self,
        repo: ProfileRepository,
        user_repo:UserRepository,
        pending_repo : PendingRepository,
        picture_service : StorageService
    ):
        self.repo = repo 
        self.user_repo = user_repo
        self.pending_repo = pending_repo
        self.picture_service = picture_service


    async def _get_or_create_profile(self, user: User) -> Profile:
        profile = await self.repo.get_by_id(user.id)
        if profile is None:
            profile = await self.pending_repo.create_profile(
                {
                    "user_id": user.id,
                    "profile_full_name": f"{user.first_name} {user.last_name}".strip(),
                }
            )
        return profile
    

    @staticmethod
    def _is_self_hosted_avatar(url: str | None) -> bool:
        return bool(url) and (_AVATAR_URL_PREFIX in url or "uploads/picture" in url)

    async def _sync_user_avatar(self, user_id, url: str | None) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            return
        
        if url is None and not self._is_self_hosted_avatar(user.avatar_url):
            return
        await self.user_repo.update(user, {"avatar_url": url})

    async def _delete_picture(self, video_url: str) -> None:
        file_name = video_url.rsplit("/", 1)[-1]
        storage_key = f"uploads/picture/{file_name}"
        await _storage().delete(storage_key)
    
    async def update_first_name(self,profile: Profile, first_name: str) -> Profile:
        update_date = await self.repo.get_first_name_date(str(profile.user_id))
        now = datetime.now(UTC)

        if update_date is not None:
            if update_date.tzinfo is None:
                update_date = update_date.replace(tzinfo=UTC)
            diff = now - update_date
            if diff.days < _NAME_CHANGE_COOLDOWN_DAYS:
                raise exception.build(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"You can edit your first name in {_NAME_CHANGE_COOLDOWN_DAYS - diff.days} days",                   
                )
        
        user = await self.user_repo.get_by_id(profile.user_id)
        if user:
            await self.user_repo.update(user, {"first_name": first_name})
        await self.repo.update(
            profile, {
                "updated_first_name_date": now,
                "profile_first_name": first_name
            }
        )


    async def update_last_name(self,profile: Profile, last_name: str) -> Profile:
        update_date = await self.repo.get_last_name_date(str(profile.user_id))
        now = datetime.now(UTC)

        if update_date is not None:
            if update_date.tzinfo is None:
                update_date = update_date.replace(tzinfo=UTC)
            diff = now - update_date
            if diff.days < _NAME_CHANGE_COOLDOWN_DAYS:
                raise exception.build(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"You can edit your last name in {_NAME_CHANGE_COOLDOWN_DAYS - diff.days} days",
                )
                    
        
        user = await self.user_repo.get_by_id(profile.user_id)
        if user:
            await self.user_repo.update(user, {"last_name": last_name})
        await self.repo.update(
            profile, {
                "updated_last_name_date": now,
                "profile_last_name": last_name
            }
        )

    async def update_profile_picture(self, profile:Profile, picture: UploadFile) -> str:
        if picture is not None:
            old_picture_url = profile.profile_picture
            new_picture_url = await self.picture_service._save_picture(picture)
        
            new_picture = await self.repo.update(
                profile,{
                    "profile_picture":new_picture_url
                }
            )

        if picture is not None:
            await self._delete_picture(old_picture_url)            
        await self._sync_user_avatar(profile.user_id,new_picture_url)
        return new_picture
    
        
    async def update_profile(
        self,
        current_user: User,
        payload: UpdateProfile,
        picture: UploadFile | None,
    ) -> Profile:
        profile = await self._get_or_create_profile(current_user)
    
        if payload.first_name is not None:
            await self.update_first_name(profile, payload.first_name)
    
        if payload.last_name is not None:
            await self.update_last_name(profile, payload.last_name)
    
        if picture is not None:
            await self.update_profile_picture(profile, picture)
    
        profile = await self.repo.get_by_id(profile.user_id)
        return profile


    async def delete_picture_service(
        self,
        current_user: User
    ) -> None:    
        profile = await self.repo.get_by_id(current_user.id)
        if profile:
            await self.repo.update(profile, {"profile_picture": None})
            await self._sync_user_avatar(profile.user_id, None)
            await self._delete_picture(profile.profile_picture)
        return None
