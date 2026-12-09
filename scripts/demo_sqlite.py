"""Crea una BD SQLite de DEMO con el dataset semilla (4 productos, 2 almacenes).

Sirve para probar la API / la app movil SIN PostgreSQL:
    python -m scripts.demo_sqlite demo.db
    DATABASE_URL=sqlite:///demo.db uvicorn api.main:app --port 8000
NO se usa contra PostgreSQL (alli el esquema ya existe en pgAdmin).
"""
import sys
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from core.models import Almacen, Base, CodigoProducto, InventarioAlmacen, Producto


def crear(ruta: str) -> None:
    eng = create_engine(f"sqlite:///{ruta}")
    Base.metadata.drop_all(eng)
    Base.metadata.create_all(eng)
    with Session(eng) as s:
        s.add_all([
            Almacen(id=5, nombre="Piso de Venta (Mostrador)", tipo="MOSTRADOR",
                    ubicacion_fisica="Planta Baja - Area de Atencion"),
            Almacen(id=6, nombre="Deposito Principal", tipo="DEPOSITO",
                    ubicacion_fisica="Galpon Trasero - Zona A"),
            Producto(id=1, nombre="Cable Nro 12", sku="CAB-12", marca="Cendel",
                     codigo_barras="7591111000012", stock_minimo=Decimal(50),
                     costo_referencial=Decimal("1.50"), precio_unitario=Decimal("2.40")),
            Producto(id=2, nombre='Tubo PVC 1/2"', sku="PVC-12", stock_minimo=Decimal(20),
                     precio_unitario=Decimal("3.10")),
            Producto(id=3, nombre="Esmeril Angular", sku="ESM-01", marca="Bosch",
                     stock_minimo=Decimal(2), precio_unitario=Decimal("65.00")),
            Producto(id=4, nombre="Pintura Caucho", sku="PIN-01", stock_minimo=Decimal(5),
                     precio_unitario=Decimal("28.00")),
            CodigoProducto(producto_id=2, tipo_codigo="FABRICANTE", codigo="FAB-PVC-0012"),
            InventarioAlmacen(producto_id=1, almacen_id=5, tipo_almacen="MOSTRADOR",
                              stock_actual=Decimal(100), stock_reservado=Decimal(10),
                              ubicacion_pasillo="P1-E2"),
            InventarioAlmacen(producto_id=1, almacen_id=6, tipo_almacen="DEPOSITO",
                              stock_actual=Decimal(400), stock_reservado=Decimal(0)),
            InventarioAlmacen(producto_id=3, almacen_id=5, tipo_almacen="MOSTRADOR",
                              stock_actual=Decimal(1), stock_reservado=Decimal(0)),
        ])
        s.commit()
    print(f"BD demo creada en {ruta}")


if __name__ == "__main__":
    crear(sys.argv[1] if len(sys.argv) > 1 else "demo.db")
