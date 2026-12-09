"""Cliente HTTP de la API FastAPI. La WebApp NO toca PostgreSQL directamente:
toda la logica de negocio (stock, movimientos) vive en la API, igual que para el movil."""
import os
from typing import Any

import httpx

API_URL = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")
USUARIO_ID = os.environ.get("USUARIO_ID", "1")


class ErrorApi(Exception):
    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


async def _llamar(metodo: str, ruta: str, **kw) -> Any:
    try:
        async with httpx.AsyncClient(
            base_url=API_URL, timeout=15, headers={"X-Usuario-Id": USUARIO_ID}
        ) as c:
            r = await c.request(metodo, ruta, **kw)
    except httpx.TransportError as exc:
        raise ErrorApi(f"No se pudo conectar con la API ({API_URL}): {exc.__class__.__name__}") from exc
    if r.status_code >= 400:
        try:
            raise ErrorApi(r.json().get("mensaje") or r.json().get("detail") or r.text)
        except ValueError:
            raise ErrorApi(f"Error {r.status_code}") from None
    return r.json()


async def listar_productos(q: str = "", nivel: str = "", limit: int = 300) -> dict:
    params: dict[str, Any] = {"limit": limit}
    if q:
        params["q"] = q
    if nivel:
        params["nivel"] = nivel
    return await _llamar("GET", "/catalogo/productos", params=params)


async def listar_almacenes() -> list[dict]:
    return await _llamar("GET", "/inventario/almacenes")


async def listar_movimientos(limit: int = 30) -> list[dict]:
    return await _llamar("GET", "/inventario/movimientos", params={"limit": limit})


async def crear_movimiento(cuerpo: dict) -> dict:
    return await _llamar("POST", "/inventario/movimientos", json=cuerpo)
