from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Local Ollama is the default. No cloud API key is needed for this mode.
    llm_provider: Literal["ollama"] = "ollama"
    ollama_model: str = "granite3.3:2b"
    ollama_base_url: str = "http://localhost:11434"
    ollama_num_ctx: int = 4096

    database_url: str = "sqlite:///./sop_workflow.db"
    cors_origins: str = "http://localhost:3000"
    max_upload_mb: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
