from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.modules.register.model import RegisterPending

class PendingRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_email(self,email:str) -> RegisterPending:
        result = await self.db.execute(
            select(RegisterPending).where(RegisterPending.register_email==email)
        )
        return result.scalar_one_or_none()

    async def delete(self,register:RegisterPending) -> None:
        await self.db.delete(register)
        await self.db.commit()