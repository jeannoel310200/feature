from fastapi import HTTPException,status

from app.modules.register.repository import PendingRepository
from app.modules.users.repository import UserRepository
from app.modules.register.schema import UserRegister

class PendingService:
    def __init__(
        self,
        pending_repo:PendingRepository,
        user_repo:UserRepository
    ):
        self.pending_repo=pending_repo
        self.user_repo=user_repo


    async def register(self,payload:UserRegister):
        exist_user = self.user_repo.get_by_email(str(payload.register_email))
        if exist_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,detail="Email is already registered"
            )

        exist_register = self.pending_repo.get_by_email(str(payload.register_email))
        if exist_register:
            await self.pending_repo.delete(exist_register)
        