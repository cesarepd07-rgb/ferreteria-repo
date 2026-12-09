"""Modelos SQLAlchemy 2.0 que reflejan el esquema REAL de PostgreSQL.

Solo se mapean las tablas del Bloque 1. Los CHECK viven en la base de datos
(no se duplican aqui); la validacion de negocio esta en core/services.
Las columnas uuid_cliente, dispositivo_id, creado_offline_en y sincronizado_en
requieren ejecutar sql/01_alter_sync_offline.sql.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Valores permitidos por los CHECK existentes (fuente unica para validar en Python).
TIPOS_ALMACEN = ("MOSTRADOR", "DEPOSITO", "TRANSITO", "OTRO")
TIPOS_MOVIMIENTO = ("ENTRADA", "SALIDA", "TRASLADO")
TIPOS_CODIGO = ("BARRAS", "QR", "FABRICANTE", "INTERNO")


class Base(DeclarativeBase):
    pass


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200))
    descripcion: Mapped[str | None] = mapped_column(Text)
    precio_unitario: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    costo_referencial: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    departamento_id: Mapped[int | None] = mapped_column(Integer)
    unidad_medida_id: Mapped[int | None] = mapped_column(Integer)
    codigo_barras: Mapped[str | None] = mapped_column(String(80))
    codigo_qr: Mapped[str | None] = mapped_column(String(200))
    sku: Mapped[str | None] = mapped_column(String(80))
    marca: Mapped[str | None] = mapped_column(String(100))
    stock_minimo: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    actualizado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    codigos: Mapped[list[CodigoProducto]] = relationship(
        back_populates="producto", lazy="selectin"
    )


class CodigoProducto(Base):
    """Codigos alternos (barras, QR, fabricante, interno) de un producto."""

    __tablename__ = "codigos_producto"

    producto_id: Mapped[int] = mapped_column(
        ForeignKey("productos.id"), primary_key=True
    )
    tipo_codigo: Mapped[str] = mapped_column(String(20), primary_key=True)
    codigo: Mapped[str] = mapped_column(String(200), primary_key=True)
    factor_conversion: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))

    producto: Mapped[Producto] = relationship(back_populates="codigos")


class Almacen(Base):
    __tablename__ = "almacenes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    tipo: Mapped[str] = mapped_column(String(20))
    ubicacion_fisica: Mapped[str | None] = mapped_column(String(200))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)


class InventarioAlmacen(Base):
    """Stock de un producto en un almacen.

    En BD: UNIQUE (producto_id, tipo_almacen) y stock_reservado <= stock_actual.
    """

    __tablename__ = "inventario_almacen"
    __table_args__ = (UniqueConstraint("producto_id", "tipo_almacen"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id"))
    almacen_id: Mapped[int] = mapped_column(ForeignKey("almacenes.id"))
    tipo_almacen: Mapped[str] = mapped_column(String(20))
    stock_actual: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=0)
    stock_reservado: Mapped[Decimal] = mapped_column(Numeric(14, 3), default=0)
    ubicacion_pasillo: Mapped[str | None] = mapped_column(String(100))
    actualizado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class MovimientoInventario(Base):
    __tablename__ = "movimientos_inventario"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id"))
    almacen_origen_id: Mapped[int | None] = mapped_column(ForeignKey("almacenes.id"))
    almacen_destino_id: Mapped[int | None] = mapped_column(ForeignKey("almacenes.id"))
    tipo_movimiento: Mapped[str] = mapped_column(String(20))
    cantidad: Mapped[Decimal] = mapped_column(Numeric(14, 3))
    costo_unitario: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    referencia_documento: Mapped[str | None] = mapped_column(String(120))
    motivo: Mapped[str | None] = mapped_column(String(200))
    observacion: Mapped[str | None] = mapped_column(Text)
    usuario_id: Mapped[int | None] = mapped_column(Integer)
    creado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # --- columnas de sincronizacion offline (sql/01_alter_sync_offline.sql) ---
    uuid_cliente: Mapped[uuid.UUID | None] = mapped_column(Uuid, unique=True)
    dispositivo_id: Mapped[str | None] = mapped_column(String(80))
    creado_offline_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sincronizado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
