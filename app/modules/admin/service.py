import uuid
from datetime import datetime,timezone,timedelta

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings
from app.core.storage_file import get_storage
from app.modules.admin.model import Movie
from app.modules.admin.repository import MovieRepository
from app.modules.users.repository import UserRepository
from app.modules.admin.schema import AddMovie,UpdateMovie,DeleteMovieResponse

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


    def _validate_sessions(
        self,
        seance1: datetime,
        seance2: datetime
    ) -> None:

        if seance1 >= seance2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session 2 must be after session 1.",
            )

        now = datetime.now(timezone.utc)

        if seance1 <= now + timedelta(hours=72):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session 1 must be scheduled at least 72 hours in advance."
            )

        if seance2 - seance1 < timedelta(hours=3):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The interval between sessions must not exceed 3 hours."
            )

    async def _get_movie_or_404(self, movie_id: uuid.UUID) -> Movie:
        movie = await self.repo.get_by_id(movie_id)

        if not movie:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Movie not found"
            )

        return movie

    async def _delete_video(self, video_url: str) -> None:
        file_name = video_url.rsplit("/", 1)[-1]
        storage_key = f"uploads/video/{file_name}"
        await _storage().delete(storage_key)
        

    async def add_movie(
        self,
        payload: AddMovie,
        video: UploadFile
    ) -> Movie|None:

        self._validate_sessions(payload.seance1,payload.seance2)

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
        payload:UpdateMovie|None,
        video : UploadFile | None
    ) -> Movie|None:
        
        movie = await self._get_movie_or_404(str(movie_id))

        now = datetime.now(timezone.utc)
        if movie.seance1_at - now <= timedelta(hours=48):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can't change movie title."
            )

        update_data = payload.model_dump(exclude_unset=True) if payload else {}

        seance1 = update_data.get("seance1", movie.seance1_at)
        seance2 = update_data.get("seance2", movie.seance2_at)

        if "seance1" in update_data or "seance2" in update_data:
            self._validate_sessions(seance1, seance2)

        if "seance1" in update_data:
            update_data["seance1_at"] = update_data.pop("seance1")

        if "seance2" in update_data:
            update_data["seance2_at"] = update_data.pop("seance2")

        if video is not None:
            old_video_url = movie.video
            new_video_url = await self._save_video(video)
            update_data["video"] = new_video_url

            update_data["updated_at"] = now
            movie = await self.repo.update(movie, update_data)
            await self._delete_video(old_video_url)
            return movie


    async def cancel(
        self,
        movie_id:uuid.UUID,
    ) -> DeleteMovieResponse|None:
        
        movie = await self._get_movie_or_404(movie_id)
        now = datetime.now(timezone.utc)

        if movie.seance1_at - now <= timedelta(hours=48):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can't delete movie less than 48 hours before session."
            )
        await self.repo.delete(movie)
        await self._delete_video(movie.video)
        return DeleteMovieResponse(deleted=True)
            

        
    