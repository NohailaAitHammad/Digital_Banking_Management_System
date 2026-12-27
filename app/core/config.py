from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AliasChoices, Field, field_validator

class Settings(BaseSettings):
      APP_NAME: str = "Digital Banking Management System"

      DATABASE_URL: str = Field(default="sqlite:///./dbms.db")

      JWT_SECRET_KEY : str  = Field(
            validation_alias=AliasChoices("JWT_SECRET_KEY", "SECRET_KEY", "secret"),
            min_length=32,
      )

      JWT_ALGORITHM : str = Field(
            default="HS256",
            validation_alias=AliasChoices("JWT_ALGORITHM", "algorithm"),
      )

      ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0)
      REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, gt=0)

      OPENROUTER_API_KEY: str | None = Field(
            default=None,
            validation_alias=AliasChoices("OPENROUTER_API_KEY", "openroute_api_key"),
      )
      OPENROUTER_BASE_URL: str = Field(
            default="https://openrouter.ai/api/v1",
            validation_alias=AliasChoices("OPENROUTER_BASE_URL", "openroute_base_url"),
      )
      OPENROUTER_MODEL: str = Field(
            default="openai/gpt-4o-mini",
            validation_alias=AliasChoices("OPENROUTER_MODEL", "openroute_model"),
      )

      LM_TEMPERATURE: float = Field(
            default=0.3,
            ge=0.0,
            le=2.0,
            validation_alias=AliasChoices("LLM_TEMPERATURE", "temperature"),
      )
      LLM_TOP_P: float = Field(
            default=0.9,
            gt=0.0,
            le=1.0,
            validation_alias=AliasChoices("LLM_TOP_P", "top_p"),
      )
      LLM_MAX_TOKENS: int = Field(
            default=800,
            gt=0,
            validation_alias=AliasChoices("LLM_MAX_TOKENS", "max_token"),
      )

      model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            extra="ignore",
            populate_by_name=True
      )

      @field_validator("JWT_ALGORITHM")
      def _algorithm_must_be_hmac(cls, value : str) -> str:
            if value not in {"HS256", "HS384", "HS512"}:
                  raise ValueError("JWT_ALGORITHM should be HS256, HS384 ou HS512. ")
            return value


settings = Settings()