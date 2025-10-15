"""Application settings with validation."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Environment
    environment: Literal["development", "staging", "production"] = "development"

    # Neo4j Configuration
    neo4j_uri: str = Field(alias="NEO4J_URI")
    neo4j_user: str = Field(alias="NEO4J_USER")
    neo4j_password: str = Field(alias="NEO4J_PASSWORD")
    neo4j_database: str = Field(default="neo4j", alias="NEO4J_DATABASE")

    # Connection Pool
    neo4j_max_connection_pool_size: int = 50
    neo4j_connection_timeout: int = 30
    neo4j_max_transaction_retry_time: int = 30

    # Security
    secret_key: str = Field(
        default="change_this_to_a_secure_random_string_in_production",
        alias="SECRET_KEY",
    )
    allowed_hosts: str = Field(default="localhost,127.0.0.1", alias="ALLOWED_HOSTS")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["json", "text"] = "json"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    api_reload: bool = True

    # Performance & Caching
    enable_query_cache: bool = True
    cache_ttl: int = 300

    # Multi-tenancy
    default_tenant: str = "demo"

    # Feature Flags
    enable_graphql: bool = False
    enable_ai_search: bool = False
    enable_workflow_engine: bool = False

    # Google OAuth
    google_client_id: str = Field(default="", alias="GOOGLE_CLIENT_ID")
    google_client_secret: str = Field(default="", alias="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(
        default="http://localhost:8000/auth/callback", alias="GOOGLE_REDIRECT_URI"
    )
    oauth_session_secret: str = Field(
        default="change_this_to_random_secret_for_sessions", alias="OAUTH_SESSION_SECRET"
    )

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Get allowed hosts as list."""
        return [h.strip() for h in self.allowed_hosts.split(",")]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
