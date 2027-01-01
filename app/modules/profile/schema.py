from pydantic import Field
from pydantic import BaseModel


class UpdateProfile(BaseModel):
    first_name: str | None = Field(None,min_length=4,max_length=10)
    last_name: str | None = Field(None,min_length=4,max_length=10)


class UpdateProfileResponse(BaseModel):
    model_config = {"from_attributes":True}
    first_name : str|None
    last_name : str|None
    profile_pictures : str|None


    
