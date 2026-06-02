from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Configuración centralizada del backend. Lee variables desde .env"""

    # Database
    USE_SQLITE: bool = False
    SQLITE_DB_PATH: str = "gimnasio.db"

    DB_SERVER: str = "localhost"
    DB_NAME: str = "gimnasio_db"
    DB_USER: str = "sa"
    DB_PASSWORD: str = ""
    DB_DRIVER: str = "ODBC Driver 17 for SQL Server"

    # JWT
    SECRET_KEY: str = "clave-secreta-cambiar-en-produccion"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # App
    APP_NAME: str = "Sistema de Gestión - Gimnasio"
    DEBUG: bool = True

    # Email / SMTP
    SMTP_ENABLED: bool = False  # False en desarrollo; True cuando se configure un servidor real
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""  # Si vacío, usa SMTP_USER como remitente

    DB_TRUSTED_CONNECTION: bool = False

    @property
    def DATABASE_URL(self) -> str:
        if self.USE_SQLITE:
            return f"sqlite:///{self.SQLITE_DB_PATH}"
        driver_encoded = self.DB_DRIVER.replace(" ", "+")
        
        # Si se usa autenticación de Windows o no hay usuario definido
        if self.DB_TRUSTED_CONNECTION or not self.DB_USER:
            return (
                f"mssql+pyodbc://{self.DB_SERVER}/{self.DB_NAME}"
                f"?driver={driver_encoded}&Trusted_Connection=yes"
            )
            
        return (
            f"mssql+pyodbc://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_SERVER}/{self.DB_NAME}"
            f"?driver={driver_encoded}"
        )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
