from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from api.deps import usuario_actual
from core.db import get_session
from core.schemas import MovimientoCrear, MovimientoOut, MovimientoResultado
from core.services import inventario as svc

router = APIRouter(prefix="/inventario", tags=["movimientos"])


@router.post("/movimientos", response_model=MovimientoResultado, status_code=201)
def crear_movimiento(
    datos: MovimientoCrear,
    response: Response,
    session: Session = Depends(get_session),
    usuario_id: int = Depends(usuario_actual),
):
    res = svc.registrar_movimiento(session, datos, usuario_id)
    if res.duplicado:
        response.status_code = status.HTTP_200_OK
    return {"movimiento": res.movimiento, "duplicado": res.duplicado}


@router.get("/movimientos", response_model=list[MovimientoOut])
def listar_movimientos(
    producto_id: int | None = None,
    tipo: Literal["ENTRADA", "SALIDA", "TRASLADO"] | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    session: Session = Depends(get_session),
):
    return svc.listar_movimientos(session, producto_id=producto_id, tipo=tipo, limit=limit)
