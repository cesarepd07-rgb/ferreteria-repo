"""Fixtures: BD SQLite en memoria con el mismo dataset semilla que PostgreSQL
(4 productos, 2 almacenes: 5=MOSTRADOR, 6=DEPOSITO)."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.main import app
from core.db import get_session
from core.models import Almacen, Base, CodigoProducto, InventarioAlmacen, Producto


@pytest.fixture()
def engine():
    eng = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(eng)
    with sessionmaker(eng)() as s:
        s.add_all(
            [
                Almacen(id=5, nombre="Piso de Venta (Mostrador)", tipo="MOSTRADOR"),
                Almacen(id=6, nombre="Deposito Principal", tipo="DEPOSITO"),
                Producto(id=1, nombre="Cable Nro 12", sku="CAB-12", marca="Cendel",
                         codigo_barras="7591111000012", stock_minimo=Decimal(50),
                         costo_referencial=Decimal("1.50")),
                Producto(id=2, nombre='Tubo PVC 1/2"', sku="PVC-12", stock_minimo=Decimal(20)),
                Producto(id=3, nombre="Esmeril Angular", sku="ESM-01", marca="Bosch",
                         stock_minimo=Decimal(2)),
                Producto(id=4, nombre="Pintura Caucho", sku="PIN-01", stock_minimo=Decimal(5)),
                CodigoProducto(producto_id=2, tipo_codigo="FABRICANTE", codigo="FAB-PVC-0012"),
                InventarioAlmacen(producto_id=1, almacen_id=5, tipo_almacen="MOSTRADOR",
                                  stock_actual=Decimal(100), stock_reservado=Decimal(10)),
                InventarioAlmacen(producto_id=1, almacen_id=6, tipo_almacen="DEPOSITO",
                                  stock_actual=Decimal(400), stock_reservado=Decimal(0)),
                InventarioAlmacen(producto_id=3, almacen_id=5, tipo_almacen="MOSTRADOR",
                                  stock_actual=Decimal(1), stock_reservado=Decimal(0)),
            ]
        )
        s.commit()
    return eng


@pytest.fixture()
def session(engine):
    with sessionmaker(engine, expire_on_commit=False)() as s:
        yield s


@pytest.fixture()
def client(engine):
    Session = sessionmaker(engine, expire_on_commit=False)

    def _get_session():
        s = Session()
        try:
            yield s
            s.commit()
        except Exception:
            s.rollback()
            raise
        finally:
            s.close()

    app.dependency_overrides[get_session] = _get_session
    yield TestClient(app)
    app.dependency_overrides.clear()
