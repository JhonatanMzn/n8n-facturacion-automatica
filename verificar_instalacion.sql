-- ============================================================================
-- SCRIPT DE VERIFICACIÓN DE INSTALACIÓN
-- Sistema de Facturación Automática
-- ============================================================================
-- 
-- Este script verifica que todas las tablas, índices, triggers y funciones
-- se hayan creado correctamente en la base de datos.
--
-- Ejecuta este script después de ejecutar schema.sql para verificar
-- que la instalación fue exitosa.
--
-- ============================================================================

-- ============================================================================
-- 1. VERIFICAR TABLAS
-- ============================================================================

\echo '========================================'
\echo 'VERIFICACIÓN DE TABLAS'
\echo '========================================'

SELECT 
    '✓' as estado,
    table_name as tabla,
    (SELECT COUNT(*) 
     FROM information_schema.columns 
     WHERE table_name = t.table_name) as columnas
FROM information_schema.tables t
WHERE table_schema = 'public'
    AND table_name IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables')
ORDER BY table_name;

-- Verificar si faltan tablas
SELECT 
    CASE 
        WHEN COUNT(*) = 5 THEN '✓ Todas las tablas existen'
        ELSE '✗ Faltan ' || (5 - COUNT(*)) || ' tabla(s)'
    END as resultado
FROM information_schema.tables
WHERE table_schema = 'public'
    AND table_name IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables');

-- ============================================================================
-- 2. VERIFICAR COLUMNAS PRINCIPALES
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE COLUMNAS CLAVE'
\echo '========================================'

-- Verificar columnas de clientes
SELECT 
    CASE 
        WHEN COUNT(*) >= 8 THEN '✓ clientes: Columnas correctas'
        ELSE '✗ clientes: Faltan columnas'
    END as verificacion
FROM information_schema.columns
WHERE table_name = 'clientes' 
    AND column_name IN ('id', 'ruc', 'razon_social', 'email', 'telefono', 'direccion', 'created_at', 'updated_at');

-- Verificar columnas de facturas
SELECT 
    CASE 
        WHEN COUNT(*) >= 10 THEN '✓ facturas: Columnas correctas'
        ELSE '✗ facturas: Faltan columnas'
    END as verificacion
FROM information_schema.columns
WHERE table_name = 'facturas' 
    AND column_name IN ('id', 'numero_factura', 'cliente_id', 'fecha_emision', 'fecha_vencimiento', 
                       'subtotal', 'igv', 'total', 'estado', 'created_at', 'updated_at');

-- ============================================================================
-- 3. VERIFICAR CONSTRAINTS Y FOREIGN KEYS
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE RELACIONES (FOREIGN KEYS)'
\echo '========================================'

SELECT
    tc.constraint_name,
    tc.table_name,
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
    ON tc.constraint_name = kcu.constraint_name
    AND tc.table_schema = kcu.table_schema
JOIN information_schema.constraint_column_usage AS ccu
    ON ccu.constraint_name = tc.constraint_name
    AND ccu.table_schema = tc.table_schema
WHERE tc.constraint_type = 'FOREIGN KEY'
    AND tc.table_schema = 'public'
    AND tc.table_name IN ('facturas', 'factura_items', 'pagos')
ORDER BY tc.table_name, tc.constraint_name;

-- ============================================================================
-- 4. VERIFICAR ÍNDICES
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE ÍNDICES'
\echo '========================================'

SELECT
    tablename,
    indexname,
    CASE 
        WHEN indexname IS NOT NULL THEN '✓'
        ELSE '✗'
    END as estado
FROM pg_indexes
WHERE schemaname = 'public'
    AND tablename IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables')
ORDER BY tablename, indexname;

-- Contar índices por tabla
SELECT 
    tablename,
    COUNT(*) as cantidad_indices,
    CASE 
        WHEN tablename = 'clientes' AND COUNT(*) >= 3 THEN '✓'
        WHEN tablename = 'facturas' AND COUNT(*) >= 6 THEN '✓'
        WHEN tablename = 'factura_items' AND COUNT(*) >= 1 THEN '✓'
        WHEN tablename = 'pagos' AND COUNT(*) >= 3 THEN '✓'
        WHEN tablename = 'transacciones_contables' AND COUNT(*) >= 3 THEN '✓'
        ELSE '✗'
    END as estado
FROM pg_indexes
WHERE schemaname = 'public'
    AND tablename IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables')
GROUP BY tablename
ORDER BY tablename;

-- ============================================================================
-- 5. VERIFICAR TRIGGERS
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE TRIGGERS'
\echo '========================================'

SELECT
    trigger_name,
    event_object_table as tabla,
    action_timing as cuando,
    event_manipulation as evento,
    CASE 
        WHEN trigger_name IS NOT NULL THEN '✓'
        ELSE '✗'
    END as estado
FROM information_schema.triggers
WHERE trigger_schema = 'public'
ORDER BY event_object_table, trigger_name;

-- Verificar triggers específicos
SELECT 
    CASE 
        WHEN COUNT(*) >= 3 THEN '✓ Triggers principales creados'
        ELSE '✗ Faltan triggers (' || COUNT(*) || '/3)'
    END as verificacion
FROM information_schema.triggers
WHERE trigger_schema = 'public'
    AND trigger_name IN (
        'generar_numero_factura_trigger',
        'update_clientes_updated_at',
        'update_facturas_updated_at',
        'verificar_factura_vencida_trigger'
    );

-- ============================================================================
-- 6. VERIFICAR FUNCIONES
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE FUNCIONES'
\echo '========================================'

SELECT
    routine_name as funcion,
    routine_type as tipo,
    CASE 
        WHEN routine_name IS NOT NULL THEN '✓'
        ELSE '✗'
    END as estado
FROM information_schema.routines
WHERE routine_schema = 'public'
    AND routine_name IN (
        'generar_numero_factura',
        'update_updated_at_column',
        'verificar_factura_vencida',
        'obtener_estadisticas_facturacion'
    )
ORDER BY routine_name;

-- ============================================================================
-- 7. VERIFICAR EXTENSIONES
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE EXTENSIONES'
\echo '========================================'

SELECT
    extname as extension,
    CASE 
        WHEN extname = 'uuid-ossp' THEN '✓ uuid-ossp instalada'
        ELSE '✗ uuid-ossp NO instalada'
    END as estado
FROM pg_extension
WHERE extname = 'uuid-ossp';

-- ============================================================================
-- 8. VERIFICAR VISTAS
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN DE VISTAS'
\echo '========================================'

SELECT
    table_name as vista,
    CASE 
        WHEN table_name = 'vista_facturas_completas' THEN '✓'
        ELSE '✗'
    END as estado
FROM information_schema.views
WHERE table_schema = 'public'
    AND table_name = 'vista_facturas_completas';

-- ============================================================================
-- 9. PRUEBA FUNCIONAL: CREAR CLIENTE Y FACTURA DE PRUEBA
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'PRUEBA FUNCIONAL'
\echo '========================================'
\echo 'Creando cliente y factura de prueba...'

-- Limpiar datos de prueba anteriores (si existen)
DELETE FROM factura_items WHERE factura_id IN (
    SELECT id FROM facturas WHERE numero_factura LIKE 'FAC-%TEST%'
);
DELETE FROM facturas WHERE numero_factura LIKE 'FAC-%TEST%';
DELETE FROM clientes WHERE ruc = '99999999999';

-- Crear cliente de prueba
INSERT INTO clientes (ruc, razon_social, email, telefono, direccion)
VALUES ('99999999999', 'Cliente de Prueba', 'test@ejemplo.com', '999999999', 'Dirección de Prueba')
ON CONFLICT (ruc) DO NOTHING
RETURNING id as cliente_id_creado, razon_social;

-- Crear factura de prueba
DO $$
DECLARE
    cliente_test_id UUID;
    factura_test_id UUID;
BEGIN
    -- Obtener ID del cliente de prueba
    SELECT id INTO cliente_test_id 
    FROM clientes 
    WHERE ruc = '99999999999';
    
    IF cliente_test_id IS NULL THEN
        RAISE NOTICE '✗ No se pudo crear el cliente de prueba';
        RETURN;
    END IF;
    
    -- Crear factura (el número se generará automáticamente)
    INSERT INTO facturas (
        cliente_id, 
        fecha_emision, 
        fecha_vencimiento, 
        subtotal, 
        igv, 
        total, 
        estado
    )
    VALUES (
        cliente_test_id,
        CURRENT_DATE,
        CURRENT_DATE + INTERVAL '30 days',
        100.00,
        18.00,
        118.00,
        'pendiente'
    )
    RETURNING id, numero_factura INTO factura_test_id;
    
    -- Crear ítem de prueba
    INSERT INTO factura_items (
        factura_id,
        descripcion,
        cantidad,
        precio_unitario,
        subtotal
    )
    VALUES (
        factura_test_id,
        'Ítem de Prueba',
        1,
        100.00,
        100.00
    );
    
    RAISE NOTICE '✓ Cliente de prueba creado';
    RAISE NOTICE '✓ Factura de prueba creada: %', factura_test_id;
    RAISE NOTICE '✓ Ítem de prueba creado';
    
    -- Verificar que el número de factura se generó
    SELECT numero_factura INTO factura_test_id
    FROM facturas
    WHERE id = factura_test_id;
    
    IF factura_test_id IS NOT NULL THEN
        RAISE NOTICE '✓ Número de factura generado automáticamente: %', factura_test_id;
    ELSE
        RAISE NOTICE '✗ ERROR: El número de factura NO se generó automáticamente';
    END IF;
    
    -- Limpiar datos de prueba
    DELETE FROM factura_items WHERE factura_id = factura_test_id;
    DELETE FROM facturas WHERE id = factura_test_id;
    DELETE FROM clientes WHERE id = cliente_test_id;
    
    RAISE NOTICE '✓ Datos de prueba eliminados';
END $$;

-- ============================================================================
-- 10. RESUMEN FINAL
-- ============================================================================

\echo ''
\echo '========================================'
\echo 'RESUMEN DE VERIFICACIÓN'
\echo '========================================'

SELECT
    'Tablas' as componente,
    COUNT(*) as cantidad,
    CASE WHEN COUNT(*) = 5 THEN '✓ OK' ELSE '✗ FALTA' END as estado
FROM information_schema.tables
WHERE table_schema = 'public'
    AND table_name IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables')

UNION ALL

SELECT
    'Índices',
    COUNT(*),
    CASE WHEN COUNT(*) >= 16 THEN '✓ OK' ELSE '✗ FALTAN' END
FROM pg_indexes
WHERE schemaname = 'public'
    AND tablename IN ('clientes', 'facturas', 'factura_items', 'pagos', 'transacciones_contables')

UNION ALL

SELECT
    'Triggers',
    COUNT(*),
    CASE WHEN COUNT(*) >= 4 THEN '✓ OK' ELSE '✗ FALTAN' END
FROM information_schema.triggers
WHERE trigger_schema = 'public'
    AND trigger_name IN (
        'generar_numero_factura_trigger',
        'update_clientes_updated_at',
        'update_facturas_updated_at',
        'verificar_factura_vencida_trigger'
    )

UNION ALL

SELECT
    'Funciones',
    COUNT(*),
    CASE WHEN COUNT(*) >= 4 THEN '✓ OK' ELSE '✗ FALTAN' END
FROM information_schema.routines
WHERE routine_schema = 'public'
    AND routine_name IN (
        'generar_numero_factura',
        'update_updated_at_column',
        'verificar_factura_vencida',
        'obtener_estadisticas_facturacion'
    );

\echo ''
\echo '========================================'
\echo 'VERIFICACIÓN COMPLETA'
\echo '========================================'
\echo 'Revisa los resultados arriba.'
\echo 'Si todo muestra ✓, la instalación fue exitosa.'
\echo '========================================'

