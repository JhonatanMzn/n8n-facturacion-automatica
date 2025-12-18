-- ============================================================================
-- SCRIPT DE CREACIÓN DE BASE DE DATOS - SISTEMA DE FACTURACIÓN AUTOMÁTICA
-- PostgreSQL
-- ============================================================================
-- 
-- Este script crea todas las tablas necesarias para el sistema de facturación
-- automática con n8n. Ejecutar este script en PostgreSQL/Supabase para
-- configurar la base de datos completa.
--
-- Orden de ejecución:
-- 1. Extensiones
-- 2. Tablas (en orden de dependencias)
-- 3. Índices
-- 4. Triggers
-- 5. Datos iniciales (opcional)
--
-- ============================================================================

-- ============================================================================
-- 1. EXTENSIONES
-- ============================================================================

-- Habilitar extensión para generar UUIDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- 2. ELIMINACIÓN DE TABLAS EXISTENTES (OPCIONAL - SOLO PARA RESETEAR)
-- ============================================================================
-- Descomentar las siguientes líneas si necesitas eliminar y recrear todas las tablas
-- CUIDADO: Esto eliminará todos los datos existentes

-- DROP TABLE IF EXISTS transacciones_contables CASCADE;
-- DROP TABLE IF EXISTS pagos CASCADE;
-- DROP TABLE IF EXISTS factura_items CASCADE;
-- DROP TABLE IF EXISTS facturas CASCADE;
-- DROP TABLE IF EXISTS clientes CASCADE;

-- ============================================================================
-- 3. CREACIÓN DE TABLAS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- TABLA: clientes
-- ----------------------------------------------------------------------------
-- Almacena la información de los clientes de la empresa

CREATE TABLE IF NOT EXISTS clientes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ruc VARCHAR(11) NOT NULL UNIQUE,
    razon_social VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    telefono VARCHAR(20),
    direccion TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT chk_ruc_length CHECK (LENGTH(ruc) = 11),
    CONSTRAINT chk_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

-- Comentarios de la tabla
COMMENT ON TABLE clientes IS 'Almacena información de los clientes del sistema';
COMMENT ON COLUMN clientes.id IS 'Identificador único del cliente (UUID)';
COMMENT ON COLUMN clientes.ruc IS 'RUC del cliente - 11 dígitos (único)';
COMMENT ON COLUMN clientes.razon_social IS 'Razón social o nombre del cliente';
COMMENT ON COLUMN clientes.email IS 'Correo electrónico del cliente';
COMMENT ON COLUMN clientes.telefono IS 'Número de teléfono (opcional)';
COMMENT ON COLUMN clientes.direccion IS 'Dirección fiscal del cliente (opcional)';

-- ----------------------------------------------------------------------------
-- TABLA: facturas
-- ----------------------------------------------------------------------------
-- Almacena las facturas emitidas

CREATE TABLE IF NOT EXISTS facturas (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    numero_factura VARCHAR(50) UNIQUE,
    cliente_id UUID NOT NULL,
    fecha_emision DATE NOT NULL,
    fecha_vencimiento DATE NOT NULL,
    subtotal DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    igv DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    total DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign keys
    CONSTRAINT fk_factura_cliente 
        FOREIGN KEY (cliente_id) 
        REFERENCES clientes(id) 
        ON DELETE RESTRICT 
        ON UPDATE CASCADE,
    
    -- Constraints
    CONSTRAINT chk_fecha_valida 
        CHECK (fecha_vencimiento >= fecha_emision),
    CONSTRAINT chk_estado_valido 
        CHECK (estado IN ('pendiente', 'pagada', 'vencida', 'cancelada')),
    CONSTRAINT chk_montos_positivos 
        CHECK (subtotal >= 0 AND igv >= 0 AND total >= 0),
    CONSTRAINT chk_total_correcto 
        CHECK (ABS(total - (subtotal + igv)) < 0.01)  -- Permite pequeñas diferencias de redondeo
);

-- Comentarios de la tabla
COMMENT ON TABLE facturas IS 'Almacena las facturas emitidas por la empresa';
COMMENT ON COLUMN facturas.id IS 'Identificador único de la factura (UUID)';
COMMENT ON COLUMN facturas.numero_factura IS 'Número de factura único (generado automáticamente por trigger)';
COMMENT ON COLUMN facturas.cliente_id IS 'Referencia al cliente';
COMMENT ON COLUMN facturas.fecha_emision IS 'Fecha de emisión de la factura';
COMMENT ON COLUMN facturas.fecha_vencimiento IS 'Fecha de vencimiento para el pago';
COMMENT ON COLUMN facturas.subtotal IS 'Subtotal de la factura (sin IGV)';
COMMENT ON COLUMN facturas.igv IS 'Impuesto General a las Ventas (18%)';
COMMENT ON COLUMN facturas.total IS 'Total de la factura (subtotal + IGV)';
COMMENT ON COLUMN facturas.estado IS 'Estado de la factura: pendiente, pagada, vencida, cancelada';

-- ----------------------------------------------------------------------------
-- TABLA: factura_items
-- ----------------------------------------------------------------------------
-- Almacena los ítems (líneas) de cada factura

CREATE TABLE IF NOT EXISTS factura_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    factura_id UUID NOT NULL,
    descripcion VARCHAR(500) NOT NULL,
    cantidad DECIMAL(10, 2) NOT NULL,
    precio_unitario DECIMAL(12, 2) NOT NULL,
    subtotal DECIMAL(12, 2) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign keys
    CONSTRAINT fk_item_factura 
        FOREIGN KEY (factura_id) 
        REFERENCES facturas(id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE,
    
    -- Constraints
    CONSTRAINT chk_cantidad_positiva 
        CHECK (cantidad > 0),
    CONSTRAINT chk_precio_positivo 
        CHECK (precio_unitario >= 0),
    CONSTRAINT chk_subtotal_positivo 
        CHECK (subtotal >= 0),
    CONSTRAINT chk_subtotal_correcto 
        CHECK (ABS(subtotal - (cantidad * precio_unitario)) < 0.01)
);

-- Comentarios de la tabla
COMMENT ON TABLE factura_items IS 'Almacena los ítems o líneas de cada factura';
COMMENT ON COLUMN factura_items.id IS 'Identificador único del ítem (UUID)';
COMMENT ON COLUMN factura_items.factura_id IS 'Referencia a la factura';
COMMENT ON COLUMN factura_items.descripcion IS 'Descripción del ítem o servicio';
COMMENT ON COLUMN factura_items.cantidad IS 'Cantidad del ítem';
COMMENT ON COLUMN factura_items.precio_unitario IS 'Precio unitario del ítem';
COMMENT ON COLUMN factura_items.subtotal IS 'Subtotal del ítem (cantidad × precio_unitario)';

-- ----------------------------------------------------------------------------
-- TABLA: pagos
-- ----------------------------------------------------------------------------
-- Almacena los pagos realizados

CREATE TABLE IF NOT EXISTS pagos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    factura_id UUID NOT NULL,
    fecha_pago DATE NOT NULL,
    monto DECIMAL(12, 2) NOT NULL,
    comision DECIMAL(12, 2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign keys
    CONSTRAINT fk_pago_factura 
        FOREIGN KEY (factura_id) 
        REFERENCES facturas(id) 
        ON DELETE RESTRICT 
        ON UPDATE CASCADE,
    
    -- Constraints
    CONSTRAINT chk_monto_positivo 
        CHECK (monto > 0),
    CONSTRAINT chk_comision_positiva 
        CHECK (comision >= 0)
);

-- Comentarios de la tabla
COMMENT ON TABLE pagos IS 'Almacena los pagos realizados sobre las facturas';
COMMENT ON COLUMN pagos.id IS 'Identificador único del pago (UUID)';
COMMENT ON COLUMN pagos.factura_id IS 'Referencia a la factura pagada';
COMMENT ON COLUMN pagos.fecha_pago IS 'Fecha en que se realizó el pago';
COMMENT ON COLUMN pagos.monto IS 'Monto pagado';
COMMENT ON COLUMN pagos.comision IS 'Comisión aplicada (opcional)';

-- ----------------------------------------------------------------------------
-- TABLA: transacciones_contables
-- ----------------------------------------------------------------------------
-- Almacena transacciones contables adicionales

CREATE TABLE IF NOT EXISTS transacciones_contables (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    fecha DATE NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    monto DECIMAL(12, 2) NOT NULL,
    descripcion TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT chk_monto_no_cero 
        CHECK (monto != 0)
);

-- Comentarios de la tabla
COMMENT ON TABLE transacciones_contables IS 'Almacena transacciones contables adicionales';
COMMENT ON COLUMN transacciones_contables.id IS 'Identificador único de la transacción (UUID)';
COMMENT ON COLUMN transacciones_contables.fecha IS 'Fecha de la transacción';
COMMENT ON COLUMN transacciones_contables.tipo IS 'Tipo de transacción';
COMMENT ON COLUMN transacciones_contables.monto IS 'Monto de la transacción';
COMMENT ON COLUMN transacciones_contables.descripcion IS 'Descripción detallada de la transacción';

-- ============================================================================
-- 4. ÍNDICES PARA MEJORAR EL RENDIMIENTO
-- ============================================================================

-- Índices para la tabla clientes
CREATE INDEX IF NOT EXISTS idx_clientes_ruc ON clientes(ruc);
CREATE INDEX IF NOT EXISTS idx_clientes_email ON clientes(email);
CREATE INDEX IF NOT EXISTS idx_clientes_created_at ON clientes(created_at DESC);

-- Índices para la tabla facturas
CREATE INDEX IF NOT EXISTS idx_facturas_cliente_id ON facturas(cliente_id);
CREATE INDEX IF NOT EXISTS idx_facturas_numero ON facturas(numero_factura);
CREATE INDEX IF NOT EXISTS idx_facturas_estado ON facturas(estado);
CREATE INDEX IF NOT EXISTS idx_facturas_fecha_emision ON facturas(fecha_emision DESC);
CREATE INDEX IF NOT EXISTS idx_facturas_fecha_vencimiento ON facturas(fecha_vencimiento);
CREATE INDEX IF NOT EXISTS idx_facturas_created_at ON facturas(created_at DESC);

-- Índices para la tabla factura_items
CREATE INDEX IF NOT EXISTS idx_factura_items_factura_id ON factura_items(factura_id);

-- Índices para la tabla pagos
CREATE INDEX IF NOT EXISTS idx_pagos_factura_id ON pagos(factura_id);
CREATE INDEX IF NOT EXISTS idx_pagos_fecha_pago ON pagos(fecha_pago DESC);
CREATE INDEX IF NOT EXISTS idx_pagos_created_at ON pagos(created_at DESC);

-- Índices para la tabla transacciones_contables
CREATE INDEX IF NOT EXISTS idx_transacciones_fecha ON transacciones_contables(fecha DESC);
CREATE INDEX IF NOT EXISTS idx_transacciones_tipo ON transacciones_contables(tipo);
CREATE INDEX IF NOT EXISTS idx_transacciones_created_at ON transacciones_contables(created_at DESC);

-- ============================================================================
-- 5. TRIGGERS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- FUNCIÓN: Actualizar updated_at automáticamente
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger para actualizar updated_at en clientes
DROP TRIGGER IF EXISTS update_clientes_updated_at ON clientes;
CREATE TRIGGER update_clientes_updated_at
    BEFORE UPDATE ON clientes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger para actualizar updated_at en facturas
DROP TRIGGER IF EXISTS update_facturas_updated_at ON facturas;
CREATE TRIGGER update_facturas_updated_at
    BEFORE UPDATE ON facturas
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ----------------------------------------------------------------------------
-- FUNCIÓN: Generar número de factura automáticamente
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION generar_numero_factura()
RETURNS TRIGGER AS $$
DECLARE
    anio_actual INTEGER;
    siguiente_numero INTEGER;
    nuevo_numero VARCHAR(50);
BEGIN
    -- Si ya tiene número, no generar uno nuevo
    IF NEW.numero_factura IS NOT NULL AND NEW.numero_factura != '' THEN
        RETURN NEW;
    END IF;
    
    -- Obtener el año actual
    anio_actual := EXTRACT(YEAR FROM NEW.fecha_emision);
    
    -- Obtener el siguiente número secuencial para este año
    SELECT COALESCE(MAX(CAST(SUBSTRING(numero_factura FROM '(\d+)$') AS INTEGER)), 0) + 1
    INTO siguiente_numero
    FROM facturas
    WHERE numero_factura LIKE 'FAC-' || anio_actual || '-%';
    
    -- Formato: FAC-YYYY-XXXX (ejemplo: FAC-2025-0001)
    nuevo_numero := 'FAC-' || anio_actual || '-' || LPAD(siguiente_numero::TEXT, 4, '0');
    
    NEW.numero_factura := nuevo_numero;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger para generar número de factura antes de insertar
DROP TRIGGER IF EXISTS generar_numero_factura_trigger ON facturas;
CREATE TRIGGER generar_numero_factura_trigger
    BEFORE INSERT ON facturas
    FOR EACH ROW
    EXECUTE FUNCTION generar_numero_factura();

-- ----------------------------------------------------------------------------
-- FUNCIÓN: Verificar y actualizar estado de factura vencida
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION verificar_factura_vencida()
RETURNS TRIGGER AS $$
BEGIN
    -- Si la factura está pendiente y la fecha de vencimiento ya pasó, marcarla como vencida
    IF NEW.estado = 'pendiente' AND NEW.fecha_vencimiento < CURRENT_DATE THEN
        NEW.estado := 'vencida';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger para verificar facturas vencidas antes de insertar o actualizar
DROP TRIGGER IF EXISTS verificar_factura_vencida_trigger ON facturas;
CREATE TRIGGER verificar_factura_vencida_trigger
    BEFORE INSERT OR UPDATE ON facturas
    FOR EACH ROW
    EXECUTE FUNCTION verificar_factura_vencida();

-- ============================================================================
-- 6. VISTAS ÚTILES (OPCIONAL)
-- ============================================================================

-- Vista para obtener facturas con información completa del cliente
CREATE OR REPLACE VIEW vista_facturas_completas AS
SELECT 
    f.id,
    f.numero_factura,
    f.fecha_emision,
    f.fecha_vencimiento,
    f.subtotal,
    f.igv,
    f.total,
    f.estado,
    f.created_at,
    f.updated_at,
    c.id AS cliente_id,
    c.ruc AS cliente_ruc,
    c.razon_social AS cliente_razon_social,
    c.email AS cliente_email,
    c.telefono AS cliente_telefono,
    c.direccion AS cliente_direccion
FROM facturas f
INNER JOIN clientes c ON f.cliente_id = c.id;

COMMENT ON VIEW vista_facturas_completas IS 'Vista que combina información de facturas con datos completos del cliente';

-- ============================================================================
-- 7. FUNCIONES DE UTILIDAD
-- ============================================================================

-- Función para obtener estadísticas generales
CREATE OR REPLACE FUNCTION obtener_estadisticas_facturacion()
RETURNS TABLE (
    total_facturado DECIMAL,
    facturas_pendientes BIGINT,
    igv_recaudado DECIMAL,
    cantidad_facturas BIGINT,
    comisiones_totales DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(SUM(f.total), 0) AS total_facturado,
        COUNT(*) FILTER (WHERE f.estado = 'pendiente') AS facturas_pendientes,
        COALESCE(SUM(f.igv), 0) AS igv_recaudado,
        COUNT(*) AS cantidad_facturas,
        COALESCE(SUM(p.comision), 0) AS comisiones_totales
    FROM facturas f
    LEFT JOIN pagos p ON f.id = p.factura_id;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION obtener_estadisticas_facturacion() IS 'Retorna estadísticas generales de facturación';

-- ============================================================================
-- 8. POLÍTICAS DE SEGURIDAD (Para Supabase Row Level Security - OPCIONAL)
-- ============================================================================
-- Descomentar y ajustar según tus necesidades de seguridad en Supabase

-- ALTER TABLE clientes ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE facturas ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE factura_items ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE pagos ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE transacciones_contables ENABLE ROW LEVEL SECURITY;

-- ============================================================================
-- FIN DEL SCRIPT
-- ============================================================================

-- Mensaje de confirmación
DO $$
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE 'SCRIPT EJECUTADO EXITOSAMENTE';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Tablas creadas:';
    RAISE NOTICE '  - clientes';
    RAISE NOTICE '  - facturas';
    RAISE NOTICE '  - factura_items';
    RAISE NOTICE '  - pagos';
    RAISE NOTICE '  - transacciones_contables';
    RAISE NOTICE '';
    RAISE NOTICE 'Índices, triggers y funciones creados.';
    RAISE NOTICE 'La base de datos está lista para usar.';
    RAISE NOTICE '========================================';
END $$;

