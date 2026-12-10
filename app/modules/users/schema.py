from pydantic import BaseModel
from pydantic.config import ConfigDict

from datetime import datetime

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    first_name : str
    last_name : str
    user_id : str
    email : str
    created_at : datetime
    updated_at : datetime