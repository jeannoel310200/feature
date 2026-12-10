from pydantic import BaseModel,EmailStr,Field
from pydantic.config import ConfigDict

from datetime import datetime

class UserRegister(BaseModel):
    register_first_name : str
    register_last_name : str
    register_email : EmailStr
    register_password : str = Field(min_length=6,max_length=20)


class RegisterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    register_first_name : str
    register_last_name : str
    user_id : str
    register_email : str
    is_sent_email : bool
    is_verified_after_register : bool
    created_at : datetime
    updated_at : datetime

