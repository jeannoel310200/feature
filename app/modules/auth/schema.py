from pydantic import BaseModel, Field,EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class RefreshRequest(BaseModel):
    refreshToken: str


class LogoutRequest(BaseModel):
    refreshToken: str
    

class AuthTokens(BaseModel):
    accessToken: str
    refreshToken: str

    model_config = {
        "json_schema_extra": {"example": {"accessToken": "jwt", "refreshToken": "jwt"}}
    }


class LogoutResponse(BaseModel):
    success: bool = True