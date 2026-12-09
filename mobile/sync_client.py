"""Cliente de sincronizacion: PUSH (cola) y luego PULL (catalogo/stock).

Orden deliberado: primero se envia lo pendiente y despues se descarga, para que
el espejo local ya incluya el efecto de lo recien enviado.
"""
from __future__ import annotations

import httpx

from local_db import LocalDB

TAMANO_LOTE = 100


class ResultadoSync(dict):
    """dict con claves: conectado, enviados, duplicados, rechazados, descargados, error."""


class SyncClient:
    def __init__(self, db: LocalDB, api_url: str, usuario_id: int | None = None,
                 timeout: float = 15.0, transport: httpx.BaseTransport | None = None):
        self.db = db
        self.base = api_url.rstrip("/")
        self.headers = {"X-Usuario-Id": str(usuario_id)} if usuario_id else {}
        self.http = httpx.Client(timeout=timeout, headers=self.headers, transport=transport)

    def hay_conexion(self) -> bool:
        try:
            return self.http.get(f"{self.base}/health", timeout=4).status_code == 200
        except httpx.HTTPError:
            return False

    def push(self) -> dict:
        enviados = duplicados = rechazados = 0
        while True:
            lote = self.db.pendientes(TAMANO_LOTE)
            if not lote:
                break
            resp = self.http.post(
                f"{self.base}/sync/push",
                json={"dispositivo_id": self.db.dispositivo_id(),
                      "operaciones": [self.db.payload_push(o) for o in lote]},
            )
            resp.raise_for_status()
            for r in resp.json()["resultados"]:
                uid = str(r["uuid_cliente"])
                if r["estado"] in ("OK", "DUPLICADO"):
                    self.db.marcar_resultado(uid, "SINCRONIZADO", r.get("movimiento_id"))
                    if r["estado"] == "OK":
                        enviados += 1
                    else:
                        duplicados += 1
                else:
                    self.db.marcar_resultado(uid, "RECHAZADO", mensaje=r.get("mensaje"))
                    rechazados += 1
        return {"enviados": enviados, "duplicados": duplicados, "rechazados": rechazados}

    def pull(self) -> dict:
        cursor = self.db.get_meta("cursor")
        params = {"desde": cursor} if cursor else {}
        resp = self.http.get(f"{self.base}/sync/pull", params=params)
        resp.raise_for_status()
        return self.db.aplicar_pull(resp.json())

    def sincronizar(self) -> ResultadoSync:
        """Nunca lanza por falta de red: devuelve conectado=False y deja la cola intacta."""
        res = ResultadoSync(conectado=False, enviados=0, duplicados=0, rechazados=0,
                            descargados=0, error=None)
        try:
            res.update(self.push())
            res["descargados"] = self.pull()["productos"]
            res["conectado"] = True
        except httpx.TransportError as exc:      # sin red / servidor caido
            res["error"] = f"Sin conexion: {exc.__class__.__name__}"
        except httpx.HTTPStatusError as exc:     # el servidor respondio con error
            res["conectado"] = True
            res["error"] = f"Servidor respondio {exc.response.status_code}"
        return res
