import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, UploadFile, status

from app.modules.admin.schema import AddMovie
from app.modules.admin.model import Movie

from app.core.config import get_settings
from app.core.security import create_access_token
from app.core.storage_file import get_storage

from app.modules.users.model import User
from app.modules.users.repository import UserRepository

_AVATAR_URL_PREFIX = "/api/uploads/avatar"
_BASE_URL = get_settings().base_url


def _storage():
    return get_storage()


class MovieService:
    def __init__(
        self,
        user_repo:UserRepository,
    ):
        self.user_repo = user_repo


    @staticmethod
    def _looks_like_video(head: bytes) -> bool:
        # mp4/mov : "ftyp" aux octets 4..8 ; webm/mkv : signature EBML
        return head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3"

    async def _video(self, movie:Movie , video: UploadFile):
        _VIDEO_TYPES = {
            "mp4": "video/mp4",
            "webm": "video/webm",
            "mov": "video/quicktime",
        }
        _MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 Mo
        extension = (video.filename or "").rsplit(".", 1)[-1].lower()
        if extension not in _VIDEO_TYPES:
            raise HTTPException(status_code=400, detail="Unauthorized format")

        if video.size is None or video.size > _MAX_VIDEO_SIZE:
            raise HTTPException(status_code=413, detail="Video too large")

        head = await video.read(16)
        await video.seek(0)
        if not self._looks_like_video(head):
            raise HTTPException(status_code=400, detail="Invalid video file")

        file_name = f"{uuid.uuid4()}.{extension}"
        storage_key = f"uploads/video/{movie.id}/{file_name}"

        await storage.save_stream(storage_key, video.file, _VIDEO_TYPES[extension])

        url = f"{_BASE_URL}{_VIDEO_URL_PREFIX}/{profile.user_id}/{file_name}"
        return await self.repo.update(profile, {"profile_video": url})

    async def add_movie(
        self,
        current_admin: User,
        payload: AddMovie,
        video: UploadFile | None,
    ):

        if payload.title is not None:
            await self.add_title(current_admin, payload.title)

        if payload.last_name is not None:
            await self.update_last_name(current_user, profile, payload.last_name)

        if picture is not None:
            await self.update_profile_picture(profile, picture)

        profile = await self.repo.get_by_id(profile.user_id)
        return await self._to_response(current_user.id, profile)

    async def _to_response(self, user_id, profile: Profile | None) -> UpdateProfileResponse:
        user = await self.user_repo.get_by_id(user_id)
        return UpdateProfileResponse(
            first_name=user.first_name if user else None,
            last_name=user.last_name if user else None,
            profile_pictures=profile.profile_pictures if profile else None,
        )

    # first_name et last_name sont éditables (et soumis au cooldown de
    # NAME_CHANGE_COOLDOWN) indépendamment l'un de l'autre : d'où les deux
    # méthodes quasi identiques ci-dessous plutôt qu'une seule sur full_name.
    async def add_title(self, current_admin: User, profile: Profile, first_name: str) -> None:
        if not await self.user_repo.get_by_id(current_admin.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required",
            )

        await self.user_repo.update(user, {"first_name": first_name})
        
    