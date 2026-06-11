from functools import cached_property

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./chatgptmock.db"
    session_cookie_name: str = "session_id"
    session_secret: str = "change-me"
    session_days: int = 14
    openai_api_key: str | None = None
    deepseek_api_key: str | None = None
    openai_default_model: str = "gpt-4.1-mini"
    deepseek_default_model: str = "deepseek-chat"
    daily_message_limit: int = 50
    input_char_limit: int = 8000
    provider_timeout_seconds: float = 60.0
    use_mock_providers: bool = False
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @cached_property
    def session_max_age(self) -> int:
        return self.session_days * 24 * 60 * 60
