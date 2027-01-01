from datetime import datetime
from zoneinfo import ZoneInfo
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

TZ = ZoneInfo("Indian/Antananarivo")
DATE_FORMAT = "%d/%m/%Y %H:%M:%S"


class AddMovie(BaseModel):
    title: str
    seance1: datetime = Field(examples=["20/12/2026 09:00:00"])
    seance2: datetime = Field(examples=["20/12/2026 14:00:00"])

    @field_validator("seance1", "seance2", mode="before")
    @classmethod
    def parse_datetime(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, DATE_FORMAT).replace(tzinfo=TZ)
            except ValueError:
                raise ValueError("Format attendu : JJ/MM/AAAA HH:MM:SS")
        return value


class AddMovieResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    video : str
    seance1_at: datetime
    seance2_at: datetime
    created_at: datetime


class UpdateMovie(BaseModel):
    title : str | None = None
    seance1: datetime | None = Field(default=None,examples=["20/12/2026 09:00:00"])
    seance2: datetime | None = Field(default=None,examples=["20/12/2026 14:00:00"])
    
    @field_validator("seance1", "seance2", mode="before")
    @classmethod
    def parse_datetime(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, DATE_FORMAT).replace(tzinfo=TZ)
            except ValueError:
                raise ValueError("Format attendu : JJ/MM/AAAA HH:MM:SS")
        return value
    

class UpdateMovieResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    video : str
    seance1_at: datetime
    seance2_at: datetime
    created_at: datetime

class MovieRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : uuid.UUID
    title: str
    video : str
    seance1_at: datetime
    seance1_is_finished : bool
    seance2_at: datetime
    seance2_is_finished : bool
    created_at: datetime


class OneMovieRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : uuid.UUID
    title: str
    video : str
    seance1_at: datetime
    seance1_is_finished : bool
    seance2_at: datetime
    seance2_is_finished : bool
    created_at: datetime