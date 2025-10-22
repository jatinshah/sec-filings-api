from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "SEC Filings API"
    DSPY_MODEL: str
    GEMINI_API_KEY: str
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()