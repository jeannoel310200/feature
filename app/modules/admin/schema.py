from pydantic import BaseModel
from datetime import datetime

class AddMovie(BaseModel):
    title : str
    seance1 : datetime
    seance2 : datetime