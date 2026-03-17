import json
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./app.db"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    secret_key: str = "change-me"
    cors_origins: str = '["http://localhost:5173"]'

    # JWT
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24

    model_config = {"env_file": ".env", "extra": "ignore"}

    @property
    def cors_origin_list(self) -> list[str]:
        try:
            return json.loads(self.cors_origins)
        except (json.JSONDecodeError, TypeError):
            return [self.cors_origins]


settings = AppSettings()
