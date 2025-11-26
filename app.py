"""
Aplicación Principal - Plataforma de Facturación Automática
Base de datos: Supabase (directo)
n8n: Solo para procesos de facturación
"""
import streamlit as st
from config import SupabaseClient, N8NClient

# Configuración de la página
st.set_page_config(
    page_title="Plataforma de Facturación",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para mejorar la apariencia
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border: 1px solid #dee2e6;
    }
    .feature-box h3 {
        color: #1f77b4;
        margin-top: 0;
    }
    .feature-box p {
        color: #495057;
    }
    .feature-box ul {
        color: #6c757d;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """Inicializa el estado de la sesión"""
    if 'db_client' not in st.session_state:
        st.session_state.db_client = SupabaseClient()
    
    if 'n8n_client' not in st.session_state:
        st.session_state.n8n_client = N8NClient()
    
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'Inicio'

def render_sidebar():
    """Renderiza el menú lateral"""
    with st.sidebar:
        st.markdown("## 💼 Facturación")
        st.markdown("Sistema Automático")
        st.markdown("---")
        
        # Navegación
        st.markdown("### 📋 Menú")
        
        pages = {
            "🏠 Inicio": "Inicio",
            "📊 Dashboard": "Dashboard",
            "📄 Facturas": "Facturas",
            "👥 Clientes": "Clientes",
            "📈 Reportes": "Reportes",
            "⚙️ Configuración": "Configuración"
        }
        
        for display_name, page_name in pages.items():
            if st.button(
                display_name,
                key=f"nav_{page_name}",
                use_container_width=True,
                type="primary" if st.session_state.current_page == page_name else "secondary"
            ):
                st.session_state.current_page = page_name
                st.rerun()
        
        st.markdown("---")
        
        # Estado de conexión
        st.markdown("### 🔌 Estado")
        
        db = st.session_state.db_client
        if db.health_check():
            st.success("✅ Supabase conectado")
        else:
            st.error("❌ Supabase desconectado")
            st.warning("Verifica credenciales")
        
        # n8n es opcional
        n8n = st.session_state.n8n_client
        if n8n.base_url and n8n.health_check():
            st.info("✅ n8n disponible")
        else:
            st.caption("ℹ️ n8n no configurado")
        
        st.markdown("---")
        st.markdown("### ℹ️ Info")
        st.caption("Versión: 1.0.0")
        st.caption("© 2025 Sistema de Facturación")

def render_home():
    """Renderiza la página de inicio"""
    st.markdown('<div class="main-header">💼 Plataforma de Facturación Automática</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Sistema integrado con n8n para gestión completa de facturación</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Características principales
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-box">
            <h3>📄 Gestión de Facturas</h3>
            <p>Crea, consulta y gestiona facturas de forma automática</p>
            <ul>
                <li>Generación automática</li>
                <li>Cálculo de IGV</li>
                <li>Estados y seguimiento</li>
                <li>Exportación PDF</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-box">
            <h3>👥 Clientes</h3>
            <p>Administra tu cartera de clientes</p>
            <ul>
                <li>Registro completo</li>
                <li>Validación RUC</li>
                <li>Historial</li>
                <li>Análisis</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-box">
            <h3>📊 Reportes</h3>
            <p>Análisis y estadísticas en tiempo real</p>
            <ul>
                <li>Dashboard interactivo</li>
                <li>Gráficos dinámicos</li>
                <li>Exportación</li>
                <li>Tendencias</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Acciones rápidas
    st.markdown("### 🚀 Acciones Rápidas")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📄 Nueva Factura", use_container_width=True, type="primary"):
            st.session_state.current_page = "Facturas"
            st.rerun()
    
    with col2:
        if st.button("👤 Nuevo Cliente", use_container_width=True):
            st.session_state.current_page = "Clientes"
            st.rerun()
    
    with col3:
        if st.button("📊 Ver Dashboard", use_container_width=True):
            st.session_state.current_page = "Dashboard"
            st.rerun()
    
    with col4:
        if st.button("📈 Reportes", use_container_width=True):
            st.session_state.current_page = "Reportes"
            st.rerun()
    
    st.markdown("---")
    
    # Información de integración
    st.markdown("### 🔧 Arquitectura")
    
    db = st.session_state.db_client
    n8n = st.session_state.n8n_client
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("""
        **¿Cómo funciona?**
        
        📊 **Base de Datos (Supabase):**
        - Todas las operaciones de lectura y escritura
        - Clientes, facturas, pagos, transacciones
        - Conexión directa desde la aplicación
        
        ⚡ **n8n (Opcional):**
        - Solo para procesos de facturación
        - Generar PDFs
        - Enviar emails
        - Integración SUNAT
        """)
    
    with col2:
        st.markdown("**Estado de Conexiones:**")
        if db.health_check():
            st.success("✅ Supabase OK")
        else:
            st.error("❌ Supabase Error")
        
        if n8n.base_url and n8n.health_check():
            st.success("✅ n8n OK")
        else:
            st.info("ℹ️ n8n No configurado")
    
    # Guía rápida
    with st.expander("📖 Guía de Inicio Rápido"):
        st.markdown("""
        ### Pasos para comenzar:
        
        1. **Verifica Supabase:**
           - El indicador debe mostrar "✅ Supabase conectado"
           - Si no, verifica `.streamlit/secrets.toml`
           
        2. **Crea tu base de datos:**
           - Ejecuta los scripts SQL en Supabase
           - Crea las tablas necesarias (clientes, facturas, etc.)
        
        3. **¡Empieza a usar!**
           - Ve al Dashboard para ver el resumen
           - Crea tu primer cliente
           - Genera tu primera factura
        
        4. **n8n (Opcional):**
           - Solo si necesitas generar PDFs o enviar emails
           - Configura en `.streamlit/secrets.toml`
        """)

def render_page_content(page_name: str):
    """Renderiza el contenido de cada página"""
    if page_name == "Dashboard":
        from pages.dashboard import render_dashboard
        render_dashboard()
    elif page_name == "Clientes":
        from pages.clientes import render_clientes
        render_clientes()
    elif page_name == "Facturas":
        from pages.facturas import render_facturas
        render_facturas()
    elif page_name == "Reportes":
        from pages.reportes import render_reportes
        render_reportes()
    elif page_name == "Configuración":
        from pages.configuracion import render_configuracion
        render_configuracion()
    else:
        render_placeholder(page_name)

def render_placeholder(page_name: str):
    """Renderiza una página placeholder para páginas en desarrollo"""
    st.title(f"{page_name}")
    st.info(f"La página {page_name} está en desarrollo. Vamos paso a paso construyendo cada vista.")
    
    st.markdown(f"""
    ### 🚧 En Construcción
    
    Esta vista se implementará en el siguiente paso del desarrollo.
    
    **Características planificadas para {page_name}:**
    """)
    
    if page_name == "Dashboard":
        st.markdown("""
        - Métricas principales (total facturado, pendientes, etc.)
        - Gráficos de facturación mensual
        - Estado de facturas
        - Actividad reciente
        """)
    elif page_name == "Facturas":
        st.markdown("""
        - Listado de facturas con filtros
        - Crear nueva factura
        - Detalle de factura
        - Exportar a PDF
        """)
    elif page_name == "Clientes":
        st.markdown("""
        - Listado de clientes
        - Crear nuevo cliente
        - Análisis por cliente
        - Historial de facturación
        """)
    elif page_name == "Reportes":
        st.markdown("""
        - Reportes generales
        - Análisis de tendencias
        - Exportación de datos
        """)
    elif page_name == "Configuración":
        st.markdown("""
        - Configuración de n8n
        - Parámetros de la aplicación
        - Información del sistema
        """)
    
    if st.button("⬅️ Volver al Inicio"):
        st.session_state.current_page = "Inicio"
        st.rerun()

def main():
    """Función principal"""
    # Inicializar sesión
    init_session_state()
    
    # Renderizar sidebar
    render_sidebar()
    
    # Renderizar contenido según la página actual
    current_page = st.session_state.current_page
    
    if current_page == "Inicio":
        render_home()
    else:
        render_page_content(current_page)

if __name__ == "__main__":
    main()

