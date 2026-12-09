"""Configuracion central (lee variables de entorno / archivo .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Cadena de conexion SQLAlchemy a PostgreSQL.
    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/ferreteria"
    )
    # Usuario usado cuando la peticion no trae cabecera X-Usuario-Id.
    # (Bloque 1 sin login; en el Bloque 2 se reemplaza por JWT.)
    default_usuario_id: int = 1
    # Margen de seguridad del cursor de sincronizacion (segundos). El cliente
    # puede recibir algunos registros repetidos; el upsert local los absorbe.
    sync_overlap_segundos: int = 5


settings = Settings()
