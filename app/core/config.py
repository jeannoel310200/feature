from pydantic import Field
from pydantic_settings import BaseSettings,SettingsConfigDict

import os
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=os.getenv("ENV",".env"),extra="ignore")

    database_url : str = Field(...,alias="DATABASE_URL")
    app_name : str = Field(...,alias="APP_NAME")
    app_prefix : str = Field(...,alias="APP_PREFIX")

@lru_cache
def get_settings() -> Settings:
    return Settings()