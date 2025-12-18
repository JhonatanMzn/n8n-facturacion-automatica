# Script de Creación de Base de Datos - Sistema de Facturación Automática

Este directorio contiene el script SQL necesario para crear todas las tablas, índices, triggers y funciones requeridas por el sistema de facturación automática.

## 📋 Archivos Incluidos

- **`schema.sql`**: Script principal de creación de base de datos

## 🗄️ Estructura de la Base de Datos

El script crea las siguientes tablas:

1. **`clientes`** - Información de clientes
   - RUC, razón social, email, teléfono, dirección
   - Validación de RUC (11 dígitos) y formato de email

2. **`facturas`** - Facturas emitidas
   - Número de factura (generado automáticamente)
   - Relación con clientes
   - Fechas de emisión y vencimiento
   - Subtotal, IGV, total
   - Estados: pendiente, pagada, vencida, cancelada

3. **`factura_items`** - Ítems de cada factura
   - Descripción, cantidad, precio unitario, subtotal
   - Relación con facturas

4. **`pagos`** - Pagos realizados
   - Relación con facturas
   - Fecha de pago, monto, comisión

5. **`transacciones_contables`** - Transacciones contables adicionales
   - Fecha, tipo, monto, descripción

## 🚀 Cómo Ejecutar el Script

### Opción 1: En Supabase (Recomendado)

1. Ve a tu proyecto en [Supabase](https://supabase.com)
2. Navega a **SQL Editor**
3. Copia el contenido completo de `schema.sql`
4. Pega el contenido en el editor
5. Haz clic en **Run** o presiona `Ctrl+Enter`
6. Verifica que todas las tablas se crearon correctamente

### Opción 2: En PostgreSQL Local

Si estás usando PostgreSQL localmente:

```bash
# Opción A: Desde la línea de comandos
psql -U tu_usuario -d nombre_base_datos -f schema.sql

# Opción B: Desde psql
psql -U tu_usuario -d nombre_base_datos
\i schema.sql
```

### Opción 3: Usando un Cliente GUI (pgAdmin, DBeaver, etc.)

1. Abre tu cliente de base de datos favorito
2. Conéctate a tu base de datos PostgreSQL/Supabase
3. Abre el archivo `schema.sql`
4. Ejecuta todo el script

## ⚙️ Características del Script

### ✅ Funcionalidades Automáticas

1. **Generación automática de UUIDs** - Todos los IDs se generan automáticamente
2. **Número de factura automático** - Formato: `FAC-YYYY-XXXX` (ejemplo: `FAC-2025-0001`)
3. **Actualización automática de timestamps** - `updated_at` se actualiza automáticamente
4. **Validación de facturas vencidas** - Las facturas pendientes se marcan como vencidas automáticamente

### 🔒 Validaciones y Constraints

- **RUC**: Debe tener exactamente 11 dígitos y ser único
- **Email**: Validación de formato de email
- **Fechas**: La fecha de vencimiento no puede ser anterior a la fecha de emisión
- **Montos**: Todos los montos deben ser positivos
- **Estados**: Solo acepta valores válidos (pendiente, pagada, vencida, cancelada)

### 📊 Índices Optimizados

El script crea índices en las columnas más consultadas para mejorar el rendimiento:
- Búsquedas por RUC, email
- Filtros por estado, fechas
- Consultas de relaciones (foreign keys)

### 🔄 Triggers Incluidos

1. **`generar_numero_factura_trigger`** - Genera automáticamente el número de factura
2. **`update_updated_at_trigger`** - Actualiza el campo `updated_at` en modificaciones
3. **`verificar_factura_vencida_trigger`** - Marca facturas como vencidas si corresponde

## 🔍 Verificación Post-Ejecución

Después de ejecutar el script, verifica que todo se creó correctamente:

```sql
-- Ver todas las tablas creadas
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public'
ORDER BY table_name;

-- Verificar estructura de una tabla
\d clientes
\d facturas

-- Verificar triggers
SELECT trigger_name, event_object_table, action_statement
FROM information_schema.triggers
WHERE trigger_schema = 'public';

-- Verificar índices
SELECT indexname, tablename
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

## 📝 Notas Importantes

### ⚠️ Advertencias

1. **No ejecutes el script dos veces sin revisar**: Si las tablas ya existen, el script usará `CREATE TABLE IF NOT EXISTS`, pero puede fallar si hay conflictos.

2. **Datos existentes**: Si necesitas resetear la base de datos, descomenta las líneas `DROP TABLE` al inicio del script (líneas 62-66). **CUIDADO**: Esto eliminará todos los datos.

3. **Extensiones requeridas**: El script requiere la extensión `uuid-ossp`. En Supabase está habilitada por defecto, pero en PostgreSQL local puede que necesites instalarla.

### 💡 Consejos

1. **Backup antes de ejecutar**: Si ya tienes datos, haz un backup antes de ejecutar el script.

2. **Ejecución en producción**: Revisa y prueba el script primero en un entorno de desarrollo.

3. **Permisos**: Asegúrate de tener los permisos necesarios para crear tablas, índices y triggers.

## 🐛 Solución de Problemas

### Error: "extension uuid-ossp does not exist"

**Solución**: Ejecuta manualmente:
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

### Error: "relation already exists"

**Solución**: Las tablas ya existen. Si quieres recrearlas, primero elimínalas o comenta las líneas de creación.

### Error: "permission denied"

**Solución**: Verifica que tu usuario tenga permisos de `CREATE`, `ALTER`, etc. en la base de datos.

### Los números de factura no se generan automáticamente

**Solución**: Verifica que el trigger esté creado:
```sql
SELECT * FROM pg_trigger WHERE tgname = 'generar_numero_factura_trigger';
```

Si no existe, el trigger se creó automáticamente. Intenta insertar una factura y debería funcionar.

## 📚 Estructura de Datos Esperada

### Formato de Número de Factura

El número de factura se genera automáticamente con el formato:
```
FAC-YYYY-XXXX
```
Donde:
- `FAC`: Prefijo fijo
- `YYYY`: Año de emisión (4 dígitos)
- `XXXX`: Número secuencial (4 dígitos con ceros a la izquierda)

Ejemplo: `FAC-2025-0001`, `FAC-2025-0002`, etc.

### Estados de Factura Válidos

- `pendiente`: Factura creada, pendiente de pago
- `pagada`: Factura pagada completamente
- `vencida`: Factura pendiente con fecha de vencimiento pasada
- `cancelada`: Factura cancelada

## 🔗 Relaciones Entre Tablas

```
clientes (1) ──────< (N) facturas
facturas (1) ──────< (N) factura_items
facturas (1) ──────< (N) pagos
```

## 📞 Soporte

Si encuentras problemas o tienes preguntas:

1. Revisa los mensajes de error en la consola SQL
2. Verifica que todas las extensiones estén instaladas
3. Consulta la documentación de PostgreSQL/Supabase

## ✅ Checklist de Ejecución

- [ ] Leí las advertencias y notas importantes
- [ ] Hice backup de datos existentes (si aplica)
- [ ] Verifiqué que tengo permisos necesarios
- [ ] Ejecuté el script completo
- [ ] Verifiqué que todas las tablas se crearon
- [ ] Verifiqué que los triggers funcionan
- [ ] Probé crear un cliente de prueba
- [ ] Probé crear una factura de prueba

---

**Última actualización**: 2025
**Versión del script**: 1.0.0

