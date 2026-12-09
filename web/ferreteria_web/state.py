"""Estado de la WebApp (Reflex). Cada accion llama a la API compartida."""
from typing import TypedDict

import reflex as rx

from ferreteria_web import api_client as api


class ProductoFila(TypedDict):
    id: int
    nombre: str
    sku: str
    marca: str
    stock_total: str
    stock_disponible: str
    stock_minimo: str
    nivel_stock: str


class MovimientoFila(TypedDict):
    id: int
    fecha: str
    tipo: str
    producto: str
    cantidad: str
    detalle: str


def _fmt(n) -> str:
    return "-" if n is None else f"{n:g}"


class InventarioState(rx.State):
    # --- listado ---
    productos: list[ProductoFila] = []
    total: int = 0
    q: str = ""
    nivel: str = "TODOS"
    cargando: bool = False
    error: str = ""
    n_sin_stock: int = 0
    n_bajo: int = 0

    # --- movimiento ---
    producto_sel: str = ""          # "id - nombre"
    tipo: str = "ENTRADA"
    almacen_origen: str = ""        # "id - nombre"
    almacen_destino: str = ""
    cantidad: str = ""
    motivo: str = ""
    almacenes: list[str] = []
    opciones_producto: list[str] = []
    movimientos: list[MovimientoFila] = []
    mensaje_ok: str = ""
    mensaje_error: str = ""

    # setters explicitos (contrato estable entre versiones de Reflex)
    @rx.event
    def set_q(self, v: str):
        self.q = v

    @rx.event
    def set_nivel(self, v: str):
        self.nivel = v

    @rx.event
    def set_producto_sel(self, v: str):
        self.producto_sel = v

    @rx.event
    def set_tipo(self, v: str):
        self.tipo = v

    @rx.event
    def set_almacen_origen(self, v: str):
        self.almacen_origen = v

    @rx.event
    def set_almacen_destino(self, v: str):
        self.almacen_destino = v

    @rx.event
    def set_cantidad(self, v: str):
        self.cantidad = v

    @rx.event
    def set_motivo(self, v: str):
        self.motivo = v

    # --- acciones ---
    @rx.event
    async def cargar_inventario(self):
        self.cargando, self.error = True, ""
        yield
        try:
            nivel = "" if self.nivel == "TODOS" else self.nivel
            datos = await api.listar_productos(self.q.strip(), nivel)
            todos = await api.listar_productos("", "", 500) if (self.q or nivel) else datos
            self.total = datos["total"]
            self.productos = [
                {"id": p["id"], "nombre": p["nombre"], "sku": p["sku"] or "", "marca": p["marca"] or "",
                 "stock_total": _fmt(p["stock_total"]), "stock_disponible": _fmt(p["stock_disponible"]),
                 "stock_minimo": _fmt(p["stock_minimo"]), "nivel_stock": p["nivel_stock"]}
                for p in datos["items"]
            ]
            self.n_sin_stock = sum(1 for p in todos["items"] if p["nivel_stock"] == "SIN_STOCK")
            self.n_bajo = sum(1 for p in todos["items"] if p["nivel_stock"] == "BAJO")
        except api.ErrorApi as exc:
            self.error = exc.mensaje
        finally:
            self.cargando = False

    @rx.event
    async def cargar_movimientos_pagina(self):
        self.mensaje_error = ""
        try:
            alms = await api.listar_almacenes()
            self.almacenes = [f"{a['id']} - {a['nombre']}" for a in alms]
            prods = await api.listar_productos("", "", 500)
            self.opciones_producto = [f"{p['id']} - {p['nombre']}" for p in prods["items"]]
            nombres = {p["id"]: p["nombre"] for p in prods["items"]}
            movs = await api.listar_movimientos(30)
            self.movimientos = [
                {"id": m["id"], "fecha": (m["creado_en"] or "")[:16].replace("T", " "),
                 "tipo": m["tipo_movimiento"], "producto": nombres.get(m["producto_id"], str(m["producto_id"])),
                 "cantidad": _fmt(m["cantidad"]),
                 "detalle": f"{m['almacen_origen_id'] or '-'} -> {m['almacen_destino_id'] or '-'}"}
                for m in movs
            ]
        except api.ErrorApi as exc:
            self.mensaje_error = exc.mensaje

    @rx.event
    async def registrar(self):
        self.mensaje_ok, self.mensaje_error = "", ""
        try:
            if not self.producto_sel:
                raise api.ErrorApi("Selecciona un producto")
            cantidad = float(self.cantidad.replace(",", "."))
            cuerpo = {
                "producto_id": int(self.producto_sel.split(" - ")[0]),
                "tipo_movimiento": self.tipo,
                "cantidad": cantidad,
                "motivo": self.motivo or None,
            }
            if self.tipo in ("SALIDA", "TRASLADO"):
                cuerpo["almacen_origen_id"] = int(self.almacen_origen.split(" - ")[0]) if self.almacen_origen else None
            if self.tipo in ("ENTRADA", "TRASLADO"):
                cuerpo["almacen_destino_id"] = int(self.almacen_destino.split(" - ")[0]) if self.almacen_destino else None
            await api.crear_movimiento(cuerpo)
            self.mensaje_ok = "Movimiento registrado y stock actualizado"
            self.cantidad, self.motivo = "", ""
        except ValueError:
            self.mensaje_error = "Cantidad invalida"
        except api.ErrorApi as exc:
            self.mensaje_error = exc.mensaje
        yield InventarioState.cargar_movimientos_pagina
