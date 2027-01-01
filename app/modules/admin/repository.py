from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

import uuid

from app.modules.admin.model import Movie

class MovieRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_id(self,movie_id:str) -> Movie|None:
        result = await self.db.execute(
            select(Movie).where(Movie.id==movie_id)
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

    async def delete(self,movie:Movie) -> None:
        await self.db.delete(movie)
        await self.db.commit()

    async def movie_list(
        self,
        limit : int = 10,
        offset : int = 0
    ) -> list[Movie]:
        result = await self.db.execute(
            select(Movie)
            .order_by(Movie.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def movie(self,movie:str) -> Movie|None:
        result = await self.db.execute(
            select(Movie)
            .where(Movie.id==movie)
        )
        return result.scalar_one()