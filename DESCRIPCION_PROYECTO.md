# Descripción del Proyecto: Sistema de Facturación Automática con n8n

## 1. INTRODUCCIÓN Y PROPÓSITO

El proyecto consiste en el desarrollo de una **plataforma web de facturación automática** diseñada para gestionar el ciclo completo de facturación electrónica en empresas. El sistema permite la creación, gestión, seguimiento y análisis de facturas, así como la administración de clientes, con capacidades de automatización mediante integración con n8n para procesos como el envío de correos electrónicos y la generación de documentos PDF.

### Objetivos Principales
- Automatizar el proceso de facturación electrónica
- Gestionar el ciclo completo de facturas (creación, edición, seguimiento, pago)
- Administrar la cartera de clientes con validaciones de RUC
- Generar reportes y análisis en tiempo real
- Integrar procesos automatizados mediante webhooks de n8n
- Facilitar la exportación de documentos (PDF) y comunicación con clientes

## 2. ARQUITECTURA Y COMPONENTES DEL SISTEMA

### 2.1 Arquitectura General

El sistema sigue una arquitectura de **aplicación web monolítica** con los siguientes componentes:

1. **Frontend/Interfaz de Usuario**: Aplicación web desarrollada con Streamlit
2. **Backend/API**: Clientes de integración (Supabase y n8n) directamente desde la aplicación
3. **Base de Datos**: Supabase (PostgreSQL en la nube)
4. **Automatización**: n8n para procesos de facturación y comunicación

### 2.2 Componentes Principales

#### A. Aplicación Principal (`app.py`)
- Punto de entrada de la aplicación
- Gestión de estado de sesión
- Navegación entre módulos
- Configuración de la interfaz de usuario

#### B. Módulos de Páginas (`pages/`)
- **Dashboard** (`dashboard.py`): Vista principal con métricas y visualizaciones
- **Facturas** (`facturas.py`): Gestión completa de facturas (CRUD)
- **Clientes** (`clientes.py`): Administración de clientes
- **Reportes** (`reportes.py`): Análisis y reportes
- **Configuración** (`configuracion.py`): Configuración del sistema

#### C. Clientes de Integración (`config/`)
- **SupabaseClient** (`supabase_client.py`): Cliente para operaciones de base de datos
- **N8NClient** (`n8n_client.py`): Cliente para comunicación con n8n vía webhooks

## 3. TECNOLOGÍAS Y HERRAMIENTAS UTILIZADAS

### 3.1 Lenguaje de Programación y Framework

- **Python 3.9**: Lenguaje de programación principal
- **Streamlit 1.28.0**: Framework para desarrollo de aplicaciones web interactivas
  - Permite crear interfaces de usuario rápidamente
  - Soporte nativo para visualizaciones de datos
  - Gestión de estado de sesión integrada

### 3.2 Base de Datos y Almacenamiento

- **Supabase 2.0.3**: Plataforma Backend-as-a-Service (BaaS)
  - Base de datos PostgreSQL en la nube
  - API REST automática
  - Autenticación y seguridad integrada
  - Cliente Python oficial (`supabase`)

### 3.3 Procesamiento y Análisis de Datos

- **Pandas 2.0.3**: Manipulación y análisis de datos estructurados
  - Procesamiento de facturas y clientes
  - Agregaciones y cálculos estadísticos
  - Transformación de datos para visualizaciones

- **Plotly 5.15.0**: Biblioteca para visualizaciones interactivas
  - Gráficos de barras, pastel, líneas
  - Dashboards interactivos
  - Integración nativa con Streamlit

### 3.4 Generación de Documentos

- **FPDF2 2.7.8**: Biblioteca para generación de archivos PDF
  - Creación de facturas en formato PDF
  - Formato profesional con encabezados y estilos
  - Exportación de documentos facturables

### 3.5 Comunicación y Automatización

- **n8n**: Plataforma de automatización de flujos de trabajo
  - Webhooks para integración con el sistema
  - Automatización de envío de correos electrónicos
  - Procesamiento de facturas y comunicación con clientes
  - Integración potencial con SUNAT (Superintendencia Nacional de Aduanas y de Administración Tributaria del Perú)

- **Requests 2.31.0**: Biblioteca HTTP para Python
  - Comunicación con APIs externas
  - Envío de peticiones a webhooks de n8n
  - Manejo de respuestas y errores

### 3.6 Utilidades y Herramientas Adicionales

- **OpenPyXL 3.1.2**: Manipulación de archivos Excel (para exportación de datos)
- **HTTPX 0.24.1**: Cliente HTTP asíncrono (dependencia de Supabase)

### 3.7 Contenedorización y Despliegue

- **Docker**: Contenedorización de la aplicación
  - `Dockerfile`: Configuración de imagen Docker
  - `docker-compose.yml`: Orquestación de servicios
  - Despliegue en entornos de producción

- **Python 3.9-slim**: Imagen base de Docker
  - Entorno ligero para la aplicación
  - Instalación de dependencias del sistema
  - Configuración de salud y reinicio automático

## 4. FUNCIONALIDADES PRINCIPALES

### 4.1 Gestión de Clientes

- **Registro de Clientes**: Creación de clientes con validación de RUC (11 dígitos)
- **Edición de Información**: Actualización de datos de clientes
- **Búsqueda y Filtrado**: Búsqueda por razón social, RUC o email
- **Validaciones**: Validación de formato de RUC y email
- **Historial de Facturación**: Visualización de facturas asociadas a cada cliente
- **Análisis por Cliente**: Métricas y estadísticas por cliente

### 4.2 Gestión de Facturas

- **Creación de Facturas**: 
  - Selección de cliente
  - Agregación de ítems (descripción, cantidad, precio unitario)
  - Cálculo automático de subtotal, IGV (18%) y total
  - Fechas de emisión y vencimiento
  - Generación automática de número de factura

- **Edición de Facturas**: Modificación de información y estados
- **Estados de Factura**: 
  - Pendiente
  - Pagada
  - Vencida
  - Cancelada

- **Búsqueda y Filtrado**: Filtrado por estado, búsqueda por número de factura o RUC
- **Visualización de Detalles**: Información completa de factura, cliente e ítems
- **Generación de PDF**: Exportación de facturas en formato PDF
- **Envío por Email**: Integración con n8n para envío automático de facturas por correo

### 4.3 Dashboard y Visualizaciones

- **Métricas Principales**:
  - Total facturado
  - Facturas pendientes
  - IGV recaudado
  - Cantidad de facturas

- **Visualizaciones Interactivas**:
  - Gráfico de pastel: Distribución de facturas por estado
  - Gráfico de barras: Montos por estado
  - Gráfico de evolución temporal: Facturación mensual
  - Top clientes por facturación

- **Actividad Reciente**: Listado de últimas facturas creadas
- **Alertas**: Notificaciones de facturas vencidas y próximas a vencer

### 4.4 Análisis y Reportes

- **Análisis de Facturas**:
  - Distribución por estado
  - Evolución temporal
  - Top clientes
  - Tendencias de facturación

- **Análisis de Clientes**:
  - Clientes activos vs inactivos
  - Promedio de facturas por cliente
  - Clientes sin facturas

### 4.5 Integración con n8n

- **Webhooks**: Comunicación con flujos de trabajo de n8n
- **Envío de Emails**: Automatización del envío de facturas por correo electrónico
- **Generación de PDFs**: Procesamiento de documentos mediante n8n (opcional)
- **Integración SUNAT**: Capacidad de integración con sistemas de facturación electrónica (futuro)

## 5. ESTRUCTURA DE BASE DE DATOS

### 5.1 Tablas Principales

#### Tabla: `clientes`
- `id`: Identificador único (UUID)
- `ruc`: RUC del cliente (11 dígitos, único)
- `razon_social`: Razón social del cliente
- `email`: Correo electrónico
- `telefono`: Número de teléfono (opcional)
- `direccion`: Dirección fiscal (opcional)
- `created_at`: Fecha de creación
- `updated_at`: Fecha de actualización

#### Tabla: `facturas`
- `id`: Identificador único (UUID)
- `numero_factura`: Número de factura (generado automáticamente por trigger)
- `cliente_id`: Referencia al cliente (foreign key)
- `fecha_emision`: Fecha de emisión
- `fecha_vencimiento`: Fecha de vencimiento
- `subtotal`: Subtotal de la factura
- `igv`: Impuesto General a las Ventas (18%)
- `total`: Total de la factura
- `estado`: Estado de la factura (pendiente, pagada, vencida, cancelada)
- `created_at`: Fecha de creación
- `updated_at`: Fecha de actualización

#### Tabla: `factura_items`
- `id`: Identificador único (UUID)
- `factura_id`: Referencia a la factura (foreign key)
- `descripcion`: Descripción del ítem
- `cantidad`: Cantidad del ítem
- `precio_unitario`: Precio unitario
- `subtotal`: Subtotal del ítem

#### Tabla: `pagos`
- `id`: Identificador único (UUID)
- `factura_id`: Referencia a la factura (foreign key)
- `fecha_pago`: Fecha de pago
- `monto`: Monto del pago
- `comision`: Comisión (opcional)
- `created_at`: Fecha de creación

#### Tabla: `transacciones_contables`
- `id`: Identificador único (UUID)
- `fecha`: Fecha de la transacción
- `tipo`: Tipo de transacción
- `monto`: Monto de la transacción
- `descripcion`: Descripción de la transacción
- `created_at`: Fecha de creación

### 5.2 Relaciones

- Un cliente puede tener múltiples facturas (relación uno a muchos)
- Una factura puede tener múltiples ítems (relación uno a muchos)
- Una factura puede tener múltiples pagos (relación uno a muchos)

## 6. FLUJOS DE TRABAJO PRINCIPALES

### 6.1 Flujo de Creación de Factura

1. Usuario selecciona cliente o crea uno nuevo
2. Usuario agrega ítems a la factura (descripción, cantidad, precio)
3. Sistema calcula automáticamente subtotal, IGV y total
4. Usuario ingresa fechas de emisión y vencimiento
5. Sistema genera número de factura automáticamente (trigger en base de datos)
6. Factura se guarda en Supabase
7. Ítems se guardan en la tabla `factura_items`
8. Usuario puede generar PDF o enviar por email mediante n8n

### 6.2 Flujo de Envío de Factura por Email

1. Usuario selecciona factura y hace clic en "Enviar Email"
2. Sistema obtiene datos de la factura y cliente desde Supabase
3. Sistema construye payload con información de factura e ítems
4. Sistema envía payload al webhook de n8n
5. n8n procesa el webhook y envía correo electrónico al cliente
6. Sistema muestra confirmación al usuario

### 6.3 Flujo de Generación de PDF

1. Usuario selecciona factura y hace clic en "Generar PDF"
2. Sistema obtiene datos de factura, cliente e ítems desde Supabase
3. Sistema genera PDF utilizando FPDF2
4. PDF se genera en memoria y se ofrece para descarga
5. Usuario descarga el archivo PDF

## 7. CARACTERÍSTICAS TÉCNICAS

### 7.1 Validaciones

- **RUC**: Validación de 11 dígitos
- **Email**: Validación de formato de email
- **Fechas**: Validación de que fecha de vencimiento no sea anterior a fecha de emisión
- **Campos Obligatorios**: Validación de campos requeridos antes de guardar

### 7.2 Seguridad

- **Credenciales**: Almacenamiento seguro de credenciales en `.streamlit/secrets.toml`
- **Conexión Segura**: Comunicación HTTPS con Supabase y n8n
- **Validación de Datos**: Validación de entrada de datos en el cliente
- **Health Checks**: Verificación de conexión con servicios externos

### 7.3 Rendimiento

- **Consultas Optimizadas**: Uso de consultas eficientes en Supabase
- **Caché de Sesión**: Gestión de estado en sesión de Streamlit
- **Límites de Datos**: Limitación de resultados en consultas grandes
- **Carga Asíncrona**: Uso de spinners durante operaciones asíncronas

## 8. DESPLIEGUE Y CONFIGURACIÓN

### 8.1 Requisitos del Sistema

- Python 3.9 o superior
- Docker y Docker Compose (para despliegue en contenedores)
- Credenciales de Supabase (URL y API Key)
- URL de webhook de n8n (opcional)

### 8.2 Configuración

1. **Instalación de Dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configuración de Secrets**:
   - Crear archivo `.streamlit/secrets.toml`
   - Configurar credenciales de Supabase y n8n

3. **Ejecución Local**:
   ```bash
   streamlit run app.py
   ```

4. **Ejecución con Docker**:
   ```bash
   docker-compose up
   ```

### 8.3 Variables de Entorno

- `SUPABASE_URL`: URL de la instancia de Supabase
- `SUPABASE_KEY`: API Key de Supabase
- `N8N_BASE_URL`: URL base de n8n (opcional)
- `N8N_EMAIL_WEBHOOK_URL`: URL del webhook de n8n para envío de emails (opcional)

## 9. CONCLUSIONES Y APORTES

El proyecto desarrolla una solución completa de facturación automática que integra:

1. **Interfaz de Usuario Moderna**: Utilizando Streamlit para una experiencia de usuario intuitiva
2. **Base de Datos en la Nube**: Supabase para almacenamiento escalable y seguro
3. **Automatización**: Integración con n8n para procesos automatizados
4. **Análisis en Tiempo Real**: Dashboard con métricas y visualizaciones interactivas
5. **Generación de Documentos**: Exportación de facturas en formato PDF
6. **Comunicación Automatizada**: Envío automático de facturas por correo electrónico

El sistema es escalable, mantenible y fácil de desplegar, proporcionando una solución completa para la gestión de facturación en pequeñas y medianas empresas.

## 10. TECNOLOGÍAS Y VERSIONES ESPECÍFICAS

### Stack Tecnológico Completo

- **Lenguaje**: Python 3.9
- **Framework Web**: Streamlit 1.28.0
- **Base de Datos**: Supabase 2.0.3 (PostgreSQL)
- **Procesamiento de Datos**: Pandas 2.0.3
- **Visualizaciones**: Plotly 5.15.0
- **Generación de PDFs**: FPDF2 2.7.8
- **Comunicación HTTP**: Requests 2.31.0, HTTPX 0.24.1
- **Manipulación de Excel**: OpenPyXL 3.1.2
- **Contenedorización**: Docker, Docker Compose
- **Automatización**: n8n (plataforma externa)

### Herramientas de Desarrollo

- **Control de Versiones**: Git
- **Entorno de Desarrollo**: Visual Studio Code / Cursor
- **Gestión de Dependencias**: pip, requirements.txt
- **Despliegue**: Docker, Docker Compose

## 11. METODOLOGÍA DE DESARROLLO

### 11.1 Enfoque de Desarrollo

- **Desarrollo Iterativo**: Construcción incremental de funcionalidades
- **Modularidad**: Separación de concerns en módulos independientes
- **Reutilización de Código**: Componentes reutilizables para operaciones comunes
- **Validación Continua**: Validación de datos en cada etapa del proceso

### 11.2 Estructura del Código

- **Organización Modular**: Separación por funcionalidades (páginas, config, utils)
- **Cliente de Base de Datos**: Abstracción de operaciones de base de datos
- **Cliente de n8n**: Abstracción de comunicación con n8n
- **Componentes de UI**: Funciones reutilizables para renderizado de componentes

### 11.3 Pruebas y Validación

- **Pruebas Manuales**: Validación de funcionalidades mediante pruebas manuales
- **Validación de Datos**: Validación de entrada en formularios
- **Health Checks**: Verificación de conexión con servicios externos
- **Manejo de Errores**: Gestión de errores en operaciones de base de datos y APIs

---

**Nota para el Autor**: Esta descripción está lista para ser adaptada a tu artículo académico. Puedes ajustar el formato, agregar más detalles técnicos específicos, o reorganizar las secciones según los requisitos de tu institución. La información está estructurada de manera que puedas extraer fácilmente las secciones de "Materiales y Métodos" para tu artículo.

