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

    # AI Core Configuration
    enable_ai_core: bool = True
    ai_model_provider: str = Field(
        default="gemini", alias="AI_MODEL_PROVIDER"
    )  # gemini, openai, anthropic, vertex, local
    ai_model_name: str = Field(default="gemini-2.0-flash-001", alias="AI_MODEL_NAME")
    ai_api_key: str = Field(default="", alias="AI_API_KEY")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")  # SIMPLE: Solo API key
    vertex_ai_api_key: str = Field(default="", alias="VERTEX_AI_API_KEY")  # Alternativa con project
    google_cloud_project: str = Field(default="", alias="GOOGLE_CLOUD_PROJECT")  # For Vertex AI
    ai_temperature: float = 0.7
    ai_max_tokens: int = 8000
    enable_ai_auto_optimization: bool = True

    # Data Pipeline Configuration
    enable_data_pipeline: bool = Field(default=False, alias="ENABLE_DATA_PIPELINE")

    # Pulsar Configuration
    pulsar_url: str = Field(default="pulsar://localhost:6650", alias="PULSAR_URL")
    pulsar_admin_url: str = Field(default="http://localhost:8080", alias="PULSAR_ADMIN_URL")

    # S3/MinIO Configuration (for Data Lake)
    s3_endpoint: str = Field(
        default="http://localhost:9000", alias="S3_ENDPOINT"
    )  # MinIO local o AWS endpoint
    s3_bucket: str = Field(default="latzu-data-lake", alias="S3_BUCKET")
    s3_region: str = Field(default="us-east-1", alias="AWS_REGION")

    # AWS Credentials (para producción)
    aws_access_key_id: str = Field(default="", alias="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: str = Field(default="", alias="AWS_SECRET_ACCESS_KEY")
    aws_session_token: str = Field(
        default="", alias="AWS_SESSION_TOKEN"
    )  # Opcional, para temporary credentials

    # MinIO Credentials (para desarrollo local)
    minio_access_key: str = Field(default="minioadmin", alias="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="minioadmin", alias="MINIO_SECRET_KEY")

    # Use AWS S3 or local MinIO
    use_aws_s3: bool = Field(
        default=False, alias="USE_AWS_S3"
    )  # True para AWS S3, False para MinIO local

    # Redis Configuration (for Celery)
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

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
