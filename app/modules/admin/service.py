import uuid
from datetime import datetime,timezone,timedelta

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings
from app.core.storage_file import get_storage
from app.modules.admin.model import Movie
from app.modules.admin.repository import MovieRepository
from app.modules.users.repository import UserRepository
from app.modules.admin.schema import (
    AddMovie,UpdateMovie,DeleteMovieResponse,AllMovieRead
)

_VIDEO_URL_PREFIX = "/api/uploads/video"
_BASE_URL = get_settings().base_url
_VIDEO_TYPES = {
    "mp4": "video/mp4",
    "webm": "video/webm",
    "mov": "video/quicktime",
}
_MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 Mo


def _storage():
    return get_storage()


class MovieService:
    def __init__(self,repo: MovieRepository,user_repo:UserRepository):
        self.repo = repo
        self.user_repo = user_repo

    @staticmethod
    def _looks_like_video(head: bytes) -> bool:
        # mp4/mov : "ftyp" aux octets 4..8 ; webm/mkv : signature EBML
        return head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3"

    async def _save_video(self, video: UploadFile) -> str:
        extension = (video.filename or "").rsplit(".", 1)[-1].lower()
        if extension not in _VIDEO_TYPES:
            raise HTTPException(status_code=400, detail="Unauthorized format")

        content = await video.read()
        if not content:
            raise HTTPException(status_code=400, detail="Empty video")
        if len(content) > _MAX_VIDEO_SIZE:
            raise HTTPException(status_code=413, detail="Video too large")
        if not self._looks_like_video(content[:16]):
            raise HTTPException(status_code=400, detail="Invalid video file")

        file_name = f"{uuid.uuid4()}.{extension}"
        storage_key = f"uploads/video/{file_name}"

        await _storage().save_bytes(storage_key, content, _VIDEO_TYPES[extension])

        return f"{_BASE_URL}{_VIDEO_URL_PREFIX}/{file_name}"

    async def add_movie(
        self,
        current_admin:uuid.UUID,
        payload: AddMovie,
        video: UploadFile
    ) -> Movie|None:

        admin = await self.user_repo.get_by_id(str(current_admin))
        if not admin or admin.role.value!="admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        if payload.seance1 >= payload.seance2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session 2 must be after session 1.",
            )
        now = datetime.now(timezone.utc)
        if payload.seance1 <= now + timedelta(hours=72):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session 1 must be scheduled at least 72 hours in advance."
            )

        if payload.seance2 - payload.seance1 < timedelta(hours=3):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The interval between sessions must not exceed 3 hours."
            )

        video_url = await self._save_video(video)

        return await self.repo.create(
            {
                "title": payload.title,
                "video": video_url,
                "seance1_at": payload.seance1,
                "seance2_at": payload.seance2,
            }
        )


    async def update_movie_content(
        self,
        movie_id:uuid.UUID,
        current_admin:uuid.UUID,
        payload:UpdateMovie|None,
        video : UploadFile | None
    ) -> Movie|None:

        admin = await self.user_repo.get_by_id(str(current_admin))
        if not admin or admin.role.value!="admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        get_movie = await self.repo.get_by_id(str(movie_id))
        if not get_movie:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Movie not Found"
            )

        now = datetime.now(timezone.utc)
        if get_movie.seance1_at - now <= timedelta(hours=48):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can't change movie title."
            )

        update_data = payload.model_dump(exclude_unset=True)

        if "seance1" in update_data:
            update_data["seance1_at"] = update_data.pop("seance1")

        if "seance2" in update_data:
            update_data["seance2_at"] = update_data.pop("seance2")

        if video is not None:
            update_data["video"] = await self._save_video(video)

        update_data["updated_at"] = now

        movie = await self.repo.update(get_movie, update_data)

        return movie


    async def cancel(
        self,
        movie_id:uuid.UUID,
        current_admin:uuid.UUID,
    ) -> DeleteMovieResponse|None:

        admin = await self.user_repo.get_by_id(str(current_admin))
        if not admin or admin.role.value!="admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        get_movie = await self.repo.get_by_id(movie_id)
        if not get_movie:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Movie not Found"
            )
        
        await self.repo.delete(get_movie)
        return DeleteMovieResponse(deleted=True)


    async def get_all_movie(self,current_admin: uuid.UUID) -> list[AllMovieRead]:
        admin = await self.user_repo.get_by_id(str(current_admin))
        if not admin or admin.role.value!="admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        movies = await self.repo.movie_list(current_admin)
        return [AllMovieRead.model_validate(n) for n in movies]

        
    