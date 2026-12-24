import uuid
from datetime import datetime,timezone,timedelta

from fastapi import HTTPException, UploadFile, status

from app.core.storage_file import get_storage
from app.modules.admin.model import Movie
from app.modules.admin.repository import MovieRepository
from app.modules.admin.schema import AddMovie,UpdateMovie
from app.modules.admin.video_storage_service import VideoStorageService

from app.modules.exception.service import HTTPExceptionError

error = HTTPExceptionError()

def _storage():
    return get_storage()


class MovieService:
    def __init__(
        self,repo: MovieRepository,
        video_service : VideoStorageService
    ):
        self.repo = repo
        self.video_service = video_service
    

    async def _validate_sessions(
        self,
        seance1: datetime,
        seance2: datetime
    ) -> None:

        if seance1 >= seance2:
            raise error.build(
                status=status.HTTP_400_BAD_REQUEST,
                message="Session 2 must be after session 1."
            )

        now = datetime.now(timezone.utc)

        if seance1 <= now + timedelta(hours=72):
            raise error.build(
                status_code=status.HTTP_400_BAD_REQUEST,
                message="Session 1 must be scheduled at least 72 hours in advance."
            )

        if seance2 - seance1 < timedelta(hours=3):
            raise error.build(
                status.HTTP_400_BAD_REQUEST,
                "The interval between sessions must be at least 3 hours."
            )

    async def _get_movie_or_404(self, movie_id: uuid.UUID) -> Movie:
        movie = await self.repo.get_by_id(movie_id)
        if not movie:
            raise error.build(
                status_code=status.HTTP_404_NOT_FOUND,
                message="Movie not found"
            )
        return movie

    async def _delete_video(self, video_url: str) -> None:
        file_name = video_url.rsplit("/", 1)[-1]
        storage_key = f"uploads/video/{file_name}"
        await _storage().delete(storage_key)


    # --- CRUD MOVIE --- #

    async def get_all_movie(self) -> list[Movie]:
        movie = await self.repo.movie_list()
        return movie

    async def get_a_movie(self,movie_id:uuid.UUID,) -> Movie|None:
        await self._get_movie_or_404(movie_id)
        movie = await self.repo.movie(str(movie))
        return movie    

    async def add_movie(
        self,
        payload: AddMovie,
        video: UploadFile
    ) -> Movie|None:

        await self._validate_sessions(payload.seance1,payload.seance2)

        video_url = await self.video_service._save_video(video)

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
            raise error.build(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can't modify movie less than 48 hours before session."
            )
        
        update_data = payload.model_dump(exclude_unset=True) if payload else {}

        seance1 = update_data.get("seance1", movie.seance1_at)
        seance2 = update_data.get("seance2", movie.seance2_at)

        if "seance1" in update_data or "seance2" in update_data:
            await self._validate_sessions(seance1, seance2)

        if "seance1" in update_data:
            update_data["seance1_at"] = update_data.pop("seance1")

        if "seance2" in update_data:
            update_data["seance2_at"] = update_data.pop("seance2")

        if video is not None:
            old_video_url = movie.video
            new_video_url = await self.video_service._save_video(video)
            update_data["video"] = new_video_url

        update_data["updated_at"] = now
        new_movie = await self.repo.update(movie, update_data)
        
        if video is not None:
            await self._delete_video(old_video_url)
        return new_movie


    async def delete_movie(
        self,
        movie_id:uuid.UUID,
    ) -> None:
        
        movie = await self._get_movie_or_404(movie_id)
        now = datetime.now(timezone.utc)

        if movie.seance1_at - now <= timedelta(hours=48):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can't delete movie less than 48 hours before session."
            )
        await self.repo.delete(movie)
        await self._delete_video(movie.video)

    
            

        
    