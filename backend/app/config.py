from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "ThreatLens"
    app_version: str = "1.0.0"
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"

    database_url: str = "sqlite:///./threatlens.db"

    # --- AI analyst (optional LLM). If llm_api_key is empty, a deterministic,
    # evidence-grounded explainer is used (never invents facts). ---
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    # --- auth (off by default so the demo loads without login) ---
    auth_enabled: bool = False
    jwt_secret: str = "change-me-in-production"
    jwt_expire_minutes: int = 720

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
