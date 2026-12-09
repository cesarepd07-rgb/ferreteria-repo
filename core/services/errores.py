"""Errores de negocio. La API los traduce a HTTP 409/422 con {codigo, mensaje}."""


class ErrorNegocio(Exception):
    codigo = "ERROR_NEGOCIO"
    http_status = 409

    def __init__(self, mensaje: str, codigo: str | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        if codigo:
            self.codigo = codigo


class DatosInvalidos(ErrorNegocio):
    codigo = "DATOS_INVALIDOS"
    http_status = 422


class NoEncontrado(ErrorNegocio):
    codigo = "NO_ENCONTRADO"
    http_status = 404


class StockInsuficiente(ErrorNegocio):
    codigo = "STOCK_INSUFICIENTE"
    http_status = 409
