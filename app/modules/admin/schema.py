from pydantic import BaseModel,ConfigDict
from datetime import datetime

class AddMovie(BaseModel):
    title : str
    seance1 : datetime
    seance2 : datetime


class AddMovieResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title : str
    seance1_at : datetime
    seance2_at : datetime
    created_at : datetime
