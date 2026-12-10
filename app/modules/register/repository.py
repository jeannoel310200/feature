from sqlalchemy.ext.asyncio import AsyncSession

class PendingRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_email(email:str):
        pass