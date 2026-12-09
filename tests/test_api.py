import uuid


def stock(client, pid):
    d = client.get(f"/catalogo/productos/{pid}").json()
    return {a["almacen_id"]: a["stock_actual"] for a in d["stock_por_almacen"]}, d


# ------------------------------ catalogo -------------------------------------
def test_busqueda_multi_palabra_y_codigos(client):
    r = client.get("/catalogo/productos", params={"q": "cable 12"}).json()
    assert r["total"] == 1 and r["items"][0]["id"] == 1
    assert r["items"][0]["stock_total"] == 500
    assert r["items"][0]["stock_disponible"] == 490          # 500 - 10 reservado
    # codigo alterno de la tabla codigos_producto
    r = client.get("/catalogo/productos", params={"q": "FAB-PVC"}).json()
    assert [p["id"] for p in r["items"]] == [2]


def test_niveles_de_stock(client):
    niveles = {p["id"]: p["nivel_stock"] for p in client.get("/catalogo/productos").json()["items"]}
    assert niveles == {1: "OK", 2: "SIN_STOCK", 3: "BAJO", 4: "SIN_STOCK"}
    r = client.get("/catalogo/productos", params={"nivel": "BAJO"}).json()
    assert [p["id"] for p in r["items"]] == [3]


def test_escaneo_por_codigo(client):
    assert client.get("/catalogo/codigo/7591111000012").json()["id"] == 1
    assert client.get("/catalogo/codigo/PVC-12").json()["id"] == 2
    r = client.get("/catalogo/codigo/NOEXISTE")
    assert r.status_code == 404 and r.json()["codigo"] == "NO_ENCONTRADO"


# ----------------------------- movimientos -----------------------------------
def test_entrada_crea_fila_de_inventario(client):
    r = client.post("/inventario/movimientos", json={
        "producto_id": 2, "tipo_movimiento": "ENTRADA", "cantidad": 40, "almacen_destino_id": 6})
    assert r.status_code == 201
    s, d = stock(client, 2)
    assert s == {6: 40} and d["nivel_stock"] == "OK"


def test_salida_y_stock_insuficiente(client):
    ok = client.post("/inventario/movimientos", json={
        "producto_id": 1, "tipo_movimiento": "SALIDA", "cantidad": 90, "almacen_origen_id": 5})
    assert ok.status_code == 201
    # quedan 10 en mostrador pero 10 estan reservados -> disponible 0
    mal = client.post("/inventario/movimientos", json={
        "producto_id": 1, "tipo_movimiento": "SALIDA", "cantidad": 1, "almacen_origen_id": 5})
    assert mal.status_code == 409 and mal.json()["codigo"] == "STOCK_INSUFICIENTE"
    assert stock(client, 1)[0][5] == 10


def test_traslado_mueve_y_conserva_total(client):
    r = client.post("/inventario/movimientos", json={
        "producto_id": 1, "tipo_movimiento": "TRASLADO", "cantidad": 100,
        "almacen_origen_id": 6, "almacen_destino_id": 5})
    assert r.status_code == 201
    s, d = stock(client, 1)
    assert s == {5: 200, 6: 300} and d["stock_total"] == 500


def test_validaciones_de_forma(client):
    base = {"producto_id": 1, "cantidad": 1}
    assert client.post("/inventario/movimientos", json={
        **base, "tipo_movimiento": "ENTRADA"}).status_code == 422
    assert client.post("/inventario/movimientos", json={
        **base, "tipo_movimiento": "TRASLADO", "almacen_origen_id": 5,
        "almacen_destino_id": 5}).status_code == 422
    assert client.post("/inventario/movimientos", json={
        **base, "cantidad": 0, "tipo_movimiento": "ENTRADA",
        "almacen_destino_id": 5}).status_code == 422
    assert client.post("/inventario/movimientos", json={
        **base, "producto_id": 999, "tipo_movimiento": "ENTRADA",
        "almacen_destino_id": 5}).status_code == 404


def test_idempotencia_por_uuid_cliente(client):
    body = {"producto_id": 1, "tipo_movimiento": "ENTRADA", "cantidad": 5,
            "almacen_destino_id": 5, "uuid_cliente": str(uuid.uuid4())}
    a = client.post("/inventario/movimientos", json=body)
    b = client.post("/inventario/movimientos", json=body)
    assert a.status_code == 201 and b.status_code == 200
    assert b.json()["duplicado"] is True
    assert a.json()["movimiento"]["id"] == b.json()["movimiento"]["id"]
    assert stock(client, 1)[0][5] == 105            # sumo UNA sola vez


# --------------------------------- sync --------------------------------------
def test_pull_completo_e_incremental(client):
    full = client.get("/sync/pull").json()
    assert full["completo"] and len(full["productos"]) == 4 and len(full["almacenes"]) == 2
    assert len(full["inventario"]) == 3
    assert any(c["codigo"] == "FAB-PVC-0012" for p in full["productos"] for c in p["codigos"])
    # Con el cursor devuelto no cambia nada "nuevo" salvo el margen de solape;
    # tras un movimiento, el inventario afectado debe reaparecer en el pull.
    client.post("/inventario/movimientos", json={
        "producto_id": 4, "tipo_movimiento": "ENTRADA", "cantidad": 9, "almacen_destino_id": 6})
    inc = client.get("/sync/pull", params={"desde": "2000-01-01T00:00:00Z"}).json()
    assert not inc["completo"]
    assert any(i["producto_id"] == 4 and i["stock_actual"] == 9 for i in inc["inventario"])


def test_push_mixto_ok_duplicado_rechazado(client):
    u_ok, u_mal = str(uuid.uuid4()), str(uuid.uuid4())
    ops = [
        {"producto_id": 2, "tipo_movimiento": "ENTRADA", "cantidad": 10,
         "almacen_destino_id": 5, "uuid_cliente": u_ok},
        {"producto_id": 3, "tipo_movimiento": "SALIDA", "cantidad": 50,
         "almacen_origen_id": 5, "uuid_cliente": u_mal},
    ]
    r1 = client.post("/sync/push", json={"dispositivo_id": "cel-01", "operaciones": ops}).json()
    assert (r1["aplicados"], r1["duplicados"], r1["rechazados"]) == (1, 0, 1)
    rechazo = [x for x in r1["resultados"] if x["estado"] == "RECHAZADO"][0]
    assert rechazo["codigo_error"] == "STOCK_INSUFICIENTE" and rechazo["uuid_cliente"] == u_mal
    # Reintento del mismo lote (se perdio la respuesta): la operacion buena es DUPLICADO
    r2 = client.post("/sync/push", json={"dispositivo_id": "cel-01", "operaciones": ops}).json()
    assert (r2["aplicados"], r2["duplicados"], r2["rechazados"]) == (0, 1, 1)
    assert stock(client, 2)[0] == {5: 10}
    # El movimiento queda trazado con su dispositivo
    mov = client.get("/inventario/movimientos", params={"producto_id": 2}).json()[0]
    assert mov["uuid_cliente"] == u_ok
