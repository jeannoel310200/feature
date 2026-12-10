from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from uuid import u

from app.modules.register.model import RegisterPending

class PendingRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_email(self,email:str) -> RegisterPending:
        result = await self.db.execute(
            select(RegisterPending).where(RegisterPending.register_email==email)
        )
        return result.scalar_one_or_none()

    async def create(self,data:dict) -> RegisterPending:
        pending=RegisterPending(**data)
        self.db.add(pending)
        await self.db.commit()
        await self.db.refresh(pending)
        return pending

    async def update(self,pending_user:RegisterPending,data:dict) -> RegisterPending:
        for keys,values in data.items():
            setattr(pending_user,keys,values)
        await self.db.commit()
        await self.db.refresh(pending_user)
        return pending_user

    async def get_by_code(self,code:str) -> RegisterPending:
        result = await self.db.execute(
            select(RegisterPending).where(RegisterPending.register_code==code)
        )
        return result.scalar_one_or_none()

    async def delete(self,register:RegisterPending) -> None:
        await self.db.delete(register)
        await self.db.commit()