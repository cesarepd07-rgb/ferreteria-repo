"""WebApp administrativa (Reflex). Ejecutar:  cd web && reflex run
Variables: API_URL (por defecto http://localhost:8000), USUARIO_ID (por defecto 1)."""
import reflex as rx

from ferreteria_web.state import InventarioState, MovimientoFila, ProductoFila


def barra_navegacion() -> rx.Component:
    return rx.hstack(
        rx.heading("Ferreteria Multirrubro", size="5"),
        rx.spacer(),
        rx.link("Inventario", href="/"),
        rx.link("Movimientos", href="/movimientos"),
        padding="0.8em 1.5em", border_bottom="1px solid var(--gray-5)", width="100%",
        align="center", spacing="5",
    )


def kpi(titulo: str, valor, color: str) -> rx.Component:
    return rx.card(
        rx.vstack(rx.text(titulo, size="2", color_scheme="gray"),
                  rx.heading(valor, size="7", color_scheme=color), spacing="1"),
        min_width="170px",
    )


def badge_nivel(nivel) -> rx.Component:
    return rx.badge(
        rx.match(nivel, ("OK", "OK"), ("BAJO", "Stock bajo"), "Sin stock"),
        color_scheme=rx.match(nivel, ("OK", "green"), ("BAJO", "orange"), "red"),
    )


def fila_producto(p: ProductoFila) -> rx.Component:
    return rx.table.row(
        rx.table.cell(p["nombre"]), rx.table.cell(p["sku"]), rx.table.cell(p["marca"]),
        rx.table.cell(p["stock_total"]), rx.table.cell(p["stock_disponible"]),
        rx.table.cell(p["stock_minimo"]), rx.table.cell(badge_nivel(p["nivel_stock"])),
    )


def pagina_inventario() -> rx.Component:
    return rx.vstack(
        barra_navegacion(),
        rx.vstack(
            rx.heading("Control de inventario", size="6"),
            rx.hstack(
                kpi("Productos", InventarioState.total, "blue"),
                kpi("Sin stock", InventarioState.n_sin_stock, "red"),
                kpi("Stock bajo", InventarioState.n_bajo, "orange"),
                spacing="4", wrap="wrap",
            ),
            rx.hstack(
                rx.input(placeholder="Buscar por nombre, SKU, marca o codigo...", value=InventarioState.q,
                         on_change=InventarioState.set_q, width="360px"),
                rx.select(["TODOS", "OK", "BAJO", "SIN_STOCK"], value=InventarioState.nivel,
                          on_change=InventarioState.set_nivel),
                rx.button("Buscar", on_click=InventarioState.cargar_inventario, loading=InventarioState.cargando),
                spacing="3",
            ),
            rx.cond(InventarioState.error != "", rx.callout(InventarioState.error, color_scheme="red", icon="triangle_alert")),
            rx.table.root(
                rx.table.header(rx.table.row(
                    *[rx.table.column_header_cell(h) for h in
                      ("Producto", "SKU", "Marca", "Stock total", "Disponible", "Minimo", "Estado")])),
                rx.table.body(rx.foreach(InventarioState.productos, fila_producto)),
                width="100%", variant="surface",
            ),
            spacing="4", padding="1.5em", width="100%", max_width="1100px",
        ),
        on_mount=InventarioState.cargar_inventario, width="100%", align="center",
    )


def fila_movimiento(m: MovimientoFila) -> rx.Component:
    return rx.table.row(
        rx.table.cell(m["fecha"]), rx.table.cell(m["tipo"]), rx.table.cell(m["producto"]),
        rx.table.cell(m["cantidad"]), rx.table.cell(m["detalle"]),
    )


def pagina_movimientos() -> rx.Component:
    return rx.vstack(
        barra_navegacion(),
        rx.vstack(
            rx.heading("Registrar movimiento de inventario", size="6"),
            rx.card(rx.vstack(
                rx.select(InventarioState.opciones_producto, placeholder="Producto",
                          value=InventarioState.producto_sel, on_change=InventarioState.set_producto_sel, width="100%"),
                rx.select(["ENTRADA", "SALIDA", "TRASLADO"], value=InventarioState.tipo,
                          on_change=InventarioState.set_tipo, width="100%"),
                rx.cond(
                    (InventarioState.tipo == "SALIDA") | (InventarioState.tipo == "TRASLADO"),
                    rx.select(InventarioState.almacenes, placeholder="Almacen origen",
                              value=InventarioState.almacen_origen, on_change=InventarioState.set_almacen_origen, width="100%"),
                ),
                rx.cond(
                    (InventarioState.tipo == "ENTRADA") | (InventarioState.tipo == "TRASLADO"),
                    rx.select(InventarioState.almacenes, placeholder="Almacen destino",
                              value=InventarioState.almacen_destino, on_change=InventarioState.set_almacen_destino, width="100%"),
                ),
                rx.input(placeholder="Cantidad", value=InventarioState.cantidad,
                         on_change=InventarioState.set_cantidad, width="100%"),
                rx.input(placeholder="Motivo (opcional)", value=InventarioState.motivo,
                         on_change=InventarioState.set_motivo, width="100%"),
                rx.button("Registrar", on_click=InventarioState.registrar, width="100%"),
                rx.cond(InventarioState.mensaje_ok != "", rx.callout(InventarioState.mensaje_ok, color_scheme="green")),
                rx.cond(InventarioState.mensaje_error != "",
                        rx.callout(InventarioState.mensaje_error, color_scheme="red", icon="triangle_alert")),
                spacing="3"), width="100%", max_width="520px"),
            rx.heading("Ultimos movimientos", size="5"),
            rx.table.root(
                rx.table.header(rx.table.row(
                    *[rx.table.column_header_cell(h) for h in ("Fecha", "Tipo", "Producto", "Cantidad", "Origen -> Destino")])),
                rx.table.body(rx.foreach(InventarioState.movimientos, fila_movimiento)),
                width="100%", variant="surface"),
            spacing="4", padding="1.5em", width="100%", max_width="1100px",
        ),
        on_mount=InventarioState.cargar_movimientos_pagina, width="100%", align="center",
    )


app = rx.App()
app.add_page(pagina_inventario, route="/", title="Inventario")
app.add_page(pagina_movimientos, route="/movimientos", title="Movimientos")
