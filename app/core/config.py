# Назначение:
#
# единственная точка чтения .env
# создание настроек приложения
# централизованный доступ к конфигурации через settings
# подготовка строки подключения PostgreSQL
# дальнейшее расширение без изменения остальных модулей



from functools import lru_cache

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    #
    # Application
    #

    app_name: str = "cashalot-gateway"

    app_host: str = "0.0.0.0"
    app_port: int = 8000

    log_level: str = "INFO"

    #
    # PostgreSQL
    #

    postgres_host: str = "localhost"

    postgres_port: int = 5432

    postgres_db: str

    postgres_user: str

    postgres_password: str

    #
    # Dilovod
    #

    dilovod_api_url: str

    dilovod_api_key: str

    #
    # Workers
    #

    offline_check_interval: int = 300

    #
    # Files
    #

    entrepreneurs_config_path: str = (
        "configs/entrepreneurs.yaml"
    )

    @computed_field
    @property
    def postgres_dsn(self) -> str:

        return (
            "postgresql+asyncpg://"
            f"{self.postgres_user}:"
            f"{self.postgres_password}@"
            f"{self.postgres_host}:"
            f"{self.postgres_port}/"
            f"{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()