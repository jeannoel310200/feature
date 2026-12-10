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
        exist_email = self.user_repo.