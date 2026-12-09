"""Seeder de historial SINTETICO realista para entrenar/probar el modulo de IA.

Genera, por producto y dia, ventas (SALIDA en el mostrador), traslados
deposito->mostrador y reposiciones (ENTRADA) con lead time, usando SIEMPRE
`registrar_movimiento` (misma logica y restricciones que la aplicacion real).

Patrones incluidos (para que la prediccion tenga "senal" que aprender):
  * estacionalidad semanal (sabado fuerte, domingo cerrado)
  * tendencia suave por producto y ciclo mensual
  * ruido aleatorio y picos de demanda ocasionales (anomalias)
  * quiebres de stock reales cuando la reposicion llega tarde

Uso:
    python -m scripts.seed_historial --dias 180 --productos-extra 30
    python -m scripts.seed_historial --limpiar                 # borra SOLO lo sintetico (sku SEED-*)
    python -m scripts.seed_historial --incluir-existentes      # tambien historial para tus 4 productos
                                                               # (ADVERTENCIA: no reversible con --limpiar)
Los movimientos sinteticos llevan observacion='SEED' y referencia 'SEED-...'.
"""
from __future__ import annotations

import argparse
import math
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from core.config import settings
from core.db import SessionLocal
from core.models import Almacen, InventarioAlmacen, MovimientoInventario, Producto
from core.schemas import MovimientoCrear
from core.services.errores import ErrorNegocio
from core.services.inventario import registrar_movimiento

PREFIJO_SKU = "SEED-"

# (nombre, marca, precio, costo, demanda media diaria, tipo de rotacion)
CATALOGO = [
    ("Cable Nro 14 (metro)", "Cendel", 1.10, 0.70, 25, "rapida"),
    ("Cable Nro 10 (metro)", "Cendel", 2.20, 1.40, 12, "media"),
    ("Tubo PVC 3/4\"", "Pavco", 3.80, 2.50, 9, "media"),
    ("Tubo PVC 2\"", "Pavco", 7.50, 5.00, 4, "media"),
    ("Codo PVC 1/2\"", "Pavco", 0.60, 0.30, 30, "rapida"),
    ("Teflon industrial", "Truper", 0.80, 0.40, 22, "rapida"),
    ("Cinta aislante negra", "3M", 1.20, 0.70, 18, "rapida"),
    ("Tornillo drywall 1\" (caja)", "Fischer", 4.50, 3.00, 6, "media"),
    ("Tornillo hexagonal 1/4 (kg)", "Fischer", 6.00, 4.00, 3, "lenta"),
    ("Clavos 2\" (kg)", "Truper", 3.20, 2.10, 7, "media"),
    ("Taco plastico 8mm (bolsa)", "Fischer", 1.80, 1.00, 14, "rapida"),
    ("Pintura Esmalte Blanco 1gal", "Montana", 24.00, 17.00, 3, "media"),
    ("Pintura Caucho Azul 1gal", "Montana", 21.00, 15.00, 2.5, "media"),
    ("Brocha 3\"", "Condor", 3.00, 1.80, 8, "media"),
    ("Rodillo 9\"", "Condor", 4.20, 2.60, 5, "media"),
    ("Lija al agua #220", "Norton", 0.50, 0.25, 35, "rapida"),
    ("Disco de corte 4 1/2\"", "Bosch", 1.90, 1.10, 16, "rapida"),
    ("Disco de desbaste 7\"", "Bosch", 3.50, 2.20, 4, "lenta"),
    ("Taladro percutor 1/2\"", "Bosch", 78.00, 55.00, 0.4, "lenta"),
    ("Broca concreto 6mm", "Bosch", 1.60, 0.90, 9, "media"),
    ("Martillo uña 16oz", "Stanley", 12.00, 8.00, 0.8, "lenta"),
    ("Alicate universal 8\"", "Stanley", 9.50, 6.00, 1.0, "lenta"),
    ("Destornillador plano 1/4", "Stanley", 3.40, 2.00, 3, "media"),
    ("Llave inglesa 10\"", "Truper", 11.00, 7.00, 0.7, "lenta"),
    ("Candado 40mm", "Yale", 8.00, 5.00, 2, "media"),
    ("Cerradura de embutir", "Yale", 22.00, 15.00, 0.6, "lenta"),
    ("Bisagra 3\" (par)", "Hermex", 2.00, 1.20, 5, "media"),
    ("Interruptor sencillo", "Bticino", 2.80, 1.80, 10, "media"),
    ("Tomacorriente doble", "Bticino", 3.20, 2.00, 10, "media"),
    ("Breaker 20A", "Siemens", 6.50, 4.20, 4, "media"),
    ("Bombillo LED 9W", "Philips", 1.90, 1.10, 28, "rapida"),
    ("Manguera 1/2\" (metro)", "Truper", 1.00, 0.55, 15, "rapida"),
    ("Grifo lavamanos", "Rotoplas", 14.00, 9.00, 1.2, "lenta"),
    ("Silicon transparente", "Pegatanke", 4.20, 2.60, 6, "media"),
    ("Pega epoxica 2 comp.", "Pegatanke", 3.60, 2.20, 5, "media"),
    ("Guantes de seguridad", "Truper", 2.50, 1.40, 7, "media"),
    ("Casco de seguridad", "3M", 8.50, 5.50, 0.9, "lenta"),
    ("Cemento gris (saco)", "Cemex", 11.00, 8.50, 20, "rapida"),
    ("Cabilla 3/8\" (barra)", "Sidor", 9.00, 7.00, 11, "media"),
    ("Pala punta cuadrada", "Truper", 13.00, 9.00, 0.8, "lenta"),
]
FACTOR_SEMANA = [1.00, 1.00, 1.05, 1.05, 1.15, 1.45, 0.0]  # lunes..domingo


def ean13(n: int) -> str:
    base = f"759{n:09d}"
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(base))
    return base + str((10 - s % 10) % 10)


def limpiar(session: Session) -> None:
    ids = list(session.scalars(select(Producto.id).where(Producto.sku.like(f"{PREFIJO_SKU}%"))))
    n_mov = session.execute(
        delete(MovimientoInventario).where(MovimientoInventario.observacion == "SEED")
    ).rowcount
    if ids:
        session.execute(delete(InventarioAlmacen).where(InventarioAlmacen.producto_id.in_(ids)))
        session.execute(delete(Producto).where(Producto.id.in_(ids)))
    session.commit()
    print(f"Eliminados {n_mov} movimientos SEED y {len(ids)} productos sinteticos.")


def crear_productos(session: Session, cuantos: int, rnd: random.Random) -> list[tuple[Producto, float, str]]:
    deptos = [d for (d,) in session.execute(select(Producto.departamento_id).distinct()) if d]
    unidades = [u for (u,) in session.execute(select(Producto.unidad_medida_id).distinct()) if u]
    existentes = set(session.scalars(select(Producto.sku).where(Producto.sku.like(f"{PREFIJO_SKU}%"))))
    nuevos = []
    for i in range(cuantos):
        nombre, marca, precio, costo, demanda, rot = CATALOGO[i % len(CATALOGO)]
        sku = f"{PREFIJO_SKU}{i + 1:04d}"
        if sku in existentes:
            p = session.scalar(select(Producto).where(Producto.sku == sku))
        else:
            p = Producto(
                nombre=nombre if i < len(CATALOGO) else f"{nombre} v{i // len(CATALOGO) + 1}",
                marca=marca, sku=sku, codigo_barras=ean13(i + 1),
                precio_unitario=Decimal(str(precio)), costo_referencial=Decimal(str(costo)),
                stock_minimo=Decimal(max(2, round(demanda * 5))), activo=True,
                departamento_id=rnd.choice(deptos) if deptos else None,
                unidad_medida_id=rnd.choice(unidades) if unidades else None,
            )
            session.add(p)
        nuevos.append((p, demanda * rnd.uniform(0.8, 1.25), rot))
    session.flush()
    return nuevos


def simular_producto(session, p: Producto, demanda_base: float, dias: int, mostrador: Almacen,
                     deposito: Almacen, usuario: int, rnd: random.Random) -> dict:
    lead = rnd.randint(4, 9)            # dias que tarda el proveedor
    pendientes: list[tuple[int, int]] = []  # (dia_llegada, cantidad)
    pendiente_activo = False
    tendencia = rnd.uniform(-0.0006, 0.0014)
    fase = rnd.uniform(0, 2 * math.pi)
    inicio = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=dias)
    cont = {"movs": 0, "ventas": 0, "perdidas": 0}
    n = 0

    def mov(tipo, cant, dia, hora, o=None, d=None, motivo="", ref=""):
        nonlocal n
        n += 1
        registrar_movimiento(
            session,
            MovimientoCrear(producto_id=p.id, tipo_movimiento=tipo, cantidad=Decimal(int(cant)),
                            almacen_origen_id=o, almacen_destino_id=d, motivo=motivo,
                            referencia_documento=f"SEED-{ref}-{p.id}-{n}", observacion="SEED"),
            usuario,
            creado_en=inicio + timedelta(days=dia, hours=hora, minutes=rnd.randint(0, 59)),
        )
        cont["movs"] += 1

    # Stock inicial (ENTRADA fundacional al deposito)
    mov("ENTRADA", max(10, demanda_base * 28), 0, 7, d=deposito.id, motivo="Stock inicial", ref="INI")

    def stock_en(alm_id):
        f = session.scalar(select(InventarioAlmacen).where(
            InventarioAlmacen.producto_id == p.id, InventarioAlmacen.almacen_id == alm_id))
        return int(f.stock_actual) if f else 0

    for dia in range(1, dias):  # el ultimo dia simulado es AYER (sin fechas futuras)
        fecha = inicio + timedelta(days=dia)
        # llegadas de proveedor
        for llegada in [x for x in pendientes if x[0] == dia]:
            mov("ENTRADA", llegada[1], dia, 8, d=deposito.id, motivo="Recepcion de proveedor", ref="OC")
            pendientes.remove(llegada)
            pendiente_activo = False
        factor = FACTOR_SEMANA[fecha.weekday()]
        if factor == 0:
            continue
        ciclo = 1 + 0.12 * math.sin(2 * math.pi * dia / 30 + fase)
        ruido = rnd.lognormvariate(0, 0.35)
        esperado = demanda_base * factor * ciclo * (1 + tendencia * dia) * ruido
        if rnd.random() < 0.012:                       # pico anomalo
            esperado *= rnd.uniform(3, 5)
        total = max(0, round(esperado))
        if total == 0:
            continue
        # reabastecer mostrador desde deposito si no alcanza para el dia
        faltante = total - stock_en(mostrador.id)
        if faltante > 0 and stock_en(deposito.id) > 0:
            mover = min(stock_en(deposito.id), max(faltante, round(demanda_base * 6)))
            mov("TRASLADO", mover, dia, 8, o=deposito.id, d=mostrador.id, motivo="Reposicion de mostrador", ref="TR")
        # ventas del dia: 1-4 transacciones
        partes = rnd.randint(1, min(4, total))
        cortes = sorted(rnd.sample(range(1, total), partes - 1)) if partes > 1 else []
        trozos = [b - a for a, b in zip([0] + cortes, cortes + [total])]
        for k, cant in enumerate(trozos):
            try:
                mov("SALIDA", cant, dia, 9 + k * 2, o=mostrador.id, motivo="Venta", ref="V")
                cont["ventas"] += cant
            except ErrorNegocio:                       # quiebre: venta perdida
                cont["perdidas"] += cant
        # politica de reposicion (punto de reorden)
        disponible = stock_en(mostrador.id) + stock_en(deposito.id)
        if not pendiente_activo and disponible <= demanda_base * (lead + 4):
            if rnd.random() < 0.85:                    # a veces se olvidan de pedir
                pendientes.append((dia + lead + rnd.choice([0, 0, 1, 3]), round(demanda_base * 30)))
                pendiente_activo = True
    return cont


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dias", type=int, default=180)
    ap.add_argument("--productos-extra", type=int, default=30)
    ap.add_argument("--incluir-existentes", action="store_true")
    ap.add_argument("--semilla", type=int, default=42)
    ap.add_argument("--limpiar", action="store_true")
    args = ap.parse_args()

    rnd = random.Random(args.semilla)
    with SessionLocal() as session:
        if args.limpiar:
            return limpiar(session)
        mostrador = session.scalar(select(Almacen).where(Almacen.tipo == "MOSTRADOR", Almacen.activo.is_(True)))
        deposito = session.scalar(select(Almacen).where(Almacen.tipo == "DEPOSITO", Almacen.activo.is_(True)))
        if not (mostrador and deposito):
            raise SystemExit("Se requiere un almacen MOSTRADOR y uno DEPOSITO activos")

        objetivos = crear_productos(session, args.productos_extra, rnd)
        if args.incluir_existentes:
            for p in session.scalars(select(Producto).where(~Producto.sku.like(f"{PREFIJO_SKU}%"), Producto.activo.is_(True))):
                objetivos.append((p, rnd.uniform(2, 15), "media"))
        yadone = set(session.scalars(select(MovimientoInventario.producto_id)
                                     .where(MovimientoInventario.observacion == "SEED").distinct()))
        total_movs = 0
        for p, demanda, _ in objetivos:
            if p.id in yadone:
                print(f"  = {p.nombre}: ya tiene historial SEED (omitido; usa --limpiar para regenerar)")
                continue
            r = simular_producto(session, p, demanda, args.dias, mostrador, deposito,
                                 settings.default_usuario_id, rnd)
            session.commit()
            total_movs += r["movs"]
            print(f"  + {p.nombre:<34} demanda~{demanda:5.1f}/dia  movs={r['movs']:>4}  "
                  f"vendido={r['ventas']:>5}  perdido por quiebre={r['perdidas']}")
        print(f"\nListo: {total_movs} movimientos sinteticos en {args.dias} dias.")


if __name__ == "__main__":
    main()
