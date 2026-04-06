from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = "sk-test-key"
    openai_model: str = "gpt-4o"
    cors_origins: list[str] = ["http://localhost:5173"]
    database_url: str = "sqlite+aiosqlite:///./quantcopilot.db"
    debug: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings: Settings = Settings()
