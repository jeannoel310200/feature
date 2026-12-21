from datetime import datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator

TZ = ZoneInfo("Indian/Antananarivo")
DATE_FORMAT = "%d/%m/%Y %H:%M:%S"


class AddMovie(BaseModel):
    title: str
    seance1: datetime = Field(examples=["20/12/2026 22:55:00"])
    seance2: datetime = Field(examples=["20/12/2026 23:55:00"])

    @field_validator("seance1", "seance2", mode="before")
    @classmethod
    def parse_datetime(cls, value):
        if isinstance(value, str):
            try:
                # strptime renvoie un datetime naïf : on lui attache le fuseau de Madagascar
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


class MovieTitle(BaseModel):
    title : str


class MovieTitleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title : str
    updated_at : datetime