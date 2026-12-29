from fastapi import HTTPException,status

from app.modules.register.repository import PendingRepository
from app.modules.users.repository import UserRepository
from app.modules.register.schema import UserRegister,RegisterRead
from app.modules.users.schema import UserRead
from app.core.email import EmailService
from app.core.security import _generate_code,hash_password,create_access_token

_ATTEMPS = 5

class PendingService:
    def __init__(
        self,
        pending_repo:PendingRepository,
        user_repo:UserRepository,
        email_service: EmailService
    ):
        self.pending_repo=pending_repo
        self.user_repo=user_repo
        self.email_service=email_service

    async def generate_code(self) -> str:
        code : str | None = None
        for _ in range(_ATTEMPS):
            candidate = _generate_code()
            if not await self.pending_repo.get_by_code(str(candidate)):
                code = str(candidate)
                break
        if code is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Impossible generate code"
            )
        return code
    
            
    async def register(self,payload:UserRegister) -> RegisterRead|UserRead:
        exist_user = await self.user_repo.get_by_email(str(payload.register_email))
        if exist_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered"
            )

        exist_register = await self.pending_repo.get_by_email(str(payload.register_email))
        if exist_register:
            await self.pending_repo.delete(exist_register)

        _create = await self.pending_repo.create(
            {
               "register_first_name":payload.register_first_name,
               "register_last_name":payload.register_last_name,
               "register_email":payload.register_email,
               "register_password":hash_password(payload.register_password) 
            }
        )

        code_validation = await self.generate_code()
        pending_token = create_access_token(
            str(_create.id),_create.register_email,_create.register_role
        )

        try:
            send = await self.email_service.send_email(code_validation)
        except Exception:
            send = False
        if not send:
            user = await self.user_repo.create(
                {
                    "first_name":_create.register_first_name,
                    "last_name": _create.register_last_name,
                    "email": _create.register_email,
                    "hashed_password": _create.register_password
                }
            )
            await self.pending_repo.create_profile(
                {
                    "user_id": user.id,
                    "profile_full_name": f"{user.first_name} {user.last_name}".strip(),
                }
            )
            await self.pending_repo.delete(_create)
            return user

        return await self.pending_repo.update(
            _create,{
                "register_token":pending_token,
                "register_code":code_validation,
                "is_sent_email": True,
                "is_verified_after_register":True
            }
        )




        

        

        
        