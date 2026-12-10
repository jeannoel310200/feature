from fastapi import APIRouter,status,Request,Depends


from app.modules.register.schema import RegisterRead,UserRegister
from app.modules.users.schema import UserRead
from app.modules.register.service import PendingService

router = APIRouter(prefix='/register', tags=["register"])

def get_pending_service() -> PendingService:
    return PendingService()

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
    pass