import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    DATABASE_URL: str = Field(default="sqlite:///./doctor_ai.db")
    SECRET_KEY: str = Field(default="87a718c06774fb9ea0617300c8e03bd1d34c06d4e5b3f1ba5cf71ee1b2d7de62")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440)
    GEMINI_API_KEY: str = Field(default="")
    PORT: int = Field(default=8000)
    HOST: str = Field(default="0.0.0.0")

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
