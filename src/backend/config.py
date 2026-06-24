from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    aws_profile: str = "claude-own"
    aws_region: str = "ap-northeast-1"
    ai_org_os_path: Path = Path.home() / "pgit" / "ai-org-os"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
