import pathlib

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = pathlib.Path(__file__).parent
ENV_PATH = BASE_DIR / "./.env"


class Settings(BaseSettings):
    DB_HOST: str = Field(..., env="DB_HOST")
    DB_PORT: int = Field(..., env="DB_PORT")
    DB_USER: str = Field(..., env="DB_USER")
    DB_PASS: str = Field(..., env="DB_PASS")
    DB_NAME: str = Field(..., env="DB_NAME")

    PROXY_USERNAME: str = Field(..., env="PROXY_USERNAME")
    PROXY_PASSWORD: str = Field(..., env="PROXY_PASSWORD")
    PROXY_HOST: str = Field(..., env="PROXY_HOST")
    PROXY_PORT: int = Field(..., env="PROXY_PORT")

    @property
    def DB_URL(self):
        return (
            f"postgresql+asyncpg://"
            f"{self.DB_USER}:{self.DB_PASS}@"
            f"{self.DB_HOST}:{self.DB_PORT}/"
            f"{self.DB_NAME}"
        )

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH), env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
