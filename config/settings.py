"""Application settings using Pydantic Settings for configuration management."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # LLM Configuration
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    primary_model: str = "claude-sonnet-4-5-20250929"
    fallback_model: str = "gpt-3.5-turbo"

    # Vector Store
    vector_store_type: str = "chroma"
    chroma_persist_dir: str = "./chroma_db"
    pinecone_api_key: str = ""
    pinecone_environment: str = ""

    # Embeddings
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    embedding_provider: str = "huggingface"  # or "openai"

    # Crisis Alerts
    crisis_email_to: str = "oncall@jjsystem.org"
    crisis_phone_sms: str = ""
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""

    # Application Settings
    supported_languages: str = "en,es,vi"
    default_language: str = "en"
    max_conversation_history: int = 10
    session_timeout_minutes: int = 30
    reading_level_max: int = 8

    # Guardrail Settings
    guardrail_temperature: float = 0.1
    response_temperature: float = 0.4
    max_retry_count: int = 1

    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/assistant.log"

    @property
    def supported_languages_list(self) -> List[str]:
        """Parse supported languages into a list."""
        return [lang.strip() for lang in self.supported_languages.split(",")]

    def get_llm_api_key(self, provider: str = "anthropic") -> str:
        """Get the appropriate API key based on provider."""
        if provider == "anthropic":
            return self.anthropic_api_key
        elif provider == "openai":
            return self.openai_api_key
        return ""


# Global settings instance
settings = Settings()
