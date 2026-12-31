from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Chatbot"
    debug: bool = False
    database_url: str
    jwt_secret: str
    llm_api_key: str
    llm_base_url: str
    llm_model: str
    registration_allowed_emails: str = ""
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:5173,http://127.0.0.1:5173"
    )


settings = Settings()
