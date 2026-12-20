import uuid
from fastapi import HTTPException, UploadFile, status

from app.modules.admin.schema import AddMovie
from app.modules.admin.model import Movie

from app.core.config import get_settings
from app.core.storage_file import get_storage

from app.modules.users.model import User
from app.modules.users.repository import UserRepository
from app.modules.admin.repository import MovieRepository

_VIDEO_URL_PREFIX = "/api/uploads/avatar"
_BASE_URL = get_settings().base_url


def _storage():
    return get_storage()

class MovieService:
    def __init__(
        self,
        user_repo:UserRepository,
        repo : MovieRepository
    ):
        self.user_repo = user_repo
        self.repo = repo


    @staticmethod
    def _looks_like_video(head: bytes) -> bool:
        # mp4/mov : "ftyp" aux octets 4..8 ; webm/mkv : signature EBML
        return head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3"

    async def _video(self, video: UploadFile):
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
        storage_key = f"uploads/video/{file_name}"
        storage=_storage

        await storage.save_bytes(storage_key, video.file, _VIDEO_TYPES[extension])

        url = f"{_BASE_URL}{_VIDEO_URL_PREFIX}/{file_name}"
        return url

    async def add_movie(
        self,
        current_admin: User,
        payload: AddMovie,
        video: UploadFile | None,
    ) -> Movie|None:
        seance1 = payload.seance1
        seance2 = payload.seance2

        admin = await self.repo.get_by_id(str(current_admin.id))

        if ((seance1 == seance2) or (seance1 > seance2)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session 1 and session 2 cannot have the same date and time."
            )

        admin = await self.repo.get_by_id(str(current_admin.id))
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )

        video = await self._video
        print(video)

        return await self.repo.create(
            {
                "title":payload.title,
                "video": video,
                "seance1_at":seance1,
                "seance2_at":seance2

            }
        )
        

    
    