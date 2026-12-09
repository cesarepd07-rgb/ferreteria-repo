"""Base de datos LOCAL del celular (SQLite) para operacion offline.

- Espejo de solo lectura del catalogo/stock (se llena con /sync/pull).
- `cola_sync`: operaciones capturadas en campo, pendientes de enviar.
- El stock que se MUESTRA = espejo del servidor + efecto de las operaciones
  pendientes (se calcula al vuelo; nunca se "pisa" el espejo), asi el pull no
  borra el efecto de lo que aun no se envio.
Solo usa la libreria estandar (sqlite3), compatible con `flet build apk`.
"""
from __future__ import annotations

import json
import sqlite3
import unicodedata
import uuid
from datetime import datetime, timezone
from decimal import Decimal  # noqa: F401  (reservado para futuras cantidades exactas)

ESQUEMA = """
CREATE TABLE IF NOT EXISTS meta (clave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS almacenes (
    id INTEGER PRIMARY KEY, nombre TEXT, tipo TEXT, ubicacion_fisica TEXT, activo INTEGER);
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY, nombre TEXT, descripcion TEXT, sku TEXT, marca TEXT,
    codigo_barras TEXT, codigo_qr TEXT, precio_unitario REAL, stock_minimo REAL,
    activo INTEGER, actualizado_en TEXT);
CREATE TABLE IF NOT EXISTS codigos (
    producto_id INTEGER, tipo_codigo TEXT, codigo TEXT,
    PRIMARY KEY (producto_id, tipo_codigo, codigo));
CREATE INDEX IF NOT EXISTS ix_codigos_codigo ON codigos(codigo);
CREATE TABLE IF NOT EXISTS inventario (
    id INTEGER PRIMARY KEY, producto_id INTEGER, almacen_id INTEGER, tipo_almacen TEXT,
    stock_actual REAL, stock_reservado REAL, ubicacion_pasillo TEXT, actualizado_en TEXT);
CREATE INDEX IF NOT EXISTS ix_inv_producto ON inventario(producto_id);
CREATE TABLE IF NOT EXISTS cola_sync (
    uuid_cliente TEXT PRIMARY KEY,
    producto_id INTEGER NOT NULL,
    tipo_movimiento TEXT NOT NULL,
    cantidad REAL NOT NULL,
    almacen_origen_id INTEGER,
    almacen_destino_id INTEGER,
    motivo TEXT,
    observacion TEXT,
    creado_offline_en TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'PENDIENTE',   -- PENDIENTE | SINCRONIZADO | RECHAZADO
    movimiento_id INTEGER,
    mensaje_error TEXT);
"""


def _norm(texto) -> str:
    """minusculas y sin tildes: 'Tuberia' encuentra 'Tubería'."""
    if texto is None:
        return ""
    s = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


class LocalDB:
    def __init__(self, ruta: str = "ferreteria_local.db"):
        self.con = sqlite3.connect(ruta, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.con.create_function("norm", 1, _norm)
        self.con.executescript(ESQUEMA)
        self.con.commit()

    # ------------------------------ meta ------------------------------------
    def get_meta(self, clave: str, defecto: str | None = None) -> str | None:
        fila = self.con.execute("SELECT valor FROM meta WHERE clave=?", (clave,)).fetchone()
        return fila["valor"] if fila else defecto

    def set_meta(self, clave: str, valor: str) -> None:
        self.con.execute(
            "INSERT INTO meta(clave, valor) VALUES(?,?) "
            "ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor",
            (clave, valor),
        )
        self.con.commit()

    def dispositivo_id(self) -> str:
        """Identificador estable de este telefono (se genera una vez)."""
        did = self.get_meta("dispositivo_id")
        if not did:
            did = "cel-" + uuid.uuid4().hex[:10]
            self.set_meta("dispositivo_id", did)
        return did

    # --------------------------- aplicar pull -------------------------------
    def aplicar_pull(self, datos: dict) -> dict:
        """Upsert idempotente de la respuesta de /sync/pull. Atomico."""
        c = self.con
        with c:  # una transaccion
            if datos["completo"]:
                for t in ("almacenes", "productos", "codigos", "inventario"):
                    c.execute(f"DELETE FROM {t}")
            c.execute("DELETE FROM almacenes")
            c.executemany(
                "INSERT INTO almacenes VALUES (?,?,?,?,?)",
                [(a["id"], a["nombre"], a["tipo"], a.get("ubicacion_fisica"), int(a["activo"]))
                 for a in datos["almacenes"]],
            )
            for p in datos["productos"]:
                c.execute(
                    "INSERT INTO productos VALUES (?,?,?,?,?,?,?,?,?,?,?) "
                    "ON CONFLICT(id) DO UPDATE SET nombre=excluded.nombre, "
                    "descripcion=excluded.descripcion, sku=excluded.sku, marca=excluded.marca, "
                    "codigo_barras=excluded.codigo_barras, codigo_qr=excluded.codigo_qr, "
                    "precio_unitario=excluded.precio_unitario, stock_minimo=excluded.stock_minimo, "
                    "activo=excluded.activo, actualizado_en=excluded.actualizado_en",
                    (p["id"], p["nombre"], p.get("descripcion"), p.get("sku"), p.get("marca"),
                     p.get("codigo_barras"), p.get("codigo_qr"), p.get("precio_unitario"),
                     p.get("stock_minimo"), int(p.get("activo", True)), p.get("actualizado_en")),
                )
                c.execute("DELETE FROM codigos WHERE producto_id=?", (p["id"],))
                c.executemany(
                    "INSERT OR IGNORE INTO codigos VALUES (?,?,?)",
                    [(p["id"], k["tipo_codigo"], k["codigo"]) for k in p.get("codigos", [])],
                )
            for i in datos["inventario"]:
                c.execute(
                    "INSERT INTO inventario VALUES (?,?,?,?,?,?,?,?) "
                    "ON CONFLICT(id) DO UPDATE SET producto_id=excluded.producto_id, "
                    "almacen_id=excluded.almacen_id, tipo_almacen=excluded.tipo_almacen, "
                    "stock_actual=excluded.stock_actual, stock_reservado=excluded.stock_reservado, "
                    "ubicacion_pasillo=excluded.ubicacion_pasillo, "
                    "actualizado_en=excluded.actualizado_en",
                    (i["id"], i["producto_id"], i["almacen_id"], i["tipo_almacen"],
                     i["stock_actual"], i["stock_reservado"], i.get("ubicacion_pasillo"),
                     i.get("actualizado_en")),
                )
            c.execute(
                "INSERT INTO meta(clave,valor) VALUES('cursor',?) "
                "ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor",
                (datos["cursor"],),
            )
            c.execute(
                "INSERT INTO meta(clave,valor) VALUES('ultima_sync',?) "
                "ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor",
                (datetime.now(timezone.utc).isoformat(timespec="seconds"),),
            )
        return {"productos": len(datos["productos"]), "inventario": len(datos["inventario"])}

    # ---------------------------- consultas ---------------------------------
    def _stock_por_almacen(self, producto_id: int) -> dict[int, dict]:
        """Espejo del servidor + efecto de operaciones PENDIENTES."""
        res: dict[int, dict] = {}
        for f in self.con.execute(
            "SELECT i.*, a.nombre AS almacen_nombre FROM inventario i "
            "LEFT JOIN almacenes a ON a.id=i.almacen_id WHERE i.producto_id=?",
            (producto_id,),
        ):
            res[f["almacen_id"]] = {
                "almacen_id": f["almacen_id"], "almacen_nombre": f["almacen_nombre"],
                "tipo_almacen": f["tipo_almacen"], "stock_actual": f["stock_actual"],
                "stock_reservado": f["stock_reservado"], "ubicacion_pasillo": f["ubicacion_pasillo"],
            }
        for op in self.con.execute(
            "SELECT * FROM cola_sync WHERE estado='PENDIENTE' AND producto_id=?", (producto_id,)
        ):
            for alm, signo in ((op["almacen_origen_id"], -1), (op["almacen_destino_id"], +1)):
                if alm is None:
                    continue
                if alm not in res:
                    nombre = self.con.execute(
                        "SELECT nombre, tipo FROM almacenes WHERE id=?", (alm,)
                    ).fetchone()
                    res[alm] = {
                        "almacen_id": alm, "almacen_nombre": nombre["nombre"] if nombre else str(alm),
                        "tipo_almacen": nombre["tipo"] if nombre else "", "stock_actual": 0.0,
                        "stock_reservado": 0.0, "ubicacion_pasillo": None,
                    }
                res[alm]["stock_actual"] += signo * op["cantidad"]
        for r in res.values():
            r["stock_disponible"] = r["stock_actual"] - r["stock_reservado"]
        return res

    def _armar(self, p: sqlite3.Row) -> dict:
        por_alm = self._stock_por_almacen(p["id"])
        total = sum(r["stock_actual"] for r in por_alm.values())
        reservado = sum(r["stock_reservado"] for r in por_alm.values())
        disponible = total - reservado
        minimo = p["stock_minimo"]
        if total <= 0 or disponible <= 0:
            nivel = "SIN_STOCK"
        elif minimo is not None and disponible <= minimo:
            nivel = "BAJO"
        else:
            nivel = "OK"
        pendientes = self.con.execute(
            "SELECT COUNT(*) FROM cola_sync WHERE estado='PENDIENTE' AND producto_id=?", (p["id"],)
        ).fetchone()[0]
        d = dict(p)
        d.update(
            stock_total=total, stock_reservado_total=reservado, stock_disponible=disponible,
            nivel_stock=nivel, stock_por_almacen=sorted(por_alm.values(), key=lambda r: r["almacen_id"]),
            pendientes=pendientes,
        )
        return d

    def buscar(self, q: str = "", limite: int = 60) -> list[dict]:
        sql = "SELECT * FROM productos WHERE activo=1"
        params: list = []
        for token in _norm(q).split():
            patron = f"%{token}%"
            sql += (
                " AND (norm(nombre) LIKE ? OR norm(descripcion) LIKE ? OR norm(sku) LIKE ?"
                " OR norm(marca) LIKE ? OR norm(codigo_barras) LIKE ? OR norm(codigo_qr) LIKE ?"
                " OR id IN (SELECT producto_id FROM codigos WHERE norm(codigo) LIKE ?))"
            )
            params += [patron] * 7
        sql += " ORDER BY nombre LIMIT ?"
        params.append(limite)
        return [self._armar(p) for p in self.con.execute(sql, params)]

    def por_codigo(self, codigo: str) -> dict | None:
        codigo = codigo.strip()
        p = self.con.execute(
            "SELECT * FROM productos WHERE codigo_barras=? OR codigo_qr=? OR sku=? "
            "OR id IN (SELECT producto_id FROM codigos WHERE codigo=?) LIMIT 1",
            (codigo, codigo, codigo, codigo),
        ).fetchone()
        return self._armar(p) if p else None

    def producto(self, producto_id: int) -> dict | None:
        p = self.con.execute("SELECT * FROM productos WHERE id=?", (producto_id,)).fetchone()
        return self._armar(p) if p else None

    def almacenes(self) -> list[dict]:
        return [dict(a) for a in self.con.execute(
            "SELECT * FROM almacenes WHERE activo=1 ORDER BY id")]

    # ------------------------- captura offline ------------------------------
    def encolar_movimiento(
        self, producto_id: int, tipo: str, cantidad: float,
        almacen_origen_id: int | None = None, almacen_destino_id: int | None = None,
        motivo: str | None = None, observacion: str | None = None,
    ) -> str:
        """Valida localmente y guarda en la cola. Devuelve el uuid_cliente."""
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        if tipo == "ENTRADA" and (almacen_destino_id is None or almacen_origen_id is not None):
            raise ValueError("ENTRADA requiere solo almacen de destino")
        if tipo == "SALIDA" and (almacen_origen_id is None or almacen_destino_id is not None):
            raise ValueError("SALIDA requiere solo almacen de origen")
        if tipo == "TRASLADO":
            if almacen_origen_id is None or almacen_destino_id is None:
                raise ValueError("TRASLADO requiere origen y destino")
            if almacen_origen_id == almacen_destino_id:
                raise ValueError("Origen y destino deben ser distintos")
        if tipo not in ("ENTRADA", "SALIDA", "TRASLADO"):
            raise ValueError("Tipo de movimiento invalido")
        if self.con.execute("SELECT 1 FROM productos WHERE id=?", (producto_id,)).fetchone() is None:
            raise ValueError("Producto desconocido en este dispositivo")
        if tipo in ("SALIDA", "TRASLADO"):
            fila = self._stock_por_almacen(producto_id).get(almacen_origen_id)
            disp = fila["stock_disponible"] if fila else 0.0
            if cantidad > disp + 1e-9:
                raise ValueError(f"Stock disponible insuficiente en el origen ({disp:g})")
        uid = str(uuid.uuid4())
        with self.con:
            self.con.execute(
                "INSERT INTO cola_sync(uuid_cliente, producto_id, tipo_movimiento, cantidad, "
                "almacen_origen_id, almacen_destino_id, motivo, observacion, creado_offline_en) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (uid, producto_id, tipo, cantidad, almacen_origen_id, almacen_destino_id, motivo,
                 observacion, datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
        return uid

    # --------------------------- cola de sync -------------------------------
    def pendientes(self, limite: int = 100) -> list[dict]:
        filas = self.con.execute(
            "SELECT * FROM cola_sync WHERE estado='PENDIENTE' ORDER BY creado_offline_en, rowid LIMIT ?",
            (limite,),
        ).fetchall()
        return [dict(f) for f in filas]

    def resumen_cola(self) -> dict:
        r = {"PENDIENTE": 0, "SINCRONIZADO": 0, "RECHAZADO": 0}
        for f in self.con.execute("SELECT estado, COUNT(*) n FROM cola_sync GROUP BY estado"):
            r[f["estado"]] = f["n"]
        return r

    def marcar_resultado(self, uuid_cliente: str, estado: str, movimiento_id=None, mensaje=None):
        with self.con:
            self.con.execute(
                "UPDATE cola_sync SET estado=?, movimiento_id=?, mensaje_error=? WHERE uuid_cliente=?",
                (estado, movimiento_id, mensaje, uuid_cliente),
            )

    def historial(self, limite: int = 50) -> list[dict]:
        filas = self.con.execute(
            "SELECT c.*, p.nombre AS producto_nombre FROM cola_sync c "
            "LEFT JOIN productos p ON p.id=c.producto_id "
            "ORDER BY c.creado_offline_en DESC, c.rowid DESC LIMIT ?", (limite,)).fetchall()
        return [dict(f) for f in filas]

    def descartar_rechazado(self, uuid_cliente: str) -> None:
        with self.con:
            self.con.execute(
                "DELETE FROM cola_sync WHERE uuid_cliente=? AND estado='RECHAZADO'", (uuid_cliente,))

    def payload_push(self, op: dict) -> dict:
        """Operacion de la cola -> cuerpo JSON que espera POST /sync/push."""
        return {
            "producto_id": op["producto_id"], "tipo_movimiento": op["tipo_movimiento"],
            "cantidad": op["cantidad"], "almacen_origen_id": op["almacen_origen_id"],
            "almacen_destino_id": op["almacen_destino_id"], "motivo": op["motivo"],
            "observacion": op["observacion"], "uuid_cliente": op["uuid_cliente"],
            "creado_offline_en": op["creado_offline_en"],
        }


def a_json(obj) -> str:  # utilidad de depuracion
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)
