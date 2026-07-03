from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Enterprise AP Verifier"
    environment: str = "dev"
    api_prefix: str = "/v1"
    log_level: str = "INFO"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-pro"

    azure_doc_int_endpoint: str | None = None
    azure_doc_int_key: str | None = None

    ocr_strategy: str = "hybrid"

    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/ap_verifier"

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "company_policies"

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    finance_team_email: str = "finance@company.com"


settings = Settings()
