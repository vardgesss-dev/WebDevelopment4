from pydantic_settings import BaseSettings, SettingsConfigDict


def normalize_db_url(db_url: str) -> str:
    if db_url.startswith("postgres://"):
        return db_url.replace("postgres://", "postgresql+asyncpg://", 1)
    if db_url.startswith("postgresql://"):
        return db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    if db_url.startswith("sqlite:///"):
        return db_url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
    return db_url


class Settings(BaseSettings):
    app_name: str = "Task manager API"
    app_version: str = "1.0.0"
    app_env: str = "dev"

    db_url: str = "sqlite+aiosqlite:///./task_manager.db"
    secret_key: str = "task-manager-secret-key"

    s3_endpoint_url: str = "http://localhost:9000"
    s3_public_url: str = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket: str = "task-files"
    s3_region: str = "us-east-1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
DB_URL = normalize_db_url(settings.db_url)
