"""Servicios de catalogo, stock y movimientos de inventario.

Regla de oro: NINGUN cliente (web o movil) escribe stock directamente.
Todo cambio de stock pasa por `registrar_movimiento`, que dentro de la MISMA
transaccion inserta el movimiento y actualiza `inventario_almacen`.
"""
from __future__ import annotations

import uuid as uuidlib
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from sqlalchemy import and_, exists, func, or_, select
from sqlalchemy.orm import Session

from core.models import (
    Almacen,
    CodigoProducto,
    InventarioAlmacen,
    MovimientoInventario,
    Producto,
)
from core.schemas import MovimientoCrear
from core.services.errores import DatosInvalidos, ErrorNegocio, NoEncontrado, StockInsuficiente

CERO = Decimal(0)


# =============================================================================
# Consultas de catalogo
# =============================================================================
def nivel_stock(total: Decimal, disponible: Decimal, minimo: Decimal | None) -> str:
    """Semaforo para UI. Para reglas de IA se usara alertas_inventario."""
    if total <= 0 or disponible <= 0:
        return "SIN_STOCK"
    if minimo is not None and disponible <= minimo:
        return "BAJO"
    return "OK"


def _filtro_texto(q: str):
    """Cada palabra debe aparecer en algun campo (AND entre palabras, OR entre campos)."""
    condiciones = []
    for token in q.split():
        patron = f"%{token}%"
        condiciones.append(
            or_(
                Producto.nombre.ilike(patron),
                Producto.descripcion.ilike(patron),
                Producto.sku.ilike(patron),
                Producto.marca.ilike(patron),
                Producto.codigo_barras.ilike(patron),
                Producto.codigo_qr.ilike(patron),
                exists().where(
                    and_(
                        CodigoProducto.producto_id == Producto.id,
                        CodigoProducto.codigo.ilike(patron),
                    )
                ),
            )
        )
    return and_(*condiciones) if condiciones else None


def _fila_a_dict(p: Producto, total, reservado) -> dict:
    total = Decimal(total or 0)
    reservado = Decimal(reservado or 0)
    disponible = total - reservado
    return {
        "id": p.id,
        "nombre": p.nombre,
        "descripcion": p.descripcion,
        "sku": p.sku,
        "marca": p.marca,
        "codigo_barras": p.codigo_barras,
        "codigo_qr": p.codigo_qr,
        "precio_unitario": p.precio_unitario,
        "stock_minimo": p.stock_minimo,
        "departamento_id": p.departamento_id,
        "unidad_medida_id": p.unidad_medida_id,
        "activo": p.activo,
        "stock_total": total,
        "stock_reservado_total": reservado,
        "stock_disponible": disponible,
        "nivel_stock": nivel_stock(total, disponible, p.stock_minimo),
    }


def buscar_productos(
    session: Session,
    q: str | None = None,
    *,
    solo_activos: bool = True,
    nivel: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[int, list[dict]]:
    """Busqueda de catalogo con stock agregado. Devuelve (total, items)."""
    stock = (
        select(
            InventarioAlmacen.producto_id.label("pid"),
            func.coalesce(func.sum(InventarioAlmacen.stock_actual), 0).label("total"),
            func.coalesce(func.sum(InventarioAlmacen.stock_reservado), 0).label("reservado"),
        )
        .group_by(InventarioAlmacen.producto_id)
        .subquery()
    )
    consulta = select(
        Producto, func.coalesce(stock.c.total, 0), func.coalesce(stock.c.reservado, 0)
    ).outerjoin(stock, stock.c.pid == Producto.id)

    if solo_activos:
        consulta = consulta.where(Producto.activo.is_(True))
    if q and q.strip():
        consulta = consulta.where(_filtro_texto(q.strip()))
    consulta = consulta.order_by(Producto.nombre, Producto.id)

    # El filtro por nivel depende de un calculo; se aplica en Python tras la consulta.
    filas = [_fila_a_dict(p, t, r) for p, t, r in session.execute(consulta).all()]
    if nivel:
        filas = [f for f in filas if f["nivel_stock"] == nivel]
    return len(filas), filas[offset : offset + limit]


def obtener_producto_detalle(session: Session, producto_id: int) -> dict:
    p = session.get(Producto, producto_id)
    if p is None:
        raise NoEncontrado(f"Producto {producto_id} no existe")
    return _detalle(session, p)


def buscar_por_codigo(session: Session, codigo: str) -> dict:
    """Busqueda EXACTA para escaneo: barras, QR, SKU o codigos_producto."""
    codigo = codigo.strip()
    pid = session.scalar(
        select(Producto.id)
        .where(
            or_(
                Producto.codigo_barras == codigo,
                Producto.codigo_qr == codigo,
                Producto.sku == codigo,
                exists().where(
                    and_(
                        CodigoProducto.producto_id == Producto.id,
                        CodigoProducto.codigo == codigo,
                    )
                ),
            )
        )
        .limit(1)
    )
    if pid is None:
        raise NoEncontrado(f"Ningun producto con codigo '{codigo}'")
    return obtener_producto_detalle(session, pid)


def _detalle(session: Session, p: Producto) -> dict:
    filas = session.execute(
        select(InventarioAlmacen, Almacen.nombre)
        .join(Almacen, Almacen.id == InventarioAlmacen.almacen_id)
        .where(InventarioAlmacen.producto_id == p.id)
        .order_by(Almacen.id)
    ).all()
    por_almacen = [
        {
            "almacen_id": inv.almacen_id,
            "almacen_nombre": nombre,
            "tipo_almacen": inv.tipo_almacen,
            "stock_actual": inv.stock_actual,
            "stock_reservado": inv.stock_reservado,
            "stock_disponible": inv.stock_actual - inv.stock_reservado,
            "ubicacion_pasillo": inv.ubicacion_pasillo,
        }
        for inv, nombre in filas
    ]
    total = sum((Decimal(f["stock_actual"]) for f in por_almacen), CERO)
    reservado = sum((Decimal(f["stock_reservado"]) for f in por_almacen), CERO)
    datos = _fila_a_dict(p, total, reservado)
    datos["codigos"] = list(p.codigos)
    datos["stock_por_almacen"] = por_almacen
    return datos


def listar_almacenes(session: Session, solo_activos: bool = True) -> list[Almacen]:
    consulta = select(Almacen).order_by(Almacen.id)
    if solo_activos:
        consulta = consulta.where(Almacen.activo.is_(True))
    return list(session.scalars(consulta))


def listar_movimientos(
    session: Session,
    *,
    producto_id: int | None = None,
    tipo: str | None = None,
    limit: int = 50,
) -> list[MovimientoInventario]:
    consulta = select(MovimientoInventario)
    if producto_id:
        consulta = consulta.where(MovimientoInventario.producto_id == producto_id)
    if tipo:
        consulta = consulta.where(MovimientoInventario.tipo_movimiento == tipo)
    consulta = consulta.order_by(
        MovimientoInventario.creado_en.desc(), MovimientoInventario.id.desc()
    ).limit(limit)
    return list(session.scalars(consulta))


# =============================================================================
# Movimientos (escritura atomica)
# =============================================================================
@dataclass
class ResultadoMovimiento:
    movimiento: MovimientoInventario
    duplicado: bool = False


def _validar_forma(d: MovimientoCrear) -> None:
    o, t = d.almacen_origen_id, d.almacen_destino_id
    if d.tipo_movimiento == "ENTRADA":
        if t is None or o is not None:
            raise DatosInvalidos("ENTRADA requiere solo almacen_destino_id")
    elif d.tipo_movimiento == "SALIDA":
        if o is None or t is not None:
            raise DatosInvalidos("SALIDA requiere solo almacen_origen_id")
    elif d.tipo_movimiento == "TRASLADO":
        if o is None or t is None:
            raise DatosInvalidos("TRASLADO requiere almacen_origen_id y almacen_destino_id")
        if o == t:
            raise DatosInvalidos("El almacen de origen y destino deben ser distintos")


def _almacen_activo(session: Session, almacen_id: int) -> Almacen:
    a = session.get(Almacen, almacen_id)
    if a is None:
        raise NoEncontrado(f"Almacen {almacen_id} no existe")
    if not a.activo:
        raise DatosInvalidos(f"Almacen {almacen_id} esta inactivo")
    return a


def _fila_bloqueada(session: Session, producto_id: int, almacen_id: int):
    """Fila de inventario con bloqueo de escritura (SELECT ... FOR UPDATE)."""
    return session.scalar(
        select(InventarioAlmacen)
        .where(
            InventarioAlmacen.producto_id == producto_id,
            InventarioAlmacen.almacen_id == almacen_id,
        )
        .with_for_update()
    )


def _sumar(session: Session, producto: Producto, almacen: Almacen, cantidad: Decimal) -> None:
    fila = _fila_bloqueada(session, producto.id, almacen.id)
    if fila is None:
        # UNIQUE (producto_id, tipo_almacen): error legible en vez de IntegrityError.
        choque = session.scalar(
            select(InventarioAlmacen).where(
                InventarioAlmacen.producto_id == producto.id,
                InventarioAlmacen.tipo_almacen == almacen.tipo,
            )
        )
        if choque is not None:
            raise ErrorNegocio(
                f"El producto {producto.id} ya tiene stock en otro almacen de tipo "
                f"{almacen.tipo} (almacen {choque.almacen_id}); el esquema permite uno por tipo",
                codigo="ALMACEN_TIPO_DUPLICADO",
            )
        fila = InventarioAlmacen(
            producto_id=producto.id,
            almacen_id=almacen.id,
            tipo_almacen=almacen.tipo,
            stock_actual=CERO,
            stock_reservado=CERO,
        )
        session.add(fila)
    fila.stock_actual = Decimal(fila.stock_actual or 0) + cantidad
    fila.actualizado_en = func.now()


def _restar(session: Session, producto: Producto, almacen: Almacen, cantidad: Decimal) -> None:
    fila = _fila_bloqueada(session, producto.id, almacen.id)
    actual = Decimal(fila.stock_actual or 0) if fila else CERO
    reservado = Decimal(fila.stock_reservado or 0) if fila else CERO
    disponible = actual - reservado
    if fila is None or cantidad > disponible:
        raise StockInsuficiente(
            f"Stock disponible insuficiente de '{producto.nombre}' en {almacen.nombre}: "
            f"disponible {disponible}, solicitado {cantidad}"
        )
    fila.stock_actual = actual - cantidad
    fila.actualizado_en = func.now()


def registrar_movimiento(
    session: Session,
    datos: MovimientoCrear,
    usuario_id: int | None,
    *,
    creado_en: datetime | None = None,
    sincronizado_en: datetime | None = None,
) -> ResultadoMovimiento:
    """Registra un movimiento y actualiza el stock en la misma transaccion.

    - Idempotente si `datos.uuid_cliente` ya existe: devuelve el original.
    - No hace commit: lo hace quien llama (dependencia de la API o savepoint del sync).
    - `creado_en` solo lo usa el seeder para historial retroactivo.
    """
    if datos.uuid_cliente is not None:
        previo = session.scalar(
            select(MovimientoInventario).where(
                MovimientoInventario.uuid_cliente == datos.uuid_cliente
            )
        )
        if previo is not None:
            return ResultadoMovimiento(previo, duplicado=True)

    _validar_forma(datos)
    producto = session.get(Producto, datos.producto_id)
    if producto is None:
        raise NoEncontrado(f"Producto {datos.producto_id} no existe")
    if not producto.activo:
        raise DatosInvalidos(f"Producto {producto.id} esta inactivo")

    origen = _almacen_activo(session, datos.almacen_origen_id) if datos.almacen_origen_id else None
    destino = (
        _almacen_activo(session, datos.almacen_destino_id) if datos.almacen_destino_id else None
    )

    # Bloqueo en orden de id para evitar deadlocks entre traslados cruzados.
    if datos.tipo_movimiento == "TRASLADO":
        for alm in sorted((origen, destino), key=lambda a: a.id):
            _fila_bloqueada(session, producto.id, alm.id)

    if datos.tipo_movimiento in ("SALIDA", "TRASLADO"):
        _restar(session, producto, origen, datos.cantidad)
    if datos.tipo_movimiento in ("ENTRADA", "TRASLADO"):
        _sumar(session, producto, destino, datos.cantidad)

    costo = datos.costo_unitario
    if costo is None and datos.tipo_movimiento == "ENTRADA":
        costo = producto.costo_referencial

    mov = MovimientoInventario(
        producto_id=producto.id,
        almacen_origen_id=datos.almacen_origen_id,
        almacen_destino_id=datos.almacen_destino_id,
        tipo_movimiento=datos.tipo_movimiento,
        cantidad=datos.cantidad,
        costo_unitario=costo,
        referencia_documento=datos.referencia_documento,
        motivo=datos.motivo,
        observacion=datos.observacion,
        usuario_id=usuario_id,
        uuid_cliente=datos.uuid_cliente,
        dispositivo_id=datos.dispositivo_id,
        creado_offline_en=datos.creado_offline_en,
        sincronizado_en=sincronizado_en,
    )
    if creado_en is not None:
        mov.creado_en = creado_en
    session.add(mov)
    session.flush()  # asigna id y valida CHECK/UNIQUE de la BD aqui mismo
    return ResultadoMovimiento(mov)


def nuevo_uuid() -> uuidlib.UUID:
    return uuidlib.uuid4()
