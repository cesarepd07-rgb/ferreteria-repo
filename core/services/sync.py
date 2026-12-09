"""Sincronizacion offline: pull incremental y push idempotente."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, DBAPIError
from sqlalchemy.orm import Session

from core.config import settings
from core.models import Almacen, InventarioAlmacen, Producto
from core.schemas import MovimientoCrear
from core.services.errores import ErrorNegocio
from core.services.inventario import registrar_movimiento


def _normalizar(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def pull(session: Session, desde: datetime | None) -> dict:
    """Devuelve lo que cambio desde `desde` (o todo si es None).

    Catalogos pequenos (almacenes) siempre van completos. El cursor devuelto se
    adelanta hacia atras `sync_overlap_segundos` para no perder cambios de
    transacciones que confirmaron justo durante la consulta; el cliente hace
    upsert por id, asi que repetidos son inofensivos.
    """
    cursor = datetime.now(timezone.utc) - timedelta(seconds=settings.sync_overlap_segundos)

    consulta_prod = select(Producto).order_by(Producto.id)
    consulta_inv = select(InventarioAlmacen).order_by(InventarioAlmacen.id)
    if desde is not None:
        desde = _normalizar(desde)
        consulta_prod = consulta_prod.where(
            or_(Producto.actualizado_en.is_(None), Producto.actualizado_en > desde)
        )
        consulta_inv = consulta_inv.where(
            or_(InventarioAlmacen.actualizado_en.is_(None), InventarioAlmacen.actualizado_en > desde)
        )

    return {
        "cursor": cursor,
        "completo": desde is None,
        "almacenes": list(session.scalars(select(Almacen).order_by(Almacen.id))),
        "productos": list(session.scalars(consulta_prod)),
        "inventario": list(session.scalars(consulta_inv)),
    }


def push(
    session: Session,
    dispositivo_id: str,
    operaciones: list[MovimientoCrear],
    usuario_id: int | None,
) -> dict:
    """Aplica las operaciones en el orden recibido; cada una en su SAVEPOINT.

    Una operacion rechazada (p. ej. stock insuficiente por un cambio ocurrido
    mientras el celular estaba offline) NO invalida las demas.
    """
    ahora = datetime.now(timezone.utc)
    resultados: list[dict] = []
    aplicados = duplicados = rechazados = 0

    for op in operaciones:
        op = op.model_copy(update={"dispositivo_id": op.dispositivo_id or dispositivo_id})
        try:
            with session.begin_nested():
                res = registrar_movimiento(session, op, usuario_id, sincronizado_en=ahora)
            if res.duplicado:
                duplicados += 1
                estado = "DUPLICADO"
            else:
                aplicados += 1
                estado = "OK"
            resultados.append(
                {
                    "uuid_cliente": op.uuid_cliente,
                    "estado": estado,
                    "movimiento_id": res.movimiento.id,
                }
            )
        except ErrorNegocio as exc:
            rechazados += 1
            resultados.append(
                {
                    "uuid_cliente": op.uuid_cliente,
                    "estado": "RECHAZADO",
                    "codigo_error": exc.codigo,
                    "mensaje": exc.mensaje,
                }
            )
        except (IntegrityError, DBAPIError) as exc:  # CHECK/UNIQUE/FK de la BD
            rechazados += 1
            resultados.append(
                {
                    "uuid_cliente": op.uuid_cliente,
                    "estado": "RECHAZADO",
                    "codigo_error": "VIOLACION_RESTRICCION_BD",
                    "mensaje": str(getattr(exc, "orig", exc)).splitlines()[0][:300],
                }
            )

    return {
        "resultados": resultados,
        "aplicados": aplicados,
        "duplicados": duplicados,
        "rechazados": rechazados,
    }
