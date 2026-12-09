"""Contratos Pydantic (entrada/salida de la API). Son el contrato oficial que
consumen la WebApp Reflex y la app movil Flet."""
from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer

# Las cantidades viajan como numero JSON (no como texto) para simplificar a los clientes.
Cantidad = Annotated[
    Decimal, PlainSerializer(lambda v: float(v), return_type=float, when_used="json")
]

TipoMovimiento = Literal["ENTRADA", "SALIDA", "TRASLADO"]
NivelStock = Literal["SIN_STOCK", "BAJO", "OK"]


class _Salida(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ----------------------------- Catalogo --------------------------------------
class CodigoOut(_Salida):
    tipo_codigo: str
    codigo: str
    factor_conversion: Cantidad | None = None


class StockAlmacenOut(_Salida):
    almacen_id: int
    almacen_nombre: str | None = None
    tipo_almacen: str
    stock_actual: Cantidad
    stock_reservado: Cantidad
    stock_disponible: Cantidad
    ubicacion_pasillo: str | None = None


class ProductoOut(_Salida):
    id: int
    nombre: str
    descripcion: str | None = None
    sku: str | None = None
    marca: str | None = None
    codigo_barras: str | None = None
    codigo_qr: str | None = None
    precio_unitario: Cantidad | None = None
    stock_minimo: Cantidad | None = None
    departamento_id: int | None = None
    unidad_medida_id: int | None = None
    activo: bool = True
    # Agregados de stock (suma de todos los almacenes)
    stock_total: Cantidad = Decimal(0)
    stock_reservado_total: Cantidad = Decimal(0)
    stock_disponible: Cantidad = Decimal(0)
    # Semaforo calculado por la API (distinto de estado_reposicion de la vista SQL)
    nivel_stock: NivelStock = "OK"


class ProductoDetalleOut(ProductoOut):
    codigos: list[CodigoOut] = []
    stock_por_almacen: list[StockAlmacenOut] = []


class ProductosPagina(BaseModel):
    total: int
    items: list[ProductoOut]


class AlmacenOut(_Salida):
    id: int
    nombre: str
    tipo: str
    ubicacion_fisica: str | None = None
    activo: bool = True


# --------------------------- Movimientos -------------------------------------
class MovimientoCrear(BaseModel):
    producto_id: int
    tipo_movimiento: TipoMovimiento
    cantidad: Decimal = Field(gt=0)
    almacen_origen_id: int | None = None
    almacen_destino_id: int | None = None
    costo_unitario: Decimal | None = Field(default=None, ge=0)
    referencia_documento: str | None = Field(default=None, max_length=120)
    motivo: str | None = Field(default=None, max_length=200)
    observacion: str | None = None
    # Solo los clientes offline lo envian (idempotencia).
    uuid_cliente: uuid.UUID | None = None
    dispositivo_id: str | None = Field(default=None, max_length=80)
    creado_offline_en: datetime | None = None


class MovimientoOut(_Salida):
    id: int
    producto_id: int
    almacen_origen_id: int | None = None
    almacen_destino_id: int | None = None
    tipo_movimiento: str
    cantidad: Cantidad
    costo_unitario: Cantidad | None = None
    referencia_documento: str | None = None
    motivo: str | None = None
    observacion: str | None = None
    usuario_id: int | None = None
    creado_en: datetime | None = None
    uuid_cliente: uuid.UUID | None = None


class MovimientoResultado(BaseModel):
    movimiento: MovimientoOut
    duplicado: bool = False


class ErrorOut(BaseModel):
    codigo: str
    mensaje: str


# ------------------------------ Sync -----------------------------------------
class ProductoSync(_Salida):
    id: int
    nombre: str
    descripcion: str | None = None
    sku: str | None = None
    marca: str | None = None
    codigo_barras: str | None = None
    codigo_qr: str | None = None
    precio_unitario: Cantidad | None = None
    stock_minimo: Cantidad | None = None
    departamento_id: int | None = None
    unidad_medida_id: int | None = None
    activo: bool = True
    actualizado_en: datetime | None = None
    codigos: list[CodigoOut] = []


class InventarioSync(_Salida):
    id: int
    producto_id: int
    almacen_id: int
    tipo_almacen: str
    stock_actual: Cantidad
    stock_reservado: Cantidad
    ubicacion_pasillo: str | None = None
    actualizado_en: datetime | None = None


class PullResponse(BaseModel):
    # Guardar y enviar como ?desde= en la proxima sincronizacion.
    cursor: datetime
    completo: bool  # True si fue una descarga inicial (sin ?desde=)
    almacenes: list[AlmacenOut]
    productos: list[ProductoSync]
    inventario: list[InventarioSync]


class PushRequest(BaseModel):
    dispositivo_id: str = Field(max_length=80)
    operaciones: list[MovimientoCrear] = Field(max_length=500)


class PushItemResultado(BaseModel):
    uuid_cliente: uuid.UUID | None
    estado: Literal["OK", "DUPLICADO", "RECHAZADO"]
    movimiento_id: int | None = None
    codigo_error: str | None = None
    mensaje: str | None = None


class PushResponse(BaseModel):
    resultados: list[PushItemResultado]
    aplicados: int
    duplicados: int
    rechazados: int
