from functools import lru_cache

from pydantic_settings import BaseSettings
from sqlalchemy import URL


class Settings(BaseSettings):
    """Application configuration, read automatically from the environment variables.

    pydantic-settings fills every field from the environment variable with the same name,
    case-insensitive: ma_url <- MA_URL, database_host <- DATABASE_HOST, and so on. The value is
    converted to the field type (database_port arrives as an int).

    No .env file is read, only the process environment (in Docker, the compose "environment:").
    There are no defaults: if a variable is missing, Settings() raises a ValidationError.

    Do not instantiate it directly; inject it with Annotated[Settings, Depends(get_settings)].
    """

    database_host: str
    database_port: int
    database_name: str
    database_user: str
    database_password: str
    ma_url: str
    ma_token: str
    # The Navidrome provider of Music Assistant: the downloaded songs are searched and played through it
    ma_provider: str
    # Seconds to wait for a downloaded song to show up in Navidrome
    song_wait_timeout: int
    # The folder the librarian watches: radio downloads are handed to it there and its receipts come back from it
    inbox_dir: str
    # URL of the bgutil PO token server yt-dlp asks for YouTube tokens; empty turns it off
    pot_provider_url: str

    def get_database_url(self, driver: str) -> URL:
        # The caller picks the driver: alembic runs synchronously with pymysql, the app asynchronously with asyncmy
        return URL.create(
            driver,
            username=self.database_user,
            password=self.database_password,
            host=self.database_host,
            port=self.database_port,
            database=self.database_name,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
