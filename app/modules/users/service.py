import uuid
from app.modules.admin.model import Movie
from app.modules.admin.repository import MovieRepository
from app.modules.admin.service import MovieService

class UserService:
    def __init__(self,movie_repo : MovieRepository,movie_service:MovieService):
        self.movie_repo = movie_repo
        self.movie_service = movie_service

    async def get_all_movie(self) -> list[Movie]:
        movie = await self.movie_repo.movie_list()
        return movie

    async def get_a_movie(self,movie_id:uuid.UUID,) -> Movie|None:
        await self.movie_service._get_movie_or_404(movie_id)
        movie = await self.movie_repo.movie(str(movie))
        return movie 