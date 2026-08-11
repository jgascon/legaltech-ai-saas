from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Docker compose already injects this variable automatically
    DATABASE_URL: str = "postgresql://app_user:secure_password_123@db:5432/legaltech_db"
    GROQ_API_KEY: str
    OPENAI_API_KEY: str = "empty"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
