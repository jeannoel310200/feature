from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from app.modules.users.model import User
from app.modules.profile.model import Profile

class UserRepository:
    def __init__(self,db:AsyncSession):
        self.db=db

    async def get_by_email(self,email:str) -> User:
        result = await self.db.execute(
            select(User).where(User.email==email)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: str | uuid.UUID) -> User | None:
        normalized = user_id if isinstance(user_id, uuid.UUID) else uuid.UUID(str(user_id))
        query = select(User).where(User.id == normalized)
        result = await self.db.execute(query)
        user = result.scalar_one_or_none()
        return user

    async def create(self,data:dict) -> User:
        user=User(**data)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

