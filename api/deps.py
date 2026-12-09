"""Dependencias compartidas de la API."""
from fastapi import Header

from core.config import settings


def usuario_actual(x_usuario_id: int | None = Header(default=None)) -> int:
    """Identifica al usuario que opera.

    BLOQUE 1: sin login. Toma la cabecera X-Usuario-Id o DEFAULT_USUARIO_ID.
    BLOQUE 2: se reemplaza por JWT + roles (ADMIN / ALMACEN / VENTAS) conservando
    la misma firma, de modo que los routers no cambian.
    """
    return x_usuario_id if x_usuario_id is not None else settings.default_usuario_id
