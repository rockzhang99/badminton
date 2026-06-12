from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./data.db"
    SECRET_KEY: str = "change-me-to-a-random-string-at-least-32-chars"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200  # 30 days

    REDIS_URL: str = "redis://localhost:6379/0"

    # 微信
    WX_APP_ID: str = ""
    WX_APP_SECRET: str = ""
    WX_MCH_ID: str = ""
    WX_MCH_KEY: str = ""
    WX_MCH_SERIAL_NO: str = ""
    WX_PAY_NOTIFY_URL: str = ""

    # 短信
    SMS_PROVIDER: str = "aliyun"
    SMS_ACCESS_KEY: str = ""
    SMS_ACCESS_SECRET: str = ""
    SMS_SIGN_NAME: str = "星羽暗夜"
    SMS_TEMPLATE_CODE: str = ""

    # 上传
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 5 * 1024 * 1024  # 5MB

    # 管理后台
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"

    # 服务
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
