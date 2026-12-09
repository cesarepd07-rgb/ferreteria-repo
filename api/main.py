"""Backend compartido (FastAPI). Ejecutar:  uvicorn api.main:app --reload --port 8000"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routers import catalogo, movimientos, sync
from core.services.errores import ErrorNegocio

app = FastAPI(
    title="Ferreteria Multirrubro - API",
    version="0.1.0",
    description="Catalogo, stock, movimientos y sincronizacion offline.",
)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)


@app.exception_handler(ErrorNegocio)
async def manejar_error_negocio(_: Request, exc: ErrorNegocio):
    return JSONResponse(
        status_code=exc.http_status, content={"codigo": exc.codigo, "mensaje": exc.mensaje}
    )


@app.get("/health", tags=["sistema"])
def health():
    return {"estado": "ok"}


app.include_router(catalogo.router)
app.include_router(movimientos.router)
app.include_router(sync.router)
