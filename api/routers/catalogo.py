from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.db import get_session
from core.schemas import AlmacenOut, ProductoDetalleOut, ProductosPagina
from core.services import inventario as svc

router = APIRouter(tags=["catalogo"])


@router.get("/catalogo/productos", response_model=ProductosPagina)
def listar_productos(
    q: str | None = Query(default=None, description="Texto libre: nombre, SKU, marca, codigos"),
    nivel: Literal["SIN_STOCK", "BAJO", "OK"] | None = None,
    incluir_inactivos: bool = False,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
):
    total, items = svc.buscar_productos(
        session, q, solo_activos=not incluir_inactivos, nivel=nivel, limit=limit, offset=offset
    )
    return {"total": total, "items": items}


@router.get("/catalogo/productos/{producto_id}", response_model=ProductoDetalleOut)
def detalle_producto(producto_id: int, session: Session = Depends(get_session)):
    return svc.obtener_producto_detalle(session, producto_id)


@router.get("/catalogo/codigo/{codigo}", response_model=ProductoDetalleOut)
def producto_por_codigo(codigo: str, session: Session = Depends(get_session)):
    """Busqueda exacta para escaner (barras / QR / SKU / codigos_producto)."""
    return svc.buscar_por_codigo(session, codigo)


@router.get("/inventario/almacenes", response_model=list[AlmacenOut])
def listar_almacenes(session: Session = Depends(get_session)):
    return svc.listar_almacenes(session)
