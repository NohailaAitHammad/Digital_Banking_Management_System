from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
      APP_NAME: str = "Digital Banking System"
      DATABASE_URL: str
      secret : str
      algorithm : str

      openroute_api_key: str
      openroute_base_url: str
      openroute_model: str
      max_token : int
      top_p : float
      temperature : float

      model_config = SettingsConfigDict(
            env_file=".env",
            extra="ignore"
      )


settings = Settings()