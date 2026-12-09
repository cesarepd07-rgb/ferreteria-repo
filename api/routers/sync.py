from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from api.deps import usuario_actual
from core.db import get_session
from core.schemas import PullResponse, PushRequest, PushResponse
from core.services import sync as svc

router = APIRouter(prefix="/sync", tags=["sync-movil"])


@router.get("/pull", response_model=PullResponse)
def pull(
    desde: datetime | None = Query(
        default=None, description="Cursor devuelto por el pull anterior. Omitir = descarga inicial."
    ),
    session: Session = Depends(get_session),
):
    return svc.pull(session, desde)


@router.post("/push", response_model=PushResponse)
def push(
    datos: PushRequest,
    session: Session = Depends(get_session),
    usuario_id: int = Depends(usuario_actual),
):
    return svc.push(session, datos.dispositivo_id, datos.operaciones, usuario_id)
