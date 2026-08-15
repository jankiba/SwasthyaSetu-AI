from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    APP_NAME: str = "SwasthyaSetu AI"
    DEVELOPMENT_MODE: bool = True

    # Database
    DATABASE_URL: str = "sqlite:///./swasthyasetu.db"

    # IBM Watsonx
    IBM_API_KEY: str = ""
    IBM_PROJECT_ID: str = ""
    IBM_REGION: str = "us-south"
    IBM_GRANITE_MODEL_ID: str = "ibm/granite-3-8b-instruct"

    # Auth
    SECRET_KEY: str = "dev-secret-key-change-in-production-please"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except Exception:
                return [origin.strip() for origin in v.split(",")]
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
