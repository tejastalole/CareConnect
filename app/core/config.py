from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "CareConnect Healthcare API"
    DATABASE_URL: str = "mysql+pymysql://care_user:change_me@localhost:3306/careconnect"
    SECRET_KEY: str = "replace-this-with-a-long-random-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:5500"]
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
