from app.modules.admin.model import Movie
from app.modules.admin.repository import MovieRepository

class UserService:
    def __init__(self,movie_repo : MovieRepository):
        self.movie_repo = movie_repo

    async def get_all_movie(self) -> list[Movie]:
        movie = await self.movie_repo.movie_list()
        return movie