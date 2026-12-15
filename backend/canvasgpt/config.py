from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore"
    )
    postgres_port: int = 55432
    postgres_password: str = Field(min_length=1, repr=False)
    redis_port: int = 56379
    canvasgpt_database: str = "canvasgpt"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+asyncpg",
            username="canvasgpt",
            password=self.postgres_password,
            host="127.0.0.1",
            port=self.postgres_port,
            database=self.canvasgpt_database,
        )

    @property
    def notifications(self) -> str:
        return f"{self.canvasgpt_database}:ingest"

    @property
    def heartbeat(self) -> str:
        return f"{self.canvasgpt_database}:worker"


settings = Settings()
