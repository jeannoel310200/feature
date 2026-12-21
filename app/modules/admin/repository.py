from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.modules.admin.model import Movie

class MovieRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_id(self,movie_title_id:str) -> Movie|None:
        result = await self.db.execute(
            select(Movie).where(Movie.id==movie_title_id)
        )
        return result.scalar_one_or_none()

    async def create(self,data:dict) -> Movie:
        movie=Movie(**data)
        self.db.add(movie)
        await self.db.commit()
        await self.db.refresh(movie)
        return movie

    async def update(self,movie:Movie,data:dict) -> Movie:
        for keys,values in data.items():
            setattr(movie,keys,values)
        await self.db.commit()
        await self.db.refresh(movie)
        return movie

    async def delete(self,register:Movie) -> None:
        await self.db.delete(register)
        await self.db.commit()