"""Configuration de l'application"""

import os
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Configuration globale de l'application"""

    # Application
    APP_NAME: str = "CSV API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # API
    API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    WORKERS: int = int(os.getenv("WORKERS", "4"))  # Augmenté de 1 à 4 pour paralléliser les requêtes

    # CSV
    CSV_FILE_PATH: str = os.getenv("CSV_FILE_PATH", "data.csv")
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "50000"))  # Augmenté de 10k à 50k pour meilleure performance

    # Limites
    MAX_LIMIT: int = int(os.getenv("MAX_LIMIT", "1000"))
    MAX_OFFSET: int = int(os.getenv("MAX_OFFSET", "1000000"))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]

    class Config:
        case_sensitive = True
        env_file = ".env"


# Instance globale
settings = Settings()