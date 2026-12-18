from fastapi import APIRouter,status,Request,Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.register.schema import RegisterRead,UserRegister
from app.modules.users.schema import UserRead
from app.modules.register.service import PendingService
from app.modules.register.repository import PendingRepository
from app.modules.register.model import RegisterPending
from app.modules.users.repository import UserRepository
from app.core.email import EmailService
from app.db.session import get_db

router = APIRouter(prefix='/register', tags=["register"])

def get_pending_service(db:AsyncSession = Depends(get_db)) -> PendingService:
    return PendingService(
        PendingRepository(db),
        UserRepository(db),
        EmailService
    )

@router.post(
    "/user_register",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterRead|UserRead,
    summary="User register"    
)
async def register(
    request:Request,
    payload : UserRegister,
    service : PendingService = Depends(get_pending_service)
):
    result = await service.register(payload)
    if isinstance(result,RegisterPending):
        return RegisterRead.model_validate(result)
    return UserRead.model_validate(result)