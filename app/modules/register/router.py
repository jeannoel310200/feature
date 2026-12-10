from fastapi import APIRouter,status

router = APIRouter(prefix='/register', tags=['/register'])

@router.post(
    "/user_register",
    status_code=status.HTTP_201_CREATED,
    response_model="",
    summary="User register"    
)
async def register():
    pass