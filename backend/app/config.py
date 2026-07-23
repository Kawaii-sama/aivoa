from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str = ""
    groq_model_primary: str = "gemma2-9b-it"
    groq_model_context: str = "llama-3.3-70b-versatile"
    database_url: str = "postgresql+psycopg2://aivoa:aivoa@localhost:5432/aivoa"
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
