from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / "backend/.env", extra="ignore")
    app_name: str = "NimbusNexus AI"
    mongodb_uri: SecretStr = SecretStr("")
    mongodb_db_name: str = "nimbusnexus_db"
    frontend_origin: str = "http://localhost:5173"
    open_meteo_archive_url: str = "https://archive-api.open-meteo.com/v1/archive"
    open_meteo_forecast_url: str = "https://api.open-meteo.com/v1/forecast"


settings = Settings()
