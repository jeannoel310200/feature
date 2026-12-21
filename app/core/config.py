from pydantic import Field,field_validator
from pydantic_settings import BaseSettings,SettingsConfigDict

import os
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=os.getenv("ENV",".env"),extra="ignore")

    database_url : str = Field(...,alias="DATABASE_URL")
    base_url : str = Field(...,alias="BASE_URL")
    auto_create_tables : bool = Field(...,alias="AUTO_CREATE_TABLES")
    app_name : str = Field(...,alias="APP_NAME")
    app_prefix : str = Field(...,alias="APP_PREFIX")
    environment : str = Field(...,alias="ENVIRONMENT")

    expire_access_token : int = Field(...,alias="EXPIRE_ACCESS_TOKEN")
    refresh_token_expire_days : int = Field(...,alias="REFRESH_TOKEN_EXPIRE_DAYS")
    jwt_algorithm : str = Field(...,alias="ALGORITHM")
    jwt_secret_key : str = Field(...,alias="SECRET_KEY")

    admin_email : str = Field(...,alias="ADMIN_EMAIL")
    admin_password : str = Field(...,alias="ADMIN_PASSWORD")

    @field_validator("*", mode="before")
    @classmethod
    def empty_string_to_none(cls, value):
        if value == "":
            return None
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()