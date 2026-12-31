from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Chatbot"
    debug: bool = False
    database_url: str
    jwt_secret: str


settings = Settings()
