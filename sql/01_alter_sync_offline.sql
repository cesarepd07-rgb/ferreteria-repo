-- =====================================================================
-- 01_alter_sync_offline.sql
-- Ajuste MINIMO de esquema para sincronizacion offline (Bloque 1).
-- Solo AGREGA columnas/indices; no toca tablas, CHECK ni vistas existentes.
-- Es idempotente: se puede ejecutar mas de una vez sin error.
-- =====================================================================

BEGIN;

-- 1) Idempotencia del push offline: cada movimiento capturado en el celular
--    lleva un UUID generado en el dispositivo. Si el celular reintenta el envio
--    (perdio la respuesta, se cayo la red), el servidor detecta el duplicado.
ALTER TABLE movimientos_inventario
    ADD COLUMN IF NOT EXISTS uuid_cliente       UUID,
    ADD COLUMN IF NOT EXISTS dispositivo_id     VARCHAR(80),
    ADD COLUMN IF NOT EXISTS creado_offline_en  TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS sincronizado_en    TIMESTAMPTZ;

CREATE UNIQUE INDEX IF NOT EXISTS ux_mov_uuid_cliente
    ON movimientos_inventario (uuid_cliente)
    WHERE uuid_cliente IS NOT NULL;

-- 2) Pull incremental: el celular pide "lo que cambio desde X".
--    Estos indices evitan recorrer toda la tabla en cada sincronizacion.
CREATE INDEX IF NOT EXISTS ix_productos_actualizado_en
    ON productos (actualizado_en);
CREATE INDEX IF NOT EXISTS ix_inventario_almacen_actualizado_en
    ON inventario_almacen (actualizado_en);

-- 3) Mantener actualizado_en al dia aunque alguien edite desde pgAdmin/SQL.
--    (La API ya lo actualiza explicitamente; este trigger es red de seguridad
--    para que el pull incremental no se pierda cambios hechos "a mano".)
CREATE OR REPLACE FUNCTION fn_tocar_actualizado_en() RETURNS trigger AS $$
BEGIN
    NEW.actualizado_en := now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_productos_actualizado_en ON productos;
CREATE TRIGGER trg_productos_actualizado_en
    BEFORE UPDATE ON productos
    FOR EACH ROW EXECUTE FUNCTION fn_tocar_actualizado_en();

DROP TRIGGER IF EXISTS trg_inventario_almacen_actualizado_en ON inventario_almacen;
CREATE TRIGGER trg_inventario_almacen_actualizado_en
    BEFORE UPDATE ON inventario_almacen
    FOR EACH ROW EXECUTE FUNCTION fn_tocar_actualizado_en();

COMMIT;
