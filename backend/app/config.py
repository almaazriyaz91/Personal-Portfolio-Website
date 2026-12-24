from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator

# Backend Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment File Location
ENV_FILE = BASE_DIR / ".env"

class Settings(BaseSettings):
    # Application Configuration
    APP_NAME: str = "Almaaz Portfolio API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Security Configuration
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database Configuration
    DATABASE_URL: str = "sqlite:///./data/portfolio.db"

    # CORS CONFIGURATION
    CORS_ORIGINS: str | None = None

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    # PRODUCTION VALIDATION
    @model_validator(mode="after")
    def validate_production_settings(self):
        # VALID ENVIRONMENTS
        if self.APP_ENV not in ["development", "production"]:
            raise ValueError(
                "APP_ENV must be development or production."
            )

        # PRODUCTION SECURITY
        if self.APP_ENV == "production":
            # DISABLE DEBUG MODE
            self.DEBUG = False

            # VALIDATE SECRET KEY
            weak_secret_values = {
                "your-secret-key-here",
                "secret",
                "changeme",
                "replace-with-a-secure-random-secret-key"
            }

            if len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "Production SECRET_KEY must contain "
                    "at least 32 characters."
                )

            if self.SECRET_KEY.lower() in weak_secret_values:
                raise ValueError(
                    "Default SECRET_KEY is not allowed "
                    "in production."
                )

        return self
    
    @property
    def allowed_origins(self) -> list[str]:
        # CUSTOM ORIGINS FROM ENVIRONMENT
        if self.CORS_ORIGINS:
            return [
                origin.strip()
                for origin in self.CORS_ORIGINS.split(",")
                if origin.strip()
            ]

        # PRODUCTION ORIGINS
        if self.APP_ENV == "production":
            return [
                "https://almaaz-portfolio.netlify.app"
            ]

        # DEPLOYMENT ORIGINS
        return [
            "http://localhost:5500",
            "http://127.0.0.1:5500",
            "https://almaaz-portfolio.netlify.app"
        ]


# Application Settings Instance
settings = Settings()