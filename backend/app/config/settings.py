from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator


class Settings(BaseSettings):
    app_name: str = "SmartTask"
    environment: str = "development"
    frontend_origin: str = "http://localhost:5173"
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "smarttask"
    postgres_uri: str = "postgresql+asyncpg://smarttask:smarttask@localhost:5432/smarttask"
    jwt_secret: str = "change-this-secret-in-production"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    cookie_secure: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def require_production_secret(self):
        if self.environment == "production":
            if self.jwt_secret == "change-this-secret-in-production":
                raise ValueError("JWT_SECRET must be set to a unique secret in production")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be enabled in production")
        return self


settings = Settings()
