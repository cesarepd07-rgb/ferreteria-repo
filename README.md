# Plataforma Integral de Gestion de Inventario - Ferreteria Multirrubro
Bloque 1: **Catalogo + Stock + Movimientos + Sincronizacion offline**

```
core/      Modelos SQLAlchemy, contratos Pydantic y servicios (logica de negocio UNICA)
api/       Backend FastAPI (REST + /sync) - lo consumen la web y el movil
web/       WebApp Reflex (inventario + movimientos)         -> consume la API
mobile/    App Flet (APK) con SQLite local y cola de sync   -> consume la API
sql/       Ajustes de esquema propuestos (01_alter_sync_offline.sql)
scripts/   seed_historial.py (historial sintetico para IA), demo_sqlite.py
tests/     11 pruebas (API, idempotencia, conflictos y flujo movil de extremo a extremo)
```

## Arranque (orden)
1. **pgAdmin:** revisar y ejecutar `sql/01_alter_sync_offline.sql` (solo AGREGA columnas, indices y 2 triggers de `actualizado_en`).
2. `pip install -r requirements.txt` y copiar `.env.example` a `.env` (cadena de conexion).
3. **API:** `uvicorn api.main:app --reload --port 8000`  -> documentacion interactiva en http://localhost:8000/docs
4. **Web:** `cd web && reflex run`  (variable `API_URL`, por defecto http://localhost:8000)
5. **Historial para la IA:** `python -m scripts.seed_historial --dias 180 --productos-extra 30`
   (`--limpiar` borra solo lo sintetico, productos con SKU `SEED-*`).
6. **Movil en PC:** `cd mobile && pip install flet==1.1.4 httpx && flet run main.py`
   **APK:** `cd mobile && flet build apk`. En el telefono, pestana *Cola / Sync* -> URL de la API
   (`http://IP-DE-TU-PC:8000`; emulador: `http://10.0.2.2:8000`).
7. **Pruebas:** `pytest`  (no requieren PostgreSQL; usan SQLite).

Demo sin PostgreSQL: `python -m scripts.demo_sqlite demo.db` y `DATABASE_URL=sqlite:///demo.db uvicorn api.main:app`.

## Como funciona la sincronizacion offline
* **Pull incremental:** `GET /sync/pull?desde=<cursor>` devuelve productos/inventario con `actualizado_en > cursor`
  (el primer pull, sin cursor, descarga todo). El cursor se retrasa 5 s para no perder transacciones en vuelo.
* **Push idempotente:** cada movimiento capturado offline lleva un `uuid_cliente`. `POST /sync/push` aplica cada
  operacion en su propio SAVEPOINT: si el celular reenvia el lote, el servidor responde `DUPLICADO` y no suma dos veces;
  si hay conflicto (p. ej. stock insuficiente porque alguien vendio mientras tanto) responde `RECHAZADO` con motivo y
  las demas operaciones siguen. El celular muestra los rechazos para que el usuario decida.
* El celular **siempre envia primero y descarga despues**, y muestra stock = espejo del servidor + pendientes locales.
* **Regla de oro:** ningun cliente escribe stock directo; todo pasa por `registrar_movimiento`, que inserta el
  movimiento y actualiza `inventario_almacen` en UNA transaccion con `SELECT ... FOR UPDATE`.

## Endpoints
| Metodo | Ruta | Uso |
|---|---|---|
| GET | `/catalogo/productos?q=&nivel=&limit=&offset=` | Busqueda multi-palabra + stock agregado |
| GET | `/catalogo/productos/{id}` | Detalle con stock por almacen y codigos |
| GET | `/catalogo/codigo/{codigo}` | Escaneo exacto (barras/QR/SKU/codigos_producto) |
| GET | `/inventario/almacenes` | Almacenes activos |
| POST/GET | `/inventario/movimientos` | Registrar / listar movimientos |
| GET | `/sync/pull` | Descarga incremental para el movil |
| POST | `/sync/push` | Subida de la cola offline |

## Limitaciones conocidas (Bloque 1)
* Sin login: el usuario viene de la cabecera `X-Usuario-Id` / `DEFAULT_USUARIO_ID` (JWT + roles en el Bloque 2).
* `nivel_stock` (SIN_STOCK/BAJO/OK) lo calcula la API; no reemplaza a `estado_reposicion` de `vw_stock_consolidado`.
* Busqueda del servidor sensible a tildes (la local del celular no).
* El movil captura codigos con lector tipo teclado o escribiendo; camara/QR queda para un bloque posterior.
