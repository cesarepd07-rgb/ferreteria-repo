"""Prueba de extremo a extremo: LocalDB + SyncClient (movil) contra la API REAL
(uvicorn + SQLite). Simula: descarga inicial -> sin red -> captura offline ->
reconexion -> sync -> reintento idempotente -> rechazo por conflicto."""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "mobile"))

from local_db import LocalDB      # noqa: E402
from sync_client import SyncClient  # noqa: E402


def _puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture()
def servidor(tmp_path):
    bd = tmp_path / "demo.db"
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{bd}", "PYTHONPATH": str(RAIZ)}
    subprocess.run([sys.executable, "-m", "scripts.demo_sqlite", str(bd)], cwd=RAIZ, env=env, check=True)
    puerto = _puerto_libre()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--port", str(puerto), "--log-level", "warning"],
        cwd=RAIZ, env=env)
    url = f"http://127.0.0.1:{puerto}"
    for _ in range(60):
        try:
            if httpx.get(f"{url}/health", timeout=1).status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.2)
    else:
        proc.kill()
        pytest.fail("la API no arranco")
    yield url
    proc.terminate()
    proc.wait(timeout=5)


def test_flujo_offline_completo(servidor, tmp_path):
    db = LocalDB(str(tmp_path / "cel.db"))
    cli = SyncClient(db, servidor, usuario_id=1)

    # 1) Descarga inicial
    r = cli.sincronizar()
    assert r["conectado"] and r["descargados"] == 4
    assert db.buscar("tuberia") == [] and len(db.buscar("tubo pvc")) == 1
    assert db.buscar("cable")[0]["stock_total"] == 500
    assert db.por_codigo("7591111000012")["id"] == 1
    assert db.por_codigo("FAB-PVC-0012")["id"] == 2

    # 2) SIN RED: el cliente apunta a un puerto muerto
    sin_red = SyncClient(db, "http://127.0.0.1:9", timeout=1)
    assert sin_red.sincronizar()["conectado"] is False

    # 3) Captura offline: salida de 30 en mostrador (disponible 90) + entrada nueva
    u1 = db.encolar_movimiento(1, "SALIDA", 30, almacen_origen_id=5, motivo="Venta mostrador")
    db.encolar_movimiento(4, "ENTRADA", 12, almacen_destino_id=6, motivo="Recepcion")
    assert db.resumen_cola()["PENDIENTE"] == 2
    # el stock mostrado ya refleja lo pendiente, sin red
    cable = db.producto(1)
    assert cable["stock_total"] == 470
    assert {a["almacen_id"]: a["stock_actual"] for a in cable["stock_por_almacen"]}[5] == 70
    assert db.producto(4)["stock_total"] == 12
    # validacion local: no se puede sacar mas de lo disponible (70-10 reservado = 60)
    with pytest.raises(ValueError):
        db.encolar_movimiento(1, "SALIDA", 61, almacen_origen_id=5)

    # 4) Conflicto: alguien en el servidor vacia el esmeril mientras tanto
    httpx.post(f"{servidor}/inventario/movimientos", json={
        "producto_id": 3, "tipo_movimiento": "SALIDA", "cantidad": 1, "almacen_origen_id": 5})
    u_conf = db.encolar_movimiento(3, "SALIDA", 1, almacen_origen_id=5)  # local aun veia 1 (viejo)

    # 5) Reconexion: sync
    r = cli.sincronizar()
    assert r["conectado"] and (r["enviados"], r["rechazados"]) == (2, 1)
    cola = db.resumen_cola()
    assert cola == {"PENDIENTE": 0, "SINCRONIZADO": 2, "RECHAZADO": 1}
    rechazada = [h for h in db.historial() if h["estado"] == "RECHAZADO"][0]
    assert rechazada["uuid_cliente"] == u_conf and "insuficiente" in rechazada["mensaje_error"].lower()

    # 6) Verdad del servidor == espejo local (sin pendientes)
    srv = httpx.get(f"{servidor}/catalogo/productos/1").json()
    assert srv["stock_total"] == db.producto(1)["stock_total"] == 470
    assert db.producto(4)["stock_total"] == 12

    # 7) Reintento idempotente: forzamos reenviar u1 como si la respuesta se hubiera perdido
    db.marcar_resultado(u1, "PENDIENTE")
    r = cli.sincronizar()
    assert (r["enviados"], r["duplicados"]) == (0, 1)
    assert httpx.get(f"{servidor}/catalogo/productos/1").json()["stock_total"] == 470
