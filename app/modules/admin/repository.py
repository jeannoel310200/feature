from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.modules.admin.model import Movie
from app.modules.users.model import User

class MovieRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_id(self,user_id:str) -> User|None:
        result = await self.db.execute(
            select(User).where(User.id==user_id)
        )
        return result.scalar_one_or_none()

    async def create(self,data:dict) -> Movie:
        pending=Movie(**data)
        self.db.add(pending)
        await self.db.commit()
        await self.db.refresh(pending)
        return pending

    async def update(self,pending_user:Movie,data:dict) -> Movie:
        for keys,values in data.items():
            setattr(pending_user,keys,values)
        await self.db.commit()
        await self.db.refresh(pending_user)
        return pending_user

    async def delete(self,register:Movie) -> None:
        await self.db.delete(register)
        await self.db.commit()