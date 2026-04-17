from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True

    database_url: str = "sqlite+aiosqlite:///./data/incidents.db"

    agent_model: str = "claude-sonnet-4-6"
    agent_max_steps: int = 20
    agent_timeout_seconds: int = 120

    mock_seed: int = 42


settings = Settings()
