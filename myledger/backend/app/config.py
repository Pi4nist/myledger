from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库配置 — 使用 SQLite
    DATABASE_URL: str = "sqlite:///C:/myledger/backend/myledger.db"

    # JWT 配置
    SECRET_KEY: str = "myledger-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 小时

    # 应用配置
    APP_NAME: str = "MyLedger API"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"


settings = Settings()
