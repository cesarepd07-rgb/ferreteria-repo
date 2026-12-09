--
-- PostgreSQL database dump
--

\restrict oBoZ5dgsfRHs7VHNcAxB8e2IRlcVeMW2j28DQbse0ox5VcOo3YdRuaqF1eeBjyZ

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

-- Started on 2026-12-06 15:37:03

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 257 (class 1259 OID 17311)
-- Name: alertas_inventario; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.alertas_inventario (
    id integer NOT NULL,
    producto_id integer NOT NULL,
    almacen_id integer,
    tipo_alerta character varying(40) NOT NULL,
    nivel_riesgo character varying(20) NOT NULL,
    mensaje text NOT NULL,
    cantidad_sugerida numeric(12,2),
    generado_por_ia boolean DEFAULT true NOT NULL,
    estado character varying(20) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT alertas_inventario_cantidad_sugerida_check CHECK ((cantidad_sugerida >= (0)::numeric)),
    CONSTRAINT alertas_inventario_estado_check CHECK (((estado)::text = ANY ((ARRAY['PENDIENTE'::character varying, 'ATENDIDA'::character varying, 'DESCARTADA'::character varying])::text[]))),
    CONSTRAINT alertas_inventario_nivel_riesgo_check CHECK (((nivel_riesgo)::text = ANY ((ARRAY['BAJO'::character varying, 'MEDIO'::character varying, 'ALTO'::character varying, 'CRITICO'::character varying])::text[]))),
    CONSTRAINT alertas_inventario_tipo_alerta_check CHECK (((tipo_alerta)::text = ANY ((ARRAY['STOCK_BAJO'::character varying, 'QUEDARSE_SIN_STOCK'::character varying, 'SOBRESTOCK'::character varying, 'REPOSICION_INTERNA'::character varying, 'ANOMALIA_DEMANDA'::character varying])::text[])))
);


ALTER TABLE public.alertas_inventario OWNER TO postgres;

--
-- TOC entry 256 (class 1259 OID 17310)
-- Name: alertas_inventario_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.alertas_inventario_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.alertas_inventario_id_seq OWNER TO postgres;

--
-- TOC entry 5268 (class 0 OID 0)
-- Dependencies: 256
-- Name: alertas_inventario_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.alertas_inventario_id_seq OWNED BY public.alertas_inventario.id;


--
-- TOC entry 237 (class 1259 OID 17059)
-- Name: almacenes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.almacenes (
    id integer NOT NULL,
    nombre character varying(100) NOT NULL,
    tipo character varying(40) NOT NULL,
    ubicacion_fisica character varying(150),
    activo boolean DEFAULT true NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT almacenes_tipo_check CHECK (((tipo)::text = ANY ((ARRAY['MOSTRADOR'::character varying, 'DEPOSITO'::character varying, 'TRANSITO'::character varying, 'OTRO'::character varying])::text[])))
);


ALTER TABLE public.almacenes OWNER TO postgres;

--
-- TOC entry 236 (class 1259 OID 17058)
-- Name: almacenes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.almacenes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.almacenes_id_seq OWNER TO postgres;

--
-- TOC entry 5269 (class 0 OID 0)
-- Dependencies: 236
-- Name: almacenes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.almacenes_id_seq OWNED BY public.almacenes.id;


--
-- TOC entry 251 (class 1259 OID 17232)
-- Name: clientes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clientes (
    id integer NOT NULL,
    identificacion character varying(40),
    nombre_o_razon_social character varying(180) NOT NULL,
    tipo_cliente character varying(30) DEFAULT 'GENERAL'::character varying NOT NULL,
    telefono character varying(40),
    email character varying(150),
    direccion text,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT clientes_tipo_cliente_check CHECK (((tipo_cliente)::text = ANY ((ARRAY['GENERAL'::character varying, 'CONTRATISTA'::character varying, 'EMPRESA'::character varying, 'INSTITUCIONAL'::character varying])::text[])))
);


ALTER TABLE public.clientes OWNER TO postgres;

--
-- TOC entry 250 (class 1259 OID 17231)
-- Name: clientes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.clientes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.clientes_id_seq OWNER TO postgres;

--
-- TOC entry 5270 (class 0 OID 0)
-- Dependencies: 250
-- Name: clientes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.clientes_id_seq OWNED BY public.clientes.id;


--
-- TOC entry 239 (class 1259 OID 17076)
-- Name: codigos_producto; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.codigos_producto (
    id integer NOT NULL,
    producto_id integer NOT NULL,
    tipo_codigo character varying(30) NOT NULL,
    codigo character varying(150) NOT NULL,
    factor_conversion numeric(12,4) DEFAULT 1.0000 NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT codigos_producto_factor_conversion_check CHECK ((factor_conversion > (0)::numeric)),
    CONSTRAINT codigos_producto_tipo_codigo_check CHECK (((tipo_codigo)::text = ANY ((ARRAY['BARRAS'::character varying, 'QR'::character varying, 'FABRICANTE'::character varying, 'INTERNO'::character varying])::text[])))
);


ALTER TABLE public.codigos_producto OWNER TO postgres;

--
-- TOC entry 238 (class 1259 OID 17075)
-- Name: codigos_producto_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.codigos_producto_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.codigos_producto_id_seq OWNER TO postgres;

--
-- TOC entry 5271 (class 0 OID 0)
-- Dependencies: 238
-- Name: codigos_producto_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.codigos_producto_id_seq OWNED BY public.codigos_producto.id;


--
-- TOC entry 253 (class 1259 OID 17250)
-- Name: cotizaciones; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cotizaciones (
    id integer NOT NULL,
    cliente_id integer,
    usuario_id integer,
    codigo_cotizacion character varying(50) NOT NULL,
    estado character varying(25) DEFAULT 'PENDIENTE'::character varying NOT NULL,
    subtotal numeric(12,2) DEFAULT 0.00 NOT NULL,
    impuesto numeric(12,2) DEFAULT 0.00 NOT NULL,
    total numeric(12,2) DEFAULT 0.00 NOT NULL,
    valido_hasta date,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT cotizaciones_estado_check CHECK (((estado)::text = ANY ((ARRAY['PENDIENTE'::character varying, 'APROBADA'::character varying, 'DESPACHADA'::character varying, 'VENCIDA'::character varying, 'RECHAZADA'::character varying])::text[]))),
    CONSTRAINT cotizaciones_impuesto_check CHECK ((impuesto >= (0)::numeric)),
    CONSTRAINT cotizaciones_subtotal_check CHECK ((subtotal >= (0)::numeric)),
    CONSTRAINT cotizaciones_total_check CHECK ((total >= (0)::numeric))
);


ALTER TABLE public.cotizaciones OWNER TO postgres;

--
-- TOC entry 252 (class 1259 OID 17249)
-- Name: cotizaciones_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.cotizaciones_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.cotizaciones_id_seq OWNER TO postgres;

--
-- TOC entry 5272 (class 0 OID 0)
-- Dependencies: 252
-- Name: cotizaciones_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.cotizaciones_id_seq OWNED BY public.cotizaciones.id;


--
-- TOC entry 226 (class 1259 OID 16392)
-- Name: departamentos; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.departamentos (
    id integer NOT NULL,
    nombre character varying(100) NOT NULL,
    descripcion text,
    creado_en timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.departamentos OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 16391)
-- Name: departamentos_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.departamentos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.departamentos_id_seq OWNER TO postgres;

--
-- TOC entry 5273 (class 0 OID 0)
-- Dependencies: 225
-- Name: departamentos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.departamentos_id_seq OWNED BY public.departamentos.id;


--
-- TOC entry 255 (class 1259 OID 17285)
-- Name: detalle_cotizaciones; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.detalle_cotizaciones (
    id integer NOT NULL,
    cotizacion_id integer NOT NULL,
    producto_id integer NOT NULL,
    cantidad numeric(12,2) NOT NULL,
    precio_unitario numeric(12,2) NOT NULL,
    CONSTRAINT detalle_cotizaciones_cantidad_check CHECK ((cantidad > (0)::numeric)),
    CONSTRAINT detalle_cotizaciones_precio_unitario_check CHECK ((precio_unitario >= (0)::numeric))
);


ALTER TABLE public.detalle_cotizaciones OWNER TO postgres;

--
-- TOC entry 254 (class 1259 OID 17284)
-- Name: detalle_cotizaciones_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.detalle_cotizaciones_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.detalle_cotizaciones_id_seq OWNER TO postgres;

--
-- TOC entry 5274 (class 0 OID 0)
-- Dependencies: 254
-- Name: detalle_cotizaciones_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.detalle_cotizaciones_id_seq OWNED BY public.detalle_cotizaciones.id;


--
-- TOC entry 249 (class 1259 OID 17202)
-- Name: detalle_ordenes_compra; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.detalle_ordenes_compra (
    id integer NOT NULL,
    orden_compra_id integer NOT NULL,
    producto_id integer NOT NULL,
    cantidad_solicitada numeric(12,2) NOT NULL,
    cantidad_recibida numeric(12,2) DEFAULT 0.00 NOT NULL,
    costo_unitario numeric(12,2) NOT NULL,
    CONSTRAINT chk_recibida_vs_solicitada CHECK ((cantidad_recibida <= cantidad_solicitada)),
    CONSTRAINT detalle_ordenes_compra_cantidad_recibida_check CHECK ((cantidad_recibida >= (0)::numeric)),
    CONSTRAINT detalle_ordenes_compra_cantidad_solicitada_check CHECK ((cantidad_solicitada > (0)::numeric)),
    CONSTRAINT detalle_ordenes_compra_costo_unitario_check CHECK ((costo_unitario >= (0)::numeric))
);


ALTER TABLE public.detalle_ordenes_compra OWNER TO postgres;

--
-- TOC entry 248 (class 1259 OID 17201)
-- Name: detalle_ordenes_compra_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.detalle_ordenes_compra_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.detalle_ordenes_compra_id_seq OWNER TO postgres;

--
-- TOC entry 5275 (class 0 OID 0)
-- Dependencies: 248
-- Name: detalle_ordenes_compra_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.detalle_ordenes_compra_id_seq OWNED BY public.detalle_ordenes_compra.id;


--
-- TOC entry 232 (class 1259 OID 16453)
-- Name: inventario_almacen; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.inventario_almacen (
    id integer NOT NULL,
    producto_id integer NOT NULL,
    tipo_almacen character varying(50) NOT NULL,
    stock_actual numeric(12,2) DEFAULT 0.00 NOT NULL,
    ubicacion_pasillo character varying(50),
    actualizado_en timestamp with time zone DEFAULT now() NOT NULL,
    stock_reservado numeric(12,2) DEFAULT 0.00 NOT NULL,
    almacen_id integer,
    CONSTRAINT chk_reservado_menor_igual_stock CHECK ((stock_reservado <= stock_actual)),
    CONSTRAINT inventario_almacen_stock_actual_check CHECK ((stock_actual >= (0)::numeric)),
    CONSTRAINT inventario_almacen_stock_reservado_check CHECK ((stock_reservado >= (0)::numeric))
);


ALTER TABLE public.inventario_almacen OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 16452)
-- Name: inventario_almacen_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.inventario_almacen_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.inventario_almacen_id_seq OWNER TO postgres;

--
-- TOC entry 5276 (class 0 OID 0)
-- Dependencies: 231
-- Name: inventario_almacen_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.inventario_almacen_id_seq OWNED BY public.inventario_almacen.id;


--
-- TOC entry 234 (class 1259 OID 16477)
-- Name: movimientos_inventario; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.movimientos_inventario (
    id integer NOT NULL,
    producto_id integer NOT NULL,
    almacen_origen_id integer,
    almacen_destino_id integer,
    tipo_movimiento character varying(20) NOT NULL,
    cantidad numeric(12,2) NOT NULL,
    observacion text,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    usuario_id integer,
    costo_unitario numeric(12,2),
    referencia_documento character varying(80),
    motivo text,
    CONSTRAINT movimientos_inventario_cantidad_check CHECK ((cantidad > (0)::numeric)),
    CONSTRAINT movimientos_inventario_costo_unitario_check CHECK ((costo_unitario >= (0)::numeric)),
    CONSTRAINT movimientos_inventario_tipo_movimiento_check CHECK (((tipo_movimiento)::text = ANY ((ARRAY['ENTRADA'::character varying, 'SALIDA'::character varying, 'TRASLADO'::character varying])::text[])))
);


ALTER TABLE public.movimientos_inventario OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 16476)
-- Name: movimientos_inventario_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.movimientos_inventario_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.movimientos_inventario_id_seq OWNER TO postgres;

--
-- TOC entry 5277 (class 0 OID 0)
-- Dependencies: 233
-- Name: movimientos_inventario_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.movimientos_inventario_id_seq OWNED BY public.movimientos_inventario.id;


--
-- TOC entry 247 (class 1259 OID 17164)
-- Name: ordenes_compra; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.ordenes_compra (
    id integer NOT NULL,
    proveedor_id integer NOT NULL,
    usuario_id integer,
    almacen_destino_id integer NOT NULL,
    numero_orden character varying(50) NOT NULL,
    estado character varying(25) DEFAULT 'BORRADOR'::character varying NOT NULL,
    fecha_emision timestamp with time zone DEFAULT now() NOT NULL,
    fecha_entrega_estimada date,
    total_estimado numeric(12,2) DEFAULT 0.00 NOT NULL,
    observaciones text,
    CONSTRAINT ordenes_compra_estado_check CHECK (((estado)::text = ANY ((ARRAY['BORRADOR'::character varying, 'ENVIADA'::character varying, 'PARCIAL'::character varying, 'RECIBIDA'::character varying, 'ANULADA'::character varying])::text[]))),
    CONSTRAINT ordenes_compra_total_estimado_check CHECK ((total_estimado >= (0)::numeric))
);


ALTER TABLE public.ordenes_compra OWNER TO postgres;

--
-- TOC entry 246 (class 1259 OID 17163)
-- Name: ordenes_compra_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.ordenes_compra_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.ordenes_compra_id_seq OWNER TO postgres;

--
-- TOC entry 5278 (class 0 OID 0)
-- Dependencies: 246
-- Name: ordenes_compra_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.ordenes_compra_id_seq OWNED BY public.ordenes_compra.id;


--
-- TOC entry 259 (class 1259 OID 17345)
-- Name: predicciones_demanda; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.predicciones_demanda (
    id integer NOT NULL,
    producto_id integer NOT NULL,
    almacen_id integer,
    horizonte_dias integer NOT NULL,
    demanda_estimada numeric(12,2) NOT NULL,
    confianza_porcentaje numeric(5,2),
    modelo_version character varying(60),
    fecha_objetivo date NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT predicciones_demanda_confianza_porcentaje_check CHECK (((confianza_porcentaje >= (0)::numeric) AND (confianza_porcentaje <= (100)::numeric))),
    CONSTRAINT predicciones_demanda_demanda_estimada_check CHECK ((demanda_estimada >= (0)::numeric)),
    CONSTRAINT predicciones_demanda_horizonte_dias_check CHECK ((horizonte_dias > 0))
);


ALTER TABLE public.predicciones_demanda OWNER TO postgres;

--
-- TOC entry 258 (class 1259 OID 17344)
-- Name: predicciones_demanda_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.predicciones_demanda_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.predicciones_demanda_id_seq OWNER TO postgres;

--
-- TOC entry 5279 (class 0 OID 0)
-- Dependencies: 258
-- Name: predicciones_demanda_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.predicciones_demanda_id_seq OWNED BY public.predicciones_demanda.id;


--
-- TOC entry 230 (class 1259 OID 16421)
-- Name: productos; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.productos (
    id integer NOT NULL,
    nombre character varying(150) NOT NULL,
    descripcion text,
    precio_unitario numeric(12,2) NOT NULL,
    departamento_id integer,
    unidad_medida_id integer,
    codigo_barras character varying(100),
    codigo_qr character varying(150),
    stock_minimo numeric(12,2) DEFAULT 5.00 NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    sku character varying(60),
    marca character varying(100),
    costo_referencial numeric(12,2) DEFAULT 0.00 NOT NULL,
    activo boolean DEFAULT true NOT NULL,
    actualizado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT productos_costo_referencial_check CHECK ((costo_referencial >= (0)::numeric)),
    CONSTRAINT productos_precio_unitario_check CHECK ((precio_unitario >= (0)::numeric)),
    CONSTRAINT productos_stock_minimo_check CHECK ((stock_minimo >= (0)::numeric))
);


ALTER TABLE public.productos OWNER TO postgres;

--
-- TOC entry 229 (class 1259 OID 16420)
-- Name: productos_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.productos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.productos_id_seq OWNER TO postgres;

--
-- TOC entry 5280 (class 0 OID 0)
-- Dependencies: 229
-- Name: productos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.productos_id_seq OWNED BY public.productos.id;


--
-- TOC entry 245 (class 1259 OID 17143)
-- Name: proveedores; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.proveedores (
    id integer NOT NULL,
    rif_o_identificacion character varying(40) NOT NULL,
    razon_social character varying(180) NOT NULL,
    telefono character varying(40),
    email character varying(150),
    direccion text,
    tiempo_entrega_dias integer DEFAULT 3 NOT NULL,
    activo boolean DEFAULT true NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT proveedores_tiempo_entrega_dias_check CHECK ((tiempo_entrega_dias >= 0))
);


ALTER TABLE public.proveedores OWNER TO postgres;

--
-- TOC entry 244 (class 1259 OID 17142)
-- Name: proveedores_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.proveedores_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.proveedores_id_seq OWNER TO postgres;

--
-- TOC entry 5281 (class 0 OID 0)
-- Dependencies: 244
-- Name: proveedores_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.proveedores_id_seq OWNED BY public.proveedores.id;


--
-- TOC entry 241 (class 1259 OID 17100)
-- Name: roles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.roles (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion text,
    creado_en timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.roles OWNER TO postgres;

--
-- TOC entry 240 (class 1259 OID 17099)
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.roles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.roles_id_seq OWNER TO postgres;

--
-- TOC entry 5282 (class 0 OID 0)
-- Dependencies: 240
-- Name: roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;


--
-- TOC entry 228 (class 1259 OID 16407)
-- Name: unidades_medida; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.unidades_medida (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    abreviatura character varying(10) NOT NULL,
    permite_decimales boolean DEFAULT true NOT NULL
);


ALTER TABLE public.unidades_medida OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 16406)
-- Name: unidades_medida_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.unidades_medida_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.unidades_medida_id_seq OWNER TO postgres;

--
-- TOC entry 5283 (class 0 OID 0)
-- Dependencies: 227
-- Name: unidades_medida_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.unidades_medida_id_seq OWNED BY public.unidades_medida.id;


--
-- TOC entry 243 (class 1259 OID 17115)
-- Name: usuarios; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.usuarios (
    id integer NOT NULL,
    rol_id integer NOT NULL,
    nombre_completo character varying(150) NOT NULL,
    email character varying(150) NOT NULL,
    username character varying(80) NOT NULL,
    password_hash text NOT NULL,
    activo boolean DEFAULT true NOT NULL,
    creado_en timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.usuarios OWNER TO postgres;

--
-- TOC entry 242 (class 1259 OID 17114)
-- Name: usuarios_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.usuarios_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.usuarios_id_seq OWNER TO postgres;

--
-- TOC entry 5284 (class 0 OID 0)
-- Dependencies: 242
-- Name: usuarios_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.usuarios_id_seq OWNED BY public.usuarios.id;


--
-- TOC entry 235 (class 1259 OID 16535)
-- Name: vw_resumen_stock_productos; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.vw_resumen_stock_productos AS
 SELECT p.id,
    p.nombre AS producto,
    d.nombre AS departamento,
    u.abreviatura AS unidad,
    p.precio_unitario,
    p.stock_minimo,
    COALESCE(sum(ia.stock_actual), (0)::numeric) AS stock_total,
        CASE
            WHEN (COALESCE(sum(ia.stock_actual), (0)::numeric) <= (0)::numeric) THEN 'SIN STOCK'::text
            WHEN (COALESCE(sum(ia.stock_actual), (0)::numeric) <= p.stock_minimo) THEN 'STOCK BAJO'::text
            ELSE 'NORMAL'::text
        END AS estado_stock
   FROM (((public.productos p
     LEFT JOIN public.departamentos d ON ((p.departamento_id = d.id)))
     LEFT JOIN public.unidades_medida u ON ((p.unidad_medida_id = u.id)))
     LEFT JOIN public.inventario_almacen ia ON ((ia.producto_id = p.id)))
  GROUP BY p.id, p.nombre, d.nombre, u.abreviatura, p.precio_unitario, p.stock_minimo;


ALTER VIEW public.vw_resumen_stock_productos OWNER TO postgres;

--
-- TOC entry 260 (class 1259 OID 17376)
-- Name: vw_stock_consolidado; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.vw_stock_consolidado AS
 SELECT p.id AS producto_id,
    p.sku,
    p.nombre AS producto,
    d.nombre AS departamento,
    u.abreviatura AS unidad,
    p.precio_unitario,
    p.stock_minimo,
    COALESCE(sum(ia.stock_actual), (0)::numeric) AS stock_total,
    COALESCE(sum(ia.stock_reservado), (0)::numeric) AS stock_reservado_total,
    COALESCE(sum((ia.stock_actual - ia.stock_reservado)), (0)::numeric) AS stock_disponible,
        CASE
            WHEN (COALESCE(sum((ia.stock_actual - ia.stock_reservado)), (0)::numeric) <= (0)::numeric) THEN 'SIN DISPONIBILIDAD'::text
            WHEN (COALESCE(sum((ia.stock_actual - ia.stock_reservado)), (0)::numeric) <= p.stock_minimo) THEN 'STOCK BAJO'::text
            ELSE 'NORMAL'::text
        END AS estado_reposicion
   FROM (((public.productos p
     LEFT JOIN public.departamentos d ON ((p.departamento_id = d.id)))
     LEFT JOIN public.unidades_medida u ON ((p.unidad_medida_id = u.id)))
     LEFT JOIN public.inventario_almacen ia ON ((ia.producto_id = p.id)))
  GROUP BY p.id, p.sku, p.nombre, d.nombre, u.abreviatura, p.precio_unitario, p.stock_minimo;


ALTER VIEW public.vw_stock_consolidado OWNER TO postgres;

--
-- TOC entry 4935 (class 2604 OID 17314)
-- Name: alertas_inventario id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alertas_inventario ALTER COLUMN id SET DEFAULT nextval('public.alertas_inventario_id_seq'::regclass);


--
-- TOC entry 4904 (class 2604 OID 17062)
-- Name: almacenes id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.almacenes ALTER COLUMN id SET DEFAULT nextval('public.almacenes_id_seq'::regclass);


--
-- TOC entry 4925 (class 2604 OID 17235)
-- Name: clientes id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clientes ALTER COLUMN id SET DEFAULT nextval('public.clientes_id_seq'::regclass);


--
-- TOC entry 4907 (class 2604 OID 17079)
-- Name: codigos_producto id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.codigos_producto ALTER COLUMN id SET DEFAULT nextval('public.codigos_producto_id_seq'::regclass);


--
-- TOC entry 4928 (class 2604 OID 17253)
-- Name: cotizaciones id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cotizaciones ALTER COLUMN id SET DEFAULT nextval('public.cotizaciones_id_seq'::regclass);


--
-- TOC entry 4888 (class 2604 OID 16395)
-- Name: departamentos id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.departamentos ALTER COLUMN id SET DEFAULT nextval('public.departamentos_id_seq'::regclass);


--
-- TOC entry 4934 (class 2604 OID 17288)
-- Name: detalle_cotizaciones id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_cotizaciones ALTER COLUMN id SET DEFAULT nextval('public.detalle_cotizaciones_id_seq'::regclass);


--
-- TOC entry 4923 (class 2604 OID 17205)
-- Name: detalle_ordenes_compra id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_ordenes_compra ALTER COLUMN id SET DEFAULT nextval('public.detalle_ordenes_compra_id_seq'::regclass);


--
-- TOC entry 4898 (class 2604 OID 16456)
-- Name: inventario_almacen id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventario_almacen ALTER COLUMN id SET DEFAULT nextval('public.inventario_almacen_id_seq'::regclass);


--
-- TOC entry 4902 (class 2604 OID 16480)
-- Name: movimientos_inventario id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario ALTER COLUMN id SET DEFAULT nextval('public.movimientos_inventario_id_seq'::regclass);


--
-- TOC entry 4919 (class 2604 OID 17167)
-- Name: ordenes_compra id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra ALTER COLUMN id SET DEFAULT nextval('public.ordenes_compra_id_seq'::regclass);


--
-- TOC entry 4939 (class 2604 OID 17348)
-- Name: predicciones_demanda id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.predicciones_demanda ALTER COLUMN id SET DEFAULT nextval('public.predicciones_demanda_id_seq'::regclass);


--
-- TOC entry 4892 (class 2604 OID 16424)
-- Name: productos id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos ALTER COLUMN id SET DEFAULT nextval('public.productos_id_seq'::regclass);


--
-- TOC entry 4915 (class 2604 OID 17146)
-- Name: proveedores id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.proveedores ALTER COLUMN id SET DEFAULT nextval('public.proveedores_id_seq'::regclass);


--
-- TOC entry 4910 (class 2604 OID 17103)
-- Name: roles id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);


--
-- TOC entry 4890 (class 2604 OID 16410)
-- Name: unidades_medida id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.unidades_medida ALTER COLUMN id SET DEFAULT nextval('public.unidades_medida_id_seq'::regclass);


--
-- TOC entry 4912 (class 2604 OID 17118)
-- Name: usuarios id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuarios ALTER COLUMN id SET DEFAULT nextval('public.usuarios_id_seq'::regclass);


--
-- TOC entry 5260 (class 0 OID 17311)
-- Dependencies: 257
-- Data for Name: alertas_inventario; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.alertas_inventario (id, producto_id, almacen_id, tipo_alerta, nivel_riesgo, mensaje, cantidad_sugerida, generado_por_ia, estado, creado_en) FROM stdin;
1	12	5	STOCK_BAJO	ALTO	Existencias bajas de Esmeril Angular frente al stock mínimo; programar reposición.	6.00	t	PENDIENTE	2026-12-03 01:53:34.750344-04
\.


--
-- TOC entry 5240 (class 0 OID 17059)
-- Dependencies: 237
-- Data for Name: almacenes; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.almacenes (id, nombre, tipo, ubicacion_fisica, activo, creado_en) FROM stdin;
5	Piso de Venta (Mostrador)	MOSTRADOR	Planta Baja - Área de Atención	t	2026-12-03 01:53:34.750344-04
6	Depósito Principal	DEPOSITO	Galpón Trasero - Zona A	t	2026-12-03 01:53:34.750344-04
\.


--
-- TOC entry 5254 (class 0 OID 17232)
-- Dependencies: 251
-- Data for Name: clientes; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clientes (id, identificacion, nombre_o_razon_social, tipo_cliente, telefono, email, direccion, creado_en) FROM stdin;
\.


--
-- TOC entry 5242 (class 0 OID 17076)
-- Dependencies: 239
-- Data for Name: codigos_producto; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.codigos_producto (id, producto_id, tipo_codigo, codigo, factor_conversion, creado_en) FROM stdin;
\.


--
-- TOC entry 5256 (class 0 OID 17250)
-- Dependencies: 253
-- Data for Name: cotizaciones; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.cotizaciones (id, cliente_id, usuario_id, codigo_cotizacion, estado, subtotal, impuesto, total, valido_hasta, creado_en) FROM stdin;
\.


--
-- TOC entry 5230 (class 0 OID 16392)
-- Dependencies: 226
-- Data for Name: departamentos; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.departamentos (id, nombre, descripcion, creado_en) FROM stdin;
1	Plomería	Tubos, codos, llaves y accesorios para agua	2026-12-03 01:06:39.695785-04
2	Electricidad	Cables, bombillos, tomacorrientes y breakers	2026-12-03 01:06:39.695785-04
3	Herramientas	Herramientas manuales y eléctricas	2026-12-03 01:06:39.695785-04
4	Pinturas	Pinturas de caucho, aceite, brochas y solventes	2026-12-03 01:06:39.695785-04
\.


--
-- TOC entry 5258 (class 0 OID 17285)
-- Dependencies: 255
-- Data for Name: detalle_cotizaciones; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.detalle_cotizaciones (id, cotizacion_id, producto_id, cantidad, precio_unitario) FROM stdin;
\.


--
-- TOC entry 5252 (class 0 OID 17202)
-- Dependencies: 249
-- Data for Name: detalle_ordenes_compra; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.detalle_ordenes_compra (id, orden_compra_id, producto_id, cantidad_solicitada, cantidad_recibida, costo_unitario) FROM stdin;
\.


--
-- TOC entry 5236 (class 0 OID 16453)
-- Dependencies: 232
-- Data for Name: inventario_almacen; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.inventario_almacen (id, producto_id, tipo_almacen, stock_actual, ubicacion_pasillo, actualizado_en, stock_reservado, almacen_id) FROM stdin;
1	1	Piso de Venta (Mostrador)	50.00	Pasillo 2 - Estante B	2026-12-03 01:06:39.695785-04	0.00	5
2	1	Depósito Principal	200.00	Galpón Central - Rack 4	2026-12-03 01:06:39.695785-04	0.00	6
4	11	Piso de Venta (Mostrador)	25.00	Pasillo 2 - Estante A	2026-12-03 02:03:22.656508-04	0.00	5
5	11	Depósito Principal	60.00	Zona A - Rack 1	2026-12-03 02:03:22.656508-04	0.00	6
6	12	Piso de Venta (Mostrador)	3.00	Vitrina Principal	2026-12-03 02:03:22.656508-04	0.00	5
7	12	Depósito Principal	10.00	Zona A - Rack 3	2026-12-03 02:03:22.656508-04	0.00	6
8	13	Piso de Venta (Mostrador)	12.00	Pasillo 4 - Estante B	2026-12-03 02:03:22.656508-04	0.00	5
9	13	Depósito Principal	30.00	Zona A - Rack 4	2026-12-03 02:03:22.656508-04	0.00	6
\.


--
-- TOC entry 5238 (class 0 OID 16477)
-- Dependencies: 234
-- Data for Name: movimientos_inventario; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.movimientos_inventario (id, producto_id, almacen_origen_id, almacen_destino_id, tipo_movimiento, cantidad, observacion, creado_en, usuario_id, costo_unitario, referencia_documento, motivo) FROM stdin;
3	1	\N	6	ENTRADA	200.00	\N	2026-12-03 01:53:34.750344-04	7	0.95	FAC-00101	Recepción inicial de proveedor
4	1	6	5	TRASLADO	50.00	\N	2026-12-03 01:53:34.750344-04	7	0.95	TRAS-0001	Reposición hacia mostrador
5	12	5	\N	SALIDA	2.00	\N	2026-12-03 01:53:34.750344-04	6	49.50	VTA-0045	Venta directa en mostrador
\.


--
-- TOC entry 5250 (class 0 OID 17164)
-- Dependencies: 247
-- Data for Name: ordenes_compra; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.ordenes_compra (id, proveedor_id, usuario_id, almacen_destino_id, numero_orden, estado, fecha_emision, fecha_entrega_estimada, total_estimado, observaciones) FROM stdin;
\.


--
-- TOC entry 5262 (class 0 OID 17345)
-- Dependencies: 259
-- Data for Name: predicciones_demanda; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.predicciones_demanda (id, producto_id, almacen_id, horizonte_dias, demanda_estimada, confianza_porcentaje, modelo_version, fecha_objetivo, creado_en) FROM stdin;
\.


--
-- TOC entry 5234 (class 0 OID 16421)
-- Dependencies: 230
-- Data for Name: productos; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.productos (id, nombre, descripcion, precio_unitario, departamento_id, unidad_medida_id, codigo_barras, codigo_qr, stock_minimo, creado_en, sku, marca, costo_referencial, activo, actualizado_en) FROM stdin;
11	Tubo PVC Agua Fría 1/2" x 6m	Tubo rígido de PVC presión	4.80	1	1	7591234567891	FERRE-PLOM-001	15.00	2026-12-03 01:42:02.330939-04	PLOM-001	Tubrica	3.10	t	2026-12-03 01:42:02.330939-04
12	Esmeril Angular 4-1/2" 850W	Amoladora eléctrica uso profesional	68.00	3	1	7591234567892	FERRE-HERR-001	4.00	2026-12-03 01:42:02.330939-04	HERR-001	Bosch	49.50	t	2026-12-03 01:42:02.330939-04
13	Pintura Caucho Clase A Blanco	Pintura lavable interior/exterior	22.50	4	4	7591234567893	FERRE-PINT-001	8.00	2026-12-03 01:42:02.330939-04	PINT-001	Montana	16.00	t	2026-12-03 01:42:02.330939-04
1	Cable Nro 12 encamisado	Rollo o corte de cable flexible	1.50	2	2	7591234567890	FERRE-ELEC-012	20.00	2026-12-03 01:06:39.695785-04	ELEC-012	Cabel	0.95	t	2026-12-03 01:24:41.035081-04
\.


--
-- TOC entry 5248 (class 0 OID 17143)
-- Dependencies: 245
-- Data for Name: proveedores; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.proveedores (id, rif_o_identificacion, razon_social, telefono, email, direccion, tiempo_entrega_dias, activo, creado_en) FROM stdin;
\.


--
-- TOC entry 5244 (class 0 OID 17100)
-- Dependencies: 241
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.roles (id, nombre, descripcion, creado_en) FROM stdin;
7	ADMIN	Administrador general con acceso total	2026-12-03 01:53:34.750344-04
8	ALMACEN	Encargado de recepción, traslados y despacho	2026-12-03 01:53:34.750344-04
9	VENTAS	Atención en mostrador y generación de cotizaciones	2026-12-03 01:53:34.750344-04
\.


--
-- TOC entry 5232 (class 0 OID 16407)
-- Dependencies: 228
-- Data for Name: unidades_medida; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.unidades_medida (id, nombre, abreviatura, permite_decimales) FROM stdin;
1	Pieza	pza	t
2	Metros	m	t
3	Kilogramos	kg	t
4	Galón	gal	t
\.


--
-- TOC entry 5246 (class 0 OID 17115)
-- Dependencies: 243
-- Data for Name: usuarios; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.usuarios (id, rol_id, nombre_completo, email, username, password_hash, activo, creado_en) FROM stdin;
6	9	Ana Pérez	ana@ferreteria.local	aperez	hash_demo_ventas_123	t	2026-12-03 01:53:34.750344-04
7	8	Luis Rojas	luis@ferreteria.local	lrojas	hash_demo_almacen_123	t	2026-12-03 01:53:34.750344-04
\.


--
-- TOC entry 5285 (class 0 OID 0)
-- Dependencies: 256
-- Name: alertas_inventario_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.alertas_inventario_id_seq', 1, true);


--
-- TOC entry 5286 (class 0 OID 0)
-- Dependencies: 236
-- Name: almacenes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.almacenes_id_seq', 6, true);


--
-- TOC entry 5287 (class 0 OID 0)
-- Dependencies: 250
-- Name: clientes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.clientes_id_seq', 2, true);


--
-- TOC entry 5288 (class 0 OID 0)
-- Dependencies: 238
-- Name: codigos_producto_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.codigos_producto_id_seq', 1, false);


--
-- TOC entry 5289 (class 0 OID 0)
-- Dependencies: 252
-- Name: cotizaciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.cotizaciones_id_seq', 1, false);


--
-- TOC entry 5290 (class 0 OID 0)
-- Dependencies: 225
-- Name: departamentos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.departamentos_id_seq', 4, true);


--
-- TOC entry 5291 (class 0 OID 0)
-- Dependencies: 254
-- Name: detalle_cotizaciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.detalle_cotizaciones_id_seq', 1, false);


--
-- TOC entry 5292 (class 0 OID 0)
-- Dependencies: 248
-- Name: detalle_ordenes_compra_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.detalle_ordenes_compra_id_seq', 1, false);


--
-- TOC entry 5293 (class 0 OID 0)
-- Dependencies: 231
-- Name: inventario_almacen_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.inventario_almacen_id_seq', 9, true);


--
-- TOC entry 5294 (class 0 OID 0)
-- Dependencies: 233
-- Name: movimientos_inventario_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.movimientos_inventario_id_seq', 5, true);


--
-- TOC entry 5295 (class 0 OID 0)
-- Dependencies: 246
-- Name: ordenes_compra_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.ordenes_compra_id_seq', 1, false);


--
-- TOC entry 5296 (class 0 OID 0)
-- Dependencies: 258
-- Name: predicciones_demanda_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.predicciones_demanda_id_seq', 1, false);


--
-- TOC entry 5297 (class 0 OID 0)
-- Dependencies: 229
-- Name: productos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.productos_id_seq', 13, true);


--
-- TOC entry 5298 (class 0 OID 0)
-- Dependencies: 244
-- Name: proveedores_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.proveedores_id_seq', 2, true);


--
-- TOC entry 5299 (class 0 OID 0)
-- Dependencies: 240
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.roles_id_seq', 9, true);


--
-- TOC entry 5300 (class 0 OID 0)
-- Dependencies: 227
-- Name: unidades_medida_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.unidades_medida_id_seq', 4, true);


--
-- TOC entry 5301 (class 0 OID 0)
-- Dependencies: 242
-- Name: usuarios_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.usuarios_id_seq', 7, true);


--
-- TOC entry 5047 (class 2606 OID 17333)
-- Name: alertas_inventario alertas_inventario_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alertas_inventario
    ADD CONSTRAINT alertas_inventario_pkey PRIMARY KEY (id);


--
-- TOC entry 5005 (class 2606 OID 17074)
-- Name: almacenes almacenes_nombre_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.almacenes
    ADD CONSTRAINT almacenes_nombre_key UNIQUE (nombre);


--
-- TOC entry 5007 (class 2606 OID 17072)
-- Name: almacenes almacenes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.almacenes
    ADD CONSTRAINT almacenes_pkey PRIMARY KEY (id);


--
-- TOC entry 5035 (class 2606 OID 17248)
-- Name: clientes clientes_identificacion_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_identificacion_key UNIQUE (identificacion);


--
-- TOC entry 5037 (class 2606 OID 17246)
-- Name: clientes clientes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_pkey PRIMARY KEY (id);


--
-- TOC entry 5009 (class 2606 OID 17093)
-- Name: codigos_producto codigos_producto_codigo_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.codigos_producto
    ADD CONSTRAINT codigos_producto_codigo_key UNIQUE (codigo);


--
-- TOC entry 5011 (class 2606 OID 17091)
-- Name: codigos_producto codigos_producto_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.codigos_producto
    ADD CONSTRAINT codigos_producto_pkey PRIMARY KEY (id);


--
-- TOC entry 5039 (class 2606 OID 17273)
-- Name: cotizaciones cotizaciones_codigo_cotizacion_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cotizaciones
    ADD CONSTRAINT cotizaciones_codigo_cotizacion_key UNIQUE (codigo_cotizacion);


--
-- TOC entry 5041 (class 2606 OID 17271)
-- Name: cotizaciones cotizaciones_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cotizaciones
    ADD CONSTRAINT cotizaciones_pkey PRIMARY KEY (id);


--
-- TOC entry 4975 (class 2606 OID 16405)
-- Name: departamentos departamentos_nombre_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.departamentos
    ADD CONSTRAINT departamentos_nombre_key UNIQUE (nombre);


--
-- TOC entry 4977 (class 2606 OID 16403)
-- Name: departamentos departamentos_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.departamentos
    ADD CONSTRAINT departamentos_pkey PRIMARY KEY (id);


--
-- TOC entry 5043 (class 2606 OID 17297)
-- Name: detalle_cotizaciones detalle_cotizaciones_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_cotizaciones
    ADD CONSTRAINT detalle_cotizaciones_pkey PRIMARY KEY (id);


--
-- TOC entry 5031 (class 2606 OID 17218)
-- Name: detalle_ordenes_compra detalle_ordenes_compra_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_ordenes_compra
    ADD CONSTRAINT detalle_ordenes_compra_pkey PRIMARY KEY (id);


--
-- TOC entry 4997 (class 2606 OID 16466)
-- Name: inventario_almacen inventario_almacen_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventario_almacen
    ADD CONSTRAINT inventario_almacen_pkey PRIMARY KEY (id);


--
-- TOC entry 5003 (class 2606 OID 16492)
-- Name: movimientos_inventario movimientos_inventario_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_pkey PRIMARY KEY (id);


--
-- TOC entry 5027 (class 2606 OID 17185)
-- Name: ordenes_compra ordenes_compra_numero_orden_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra
    ADD CONSTRAINT ordenes_compra_numero_orden_key UNIQUE (numero_orden);


--
-- TOC entry 5029 (class 2606 OID 17183)
-- Name: ordenes_compra ordenes_compra_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra
    ADD CONSTRAINT ordenes_compra_pkey PRIMARY KEY (id);


--
-- TOC entry 5050 (class 2606 OID 17360)
-- Name: predicciones_demanda predicciones_demanda_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.predicciones_demanda
    ADD CONSTRAINT predicciones_demanda_pkey PRIMARY KEY (id);


--
-- TOC entry 4987 (class 2606 OID 16439)
-- Name: productos productos_codigo_barras_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_codigo_barras_key UNIQUE (codigo_barras);


--
-- TOC entry 4989 (class 2606 OID 16441)
-- Name: productos productos_codigo_qr_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_codigo_qr_key UNIQUE (codigo_qr);


--
-- TOC entry 4991 (class 2606 OID 16437)
-- Name: productos productos_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_pkey PRIMARY KEY (id);


--
-- TOC entry 4993 (class 2606 OID 17052)
-- Name: productos productos_sku_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_sku_key UNIQUE (sku);


--
-- TOC entry 5023 (class 2606 OID 17160)
-- Name: proveedores proveedores_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_pkey PRIMARY KEY (id);


--
-- TOC entry 5025 (class 2606 OID 17162)
-- Name: proveedores proveedores_rif_o_identificacion_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_rif_o_identificacion_key UNIQUE (rif_o_identificacion);


--
-- TOC entry 5013 (class 2606 OID 17113)
-- Name: roles roles_nombre_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_nombre_key UNIQUE (nombre);


--
-- TOC entry 5015 (class 2606 OID 17111)
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- TOC entry 5045 (class 2606 OID 17299)
-- Name: detalle_cotizaciones un_cotizacion_producto; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_cotizaciones
    ADD CONSTRAINT un_cotizacion_producto UNIQUE (cotizacion_id, producto_id);


--
-- TOC entry 5033 (class 2606 OID 17220)
-- Name: detalle_ordenes_compra un_oc_producto; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_ordenes_compra
    ADD CONSTRAINT un_oc_producto UNIQUE (orden_compra_id, producto_id);


--
-- TOC entry 4999 (class 2606 OID 16468)
-- Name: inventario_almacen un_producto_por_almacen; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventario_almacen
    ADD CONSTRAINT un_producto_por_almacen UNIQUE (producto_id, tipo_almacen);


--
-- TOC entry 4979 (class 2606 OID 16419)
-- Name: unidades_medida unidades_medida_abreviatura_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.unidades_medida
    ADD CONSTRAINT unidades_medida_abreviatura_key UNIQUE (abreviatura);


--
-- TOC entry 4981 (class 2606 OID 16417)
-- Name: unidades_medida unidades_medida_nombre_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.unidades_medida
    ADD CONSTRAINT unidades_medida_nombre_key UNIQUE (nombre);


--
-- TOC entry 4983 (class 2606 OID 16415)
-- Name: unidades_medida unidades_medida_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.unidades_medida
    ADD CONSTRAINT unidades_medida_pkey PRIMARY KEY (id);


--
-- TOC entry 5017 (class 2606 OID 17134)
-- Name: usuarios usuarios_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_email_key UNIQUE (email);


--
-- TOC entry 5019 (class 2606 OID 17132)
-- Name: usuarios usuarios_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_pkey PRIMARY KEY (id);


--
-- TOC entry 5021 (class 2606 OID 17136)
-- Name: usuarios usuarios_username_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_username_key UNIQUE (username);


--
-- TOC entry 5048 (class 1259 OID 17375)
-- Name: idx_alertas_estado_riesgo; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_alertas_estado_riesgo ON public.alertas_inventario USING btree (estado, nivel_riesgo);


--
-- TOC entry 4994 (class 1259 OID 17372)
-- Name: idx_inventario_almacen_prod; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_inventario_almacen_prod ON public.inventario_almacen USING btree (producto_id);


--
-- TOC entry 4995 (class 1259 OID 16475)
-- Name: idx_inventario_tipo_almacen; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_inventario_tipo_almacen ON public.inventario_almacen USING btree (tipo_almacen);


--
-- TOC entry 5000 (class 1259 OID 17374)
-- Name: idx_movimientos_fecha; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_movimientos_fecha ON public.movimientos_inventario USING btree (creado_en DESC);


--
-- TOC entry 5001 (class 1259 OID 17373)
-- Name: idx_movimientos_producto; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_movimientos_producto ON public.movimientos_inventario USING btree (producto_id);


--
-- TOC entry 4984 (class 1259 OID 16474)
-- Name: idx_productos_departamento; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_productos_departamento ON public.productos USING btree (departamento_id);


--
-- TOC entry 4985 (class 1259 OID 17371)
-- Name: idx_productos_unidad; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_productos_unidad ON public.productos USING btree (unidad_medida_id);


--
-- TOC entry 5070 (class 2606 OID 17339)
-- Name: alertas_inventario alertas_inventario_almacen_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alertas_inventario
    ADD CONSTRAINT alertas_inventario_almacen_id_fkey FOREIGN KEY (almacen_id) REFERENCES public.almacenes(id) ON DELETE SET NULL;


--
-- TOC entry 5071 (class 2606 OID 17334)
-- Name: alertas_inventario alertas_inventario_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alertas_inventario
    ADD CONSTRAINT alertas_inventario_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE CASCADE;


--
-- TOC entry 5059 (class 2606 OID 17094)
-- Name: codigos_producto codigos_producto_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.codigos_producto
    ADD CONSTRAINT codigos_producto_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE CASCADE;


--
-- TOC entry 5066 (class 2606 OID 17274)
-- Name: cotizaciones cotizaciones_cliente_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cotizaciones
    ADD CONSTRAINT cotizaciones_cliente_id_fkey FOREIGN KEY (cliente_id) REFERENCES public.clientes(id) ON DELETE SET NULL;


--
-- TOC entry 5067 (class 2606 OID 17279)
-- Name: cotizaciones cotizaciones_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cotizaciones
    ADD CONSTRAINT cotizaciones_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.usuarios(id) ON DELETE SET NULL;


--
-- TOC entry 5068 (class 2606 OID 17300)
-- Name: detalle_cotizaciones detalle_cotizaciones_cotizacion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_cotizaciones
    ADD CONSTRAINT detalle_cotizaciones_cotizacion_id_fkey FOREIGN KEY (cotizacion_id) REFERENCES public.cotizaciones(id) ON DELETE CASCADE;


--
-- TOC entry 5069 (class 2606 OID 17305)
-- Name: detalle_cotizaciones detalle_cotizaciones_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_cotizaciones
    ADD CONSTRAINT detalle_cotizaciones_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE RESTRICT;


--
-- TOC entry 5064 (class 2606 OID 17221)
-- Name: detalle_ordenes_compra detalle_ordenes_compra_orden_compra_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_ordenes_compra
    ADD CONSTRAINT detalle_ordenes_compra_orden_compra_id_fkey FOREIGN KEY (orden_compra_id) REFERENCES public.ordenes_compra(id) ON DELETE CASCADE;


--
-- TOC entry 5065 (class 2606 OID 17226)
-- Name: detalle_ordenes_compra detalle_ordenes_compra_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.detalle_ordenes_compra
    ADD CONSTRAINT detalle_ordenes_compra_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE RESTRICT;


--
-- TOC entry 5053 (class 2606 OID 17415)
-- Name: inventario_almacen inventario_almacen_almacen_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventario_almacen
    ADD CONSTRAINT inventario_almacen_almacen_id_fkey FOREIGN KEY (almacen_id) REFERENCES public.almacenes(id) ON DELETE RESTRICT;


--
-- TOC entry 5054 (class 2606 OID 16469)
-- Name: inventario_almacen inventario_almacen_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.inventario_almacen
    ADD CONSTRAINT inventario_almacen_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE CASCADE;


--
-- TOC entry 5055 (class 2606 OID 17405)
-- Name: movimientos_inventario movimientos_inventario_almacen_destino_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_almacen_destino_id_fkey FOREIGN KEY (almacen_destino_id) REFERENCES public.almacenes(id) ON DELETE RESTRICT;


--
-- TOC entry 5056 (class 2606 OID 17400)
-- Name: movimientos_inventario movimientos_inventario_almacen_origen_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_almacen_origen_id_fkey FOREIGN KEY (almacen_origen_id) REFERENCES public.almacenes(id) ON DELETE RESTRICT;


--
-- TOC entry 5057 (class 2606 OID 16493)
-- Name: movimientos_inventario movimientos_inventario_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE RESTRICT;


--
-- TOC entry 5058 (class 2606 OID 17384)
-- Name: movimientos_inventario movimientos_inventario_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.usuarios(id) ON DELETE SET NULL;


--
-- TOC entry 5061 (class 2606 OID 17196)
-- Name: ordenes_compra ordenes_compra_almacen_destino_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra
    ADD CONSTRAINT ordenes_compra_almacen_destino_id_fkey FOREIGN KEY (almacen_destino_id) REFERENCES public.almacenes(id) ON DELETE RESTRICT;


--
-- TOC entry 5062 (class 2606 OID 17186)
-- Name: ordenes_compra ordenes_compra_proveedor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra
    ADD CONSTRAINT ordenes_compra_proveedor_id_fkey FOREIGN KEY (proveedor_id) REFERENCES public.proveedores(id) ON DELETE RESTRICT;


--
-- TOC entry 5063 (class 2606 OID 17191)
-- Name: ordenes_compra ordenes_compra_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ordenes_compra
    ADD CONSTRAINT ordenes_compra_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.usuarios(id) ON DELETE SET NULL;


--
-- TOC entry 5072 (class 2606 OID 17366)
-- Name: predicciones_demanda predicciones_demanda_almacen_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.predicciones_demanda
    ADD CONSTRAINT predicciones_demanda_almacen_id_fkey FOREIGN KEY (almacen_id) REFERENCES public.almacenes(id) ON DELETE SET NULL;


--
-- TOC entry 5073 (class 2606 OID 17361)
-- Name: predicciones_demanda predicciones_demanda_producto_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.predicciones_demanda
    ADD CONSTRAINT predicciones_demanda_producto_id_fkey FOREIGN KEY (producto_id) REFERENCES public.productos(id) ON DELETE CASCADE;


--
-- TOC entry 5051 (class 2606 OID 16442)
-- Name: productos productos_departamento_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_departamento_id_fkey FOREIGN KEY (departamento_id) REFERENCES public.departamentos(id) ON DELETE SET NULL;


--
-- TOC entry 5052 (class 2606 OID 16447)
-- Name: productos productos_unidad_medida_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_unidad_medida_id_fkey FOREIGN KEY (unidad_medida_id) REFERENCES public.unidades_medida(id) ON DELETE RESTRICT;


--
-- TOC entry 5060 (class 2606 OID 17137)
-- Name: usuarios usuarios_rol_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_rol_id_fkey FOREIGN KEY (rol_id) REFERENCES public.roles(id) ON DELETE RESTRICT;


-- Completed on 2026-12-06 15:37:03

--
-- PostgreSQL database dump complete
--

\unrestrict oBoZ5dgsfRHs7VHNcAxB8e2IRlcVeMW2j28DQbse0ox5VcOo3YdRuaqF1eeBjyZ

