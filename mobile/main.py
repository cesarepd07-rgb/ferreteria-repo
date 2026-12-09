"""App movil (Flet) - Ferreteria Multirrubro. Operacion OFFLINE-FIRST.

Pestanas:  Buscar (pasillo)  |  Movimiento (captura)  |  Cola / Sync
Ejecutar en PC:   cd mobile && flet run main.py
Generar APK:      cd mobile && flet build apk
"""
import asyncio
import os

import flet as ft

from local_db import LocalDB
from sync_client import SyncClient

API_POR_DEFECTO = "http://10.0.2.2:8000"  # 10.0.2.2 = PC anfitrion desde el emulador Android
COLOR_NIVEL = {"OK": ft.Colors.GREEN_600, "BAJO": ft.Colors.ORANGE_700, "SIN_STOCK": ft.Colors.RED_600}
TEXTO_NIVEL = {"OK": "OK", "BAJO": "Stock bajo", "SIN_STOCK": "Sin stock"}


def fmt(n) -> str:
    return f"{n:g}" if n is not None else "-"


async def main(page: ft.Page):
    page.title = "Ferreteria - Inventario"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.ORANGE_800)
    page.padding = 0

    # Android guarda datos persistentes en FLET_APP_STORAGE_DATA; en PC usamos la carpeta actual.
    carpeta = os.environ.get("FLET_APP_STORAGE_DATA", ".")
    db = LocalDB(os.path.join(carpeta, "ferreteria_local.db"))

    def cliente() -> SyncClient:
        return SyncClient(
            db,
            db.get_meta("api_url", API_POR_DEFECTO),
            usuario_id=int(db.get_meta("usuario_id", "1") or 1),
        )

    sel = {"producto_id": None}  # producto elegido para registrar movimiento

    # ------------------------------ utilidades UI ---------------------------
    def aviso(texto: str, error: bool = False):
        page.show_dialog(
            ft.SnackBar(ft.Text(texto), bgcolor=ft.Colors.RED_700 if error else None)
        )

    def chip_nivel(nivel: str) -> ft.Container:
        return ft.Container(
            content=ft.Text(TEXTO_NIVEL[nivel], size=11, color=ft.Colors.WHITE),
            bgcolor=COLOR_NIVEL[nivel], padding=ft.Padding.symmetric(horizontal=8, vertical=2),
            border_radius=10,
        )

    # =========================== PESTANA 1: BUSCAR ==========================
    lista = ft.ListView(expand=True, spacing=4, padding=8)
    contador = ft.Text("", size=12, color=ft.Colors.GREY_700)

    def abrir_detalle(producto_id: int):
        p = db.producto(producto_id)
        filas = [
            ft.Text(
                f"{a['almacen_nombre']}: {fmt(a['stock_actual'])} "
                f"(disp. {fmt(a['stock_disponible'])})"
                + (f"  - pasillo {a['ubicacion_pasillo']}" if a["ubicacion_pasillo"] else ""),
                size=13,
            )
            for a in p["stock_por_almacen"]
        ] or [ft.Text("Sin stock registrado", size=13)]
        if p["pendientes"]:
            filas.append(ft.Text(f"{p['pendientes']} movimiento(s) pendiente(s) de enviar",
                                 size=12, color=ft.Colors.ORANGE_800))

        def ir_a_movimiento(_):
            page.pop_dialog()
            elegir_producto(producto_id)
            barra.selected_index = 1
            cambiar_pestana(1)

        page.show_dialog(ft.AlertDialog(
            title=ft.Text(p["nombre"]),
            content=ft.Column(
                [ft.Text(f"SKU {p['sku'] or '-'}  |  {p['marca'] or 'sin marca'}", size=12),
                 ft.Text(f"Barras: {p['codigo_barras'] or '-'}", size=12),
                 ft.Text(f"Total {fmt(p['stock_total'])}  |  disponible {fmt(p['stock_disponible'])}"
                         f"  |  minimo {fmt(p['stock_minimo'])}", size=13,
                         weight=ft.FontWeight.BOLD),
                 *filas],
                tight=True, spacing=6),
            actions=[ft.TextButton("Registrar movimiento", on_click=ir_a_movimiento),
                     ft.TextButton("Cerrar", on_click=lambda _: page.pop_dialog())],
        ))

    def pintar_lista(items: list[dict]):
        lista.controls = [
            ft.Card(content=ft.ListTile(
                title=ft.Text(p["nombre"], weight=ft.FontWeight.W_600),
                subtitle=ft.Text(
                    f"{p['sku'] or ''} {p['marca'] or ''}  |  disp. {fmt(p['stock_disponible'])}"
                    + ("  (pendiente)" if p["pendientes"] else "")),
                trailing=chip_nivel(p["nivel_stock"]),
                on_click=lambda _, pid=p["id"]: abrir_detalle(pid),
            ))
            for p in items
        ]
        contador.value = f"{len(items)} producto(s)"

    def buscar(_=None):
        pintar_lista(db.buscar(campo_busqueda.value or ""))
        page.update()

    def escanear(_):
        """Entrada de lector de codigos (USB/Bluetooth actua como teclado + Enter)."""
        p = db.por_codigo(campo_busqueda.value or "")
        if p:
            abrir_detalle(p["id"])
        else:
            buscar()

    campo_busqueda = ft.TextField(
        label="Buscar: nombre, SKU, marca o codigo", prefix_icon=ft.Icons.SEARCH,
        on_change=buscar, on_submit=escanear, autofocus=False, expand=True,
    )
    vista_buscar = ft.Column(
        [ft.Container(ft.Row([campo_busqueda]), padding=ft.Padding.symmetric(horizontal=10, vertical=6)),
         ft.Container(contador, padding=ft.Padding.only(left=14)), lista],
        expand=True,
    )

    # ========================= PESTANA 2: MOVIMIENTO ========================
    etiqueta_producto = ft.Text("Elige un producto en 'Buscar'", size=15, weight=ft.FontWeight.BOLD)
    tipo = ft.Dropdown(
        label="Tipo", value="SALIDA", expand=True,
        options=[ft.DropdownOption(key=k, text=k) for k in ("SALIDA", "ENTRADA", "TRASLADO")],
    )
    origen = ft.Dropdown(label="Almacen origen", expand=True)
    destino = ft.Dropdown(label="Almacen destino", expand=True)
    cantidad = ft.TextField(label="Cantidad", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    motivo = ft.TextField(label="Motivo (opcional)", expand=True)

    def refrescar_almacenes():
        opts = [ft.DropdownOption(key=str(a["id"]), text=a["nombre"]) for a in db.almacenes()]
        origen.options, destino.options = list(opts), list(opts)

    def ajustar_campos(_=None):
        origen.visible = tipo.value in ("SALIDA", "TRASLADO")
        destino.visible = tipo.value in ("ENTRADA", "TRASLADO")
        page.update()

    tipo.on_select = ajustar_campos

    def elegir_producto(pid: int):
        sel["producto_id"] = pid
        p = db.producto(pid)
        etiqueta_producto.value = f"{p['nombre']}  (disp. {fmt(p['stock_disponible'])})"
        refrescar_almacenes()
        ajustar_campos()

    def guardar_movimiento(_):
        if sel["producto_id"] is None:
            return aviso("Primero elige un producto", error=True)
        try:
            qty = float((cantidad.value or "").replace(",", "."))
            db.encolar_movimiento(
                sel["producto_id"], tipo.value, qty,
                almacen_origen_id=int(origen.value) if origen.visible and origen.value else None,
                almacen_destino_id=int(destino.value) if destino.visible and destino.value else None,
                motivo=(motivo.value or None),
            )
        except ValueError as exc:
            return aviso(str(exc), error=True)
        cantidad.value = ""
        elegir_producto(sel["producto_id"])
        refrescar_estado()
        aviso("Guardado en el dispositivo. Se enviara al sincronizar.")

    vista_mov = ft.Column(
        [etiqueta_producto, ft.Row([tipo]), ft.Row([origen]), ft.Row([destino]),
         ft.Row([cantidad]), ft.Row([motivo]),
         ft.Button(content=ft.Text("Guardar movimiento"), icon=ft.Icons.SAVE, on_click=guardar_movimiento)],
        spacing=12, scroll=ft.ScrollMode.AUTO, expand=True,
    )
    vista_mov = ft.Container(vista_mov, padding=16, expand=True)

    # ========================= PESTANA 3: COLA / SYNC =======================
    lista_cola = ft.ListView(expand=True, spacing=2, padding=8)
    estado_sync = ft.Text("", size=13)
    progreso = ft.ProgressBar(visible=False)
    campo_url = ft.TextField(label="URL del servidor (API)", value=db.get_meta("api_url", API_POR_DEFECTO))
    campo_usuario = ft.TextField(label="ID de usuario", value=db.get_meta("usuario_id", "1"),
                                 keyboard_type=ft.KeyboardType.NUMBER, width=140)

    ICONO = {"PENDIENTE": (ft.Icons.SCHEDULE, ft.Colors.ORANGE_700),
             "SINCRONIZADO": (ft.Icons.CHECK_CIRCLE, ft.Colors.GREEN_600),
             "RECHAZADO": (ft.Icons.ERROR, ft.Colors.RED_600)}

    def pintar_cola():
        items = []
        for h in db.historial(60):
            icono, color = ICONO[h["estado"]]
            items.append(ft.ListTile(
                leading=ft.Icon(icono, color=color),
                title=ft.Text(f"{h['tipo_movimiento']} {fmt(h['cantidad'])} - {h['producto_nombre']}", size=14),
                subtitle=ft.Text(h["mensaje_error"] if h["estado"] == "RECHAZADO"
                                 else h["creado_offline_en"], size=11),
                trailing=ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE, tooltip="Descartar",
                    on_click=lambda _, u=h["uuid_cliente"]: (db.descartar_rechazado(u), refrescar_estado()),
                ) if h["estado"] == "RECHAZADO" else None,
                dense=True,
            ))
        lista_cola.controls = items or [ft.Text("Sin movimientos capturados", color=ft.Colors.GREY_600)]

    def refrescar_estado():
        c = db.resumen_cola()
        ultima = db.get_meta("ultima_sync", "nunca")
        estado_sync.value = (f"Pendientes: {c['PENDIENTE']}  |  Enviados: {c['SINCRONIZADO']}  |  "
                             f"Rechazados: {c['RECHAZADO']}\nUltima sincronizacion: {ultima}")
        boton_sync.badge = ft.Badge(text=str(c["PENDIENTE"])) if c["PENDIENTE"] else None
        pintar_cola()
        buscar()

    async def sincronizar(_=None, silencioso: bool = False):
        db.set_meta("api_url", campo_url.value.strip() or API_POR_DEFECTO)
        db.set_meta("usuario_id", (campo_usuario.value or "1").strip())
        progreso.visible = True
        page.update()
        res = await asyncio.to_thread(cliente().sincronizar)  # no congela la pantalla
        progreso.visible = False
        refrescar_estado()
        if res["error"]:
            if not silencioso:
                aviso(res["error"] + ". Tus datos siguen guardados en el telefono.", error=True)
        else:
            partes = [f"{res['enviados']} enviado(s)", f"{res['descargados']} producto(s) actualizados"]
            if res["rechazados"]:
                partes.append(f"{res['rechazados']} rechazado(s)")
            if not silencioso or res["enviados"] or res["rechazados"]:
                aviso("Sincronizado: " + ", ".join(partes))
        page.update()

    boton_sync = ft.IconButton(icon=ft.Icons.SYNC, tooltip="Sincronizar ahora", on_click=sincronizar)
    vista_cola = ft.Column(
        [ft.Container(ft.Column([campo_url, ft.Row([campo_usuario, ft.Text(f"Equipo: {db.dispositivo_id()}", size=12)]),
                                 estado_sync, progreso,
                                 ft.Button(content=ft.Text("Sincronizar ahora"), icon=ft.Icons.SYNC,
                                           on_click=sincronizar)], spacing=8), padding=12),
         ft.Divider(), lista_cola],
        expand=True,
    )

    # ============================ NAVEGACION ================================
    vistas = [vista_buscar, vista_mov, vista_cola]
    cuerpo = ft.Container(vista_buscar, expand=True)

    def cambiar_pestana(i: int):
        cuerpo.content = vistas[i]
        if i == 2:
            refrescar_estado()
        page.update()

    barra = ft.NavigationBar(
        selected_index=0,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.SEARCH, label="Buscar"),
            ft.NavigationBarDestination(icon=ft.Icons.SWAP_VERT, label="Movimiento"),
            ft.NavigationBarDestination(icon=ft.Icons.CLOUD_SYNC, label="Cola / Sync"),
        ],
        on_change=lambda e: cambiar_pestana(e.control.selected_index),
    )
    page.navigation_bar = barra
    page.appbar = ft.AppBar(title=ft.Text("Inventario Ferreteria"), actions=[boton_sync])
    page.add(ft.SafeArea(cuerpo, expand=True))

    refrescar_almacenes()
    ajustar_campos()
    refrescar_estado()

    # Auto-sincronizacion cada 60 s: si no hay red, no molesta (silencioso).
    async def bucle_auto():
        while True:
            await asyncio.sleep(60)
            if db.resumen_cola()["PENDIENTE"] or not db.get_meta("cursor"):
                await sincronizar(silencioso=True)

    page.run_task(bucle_auto)
    if not db.get_meta("cursor"):  # primer arranque: intenta la descarga inicial
        await sincronizar(silencioso=True)


if __name__ == "__main__":
    ft.run(main)
