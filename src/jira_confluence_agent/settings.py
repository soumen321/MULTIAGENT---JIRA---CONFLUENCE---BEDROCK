from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Bedrock Titan (used like OpenAI — all agent LLM calls go here)
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    bedrock_model_id: str = Field(
        default="amazon.titan-text-premier-v1:0",
        alias="BEDROCK_MODEL_ID",
    )

    # Atlassian
    atlassian_base_url: str = Field(alias="ATLASSIAN_BASE_URL")
    atlassian_email: str = Field(alias="ATLASSIAN_EMAIL")
    atlassian_api_token: str = Field(alias="ATLASSIAN_API_TOKEN")
    jira_project_key: str = Field(default="PROJ", alias="JIRA_PROJECT_KEY")
    confluence_space_key: str = Field(default="KB", alias="CONFLUENCE_SPACE_KEY")

    # Limits
    max_jira_results: int = Field(default=3, alias="MAX_JIRA_RESULTS")
    max_confluence_results: int = Field(default=3, alias="MAX_CONFLUENCE_RESULTS")
    min_relevance_score: float = Field(default=0.25, alias="MIN_RELEVANCE_SCORE")

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    app_env: str = Field(default="local", alias="APP_ENV")


@lru_cache
def get_settings() -> Settings:
    return Settings()
