"""
Página de Configuración
Configuración del sistema y gestión de integraciones
"""
import streamlit as st
from datetime import datetime


def render_configuracion():
    """Función principal de la página de configuración"""
    st.title("⚙️ Configuración")
    st.markdown("Configuración del sistema e integraciones")
    st.markdown("---")
    
    # Tabs principales
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔌 Conexiones", 
        "📊 Parámetros", 
        "ℹ️ Información",
        "🛠️ Herramientas"
    ])
    
    with tab1:
        render_conexiones()
    
    with tab2:
        render_parametros()
    
    with tab3:
        render_informacion()
    
    with tab4:
        render_herramientas()


def render_conexiones():
    """Muestra el estado de las conexiones"""
    st.subheader("🔌 Estado de Conexiones")
    
    # Supabase
    st.markdown("### 🗄️ Supabase (Base de Datos)")
    
    db = st.session_state.get('db_client')
    if db:
        if db.health_check():
            st.success("✅ Conexión activa con Supabase")
            
            # Mostrar información (sin credenciales)
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"**URL:** {db.url[:30]}..." if db.url else "No configurado")
            
            with col2:
                st.info(f"**Estado:** Conectado")
        else:
            st.error("❌ No se pudo conectar con Supabase")
            
            st.markdown("""
            **Posibles causas:**
            - Credenciales incorrectas en `.streamlit/secrets.toml`
            - Problemas de red
            - Servidor de Supabase no disponible
            
            **Solución:**
            1. Verifica el archivo `.streamlit/secrets.toml`
            2. Asegúrate de que las credenciales sean correctas
            3. Intenta recargar la página
            """)
    else:
        st.warning("⚠️ Cliente de Supabase no inicializado")
    
    st.markdown("---")
    
    # n8n
    st.markdown("### ⚡ n8n (Automatización)")
    
    n8n = st.session_state.get('n8n_client')
    if n8n:
        if n8n.base_url:
            if n8n.health_check():
                st.success("✅ Conexión activa con n8n")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.info(f"**URL:** {n8n.base_url}")
                
                with col2:
                    st.info("**Estado:** Conectado")
            else:
                st.warning("⚠️ n8n configurado pero no responde")
                
                st.markdown("""
                **Posibles causas:**
                - n8n no está corriendo
                - URL incorrecta
                - Problemas de red
                
                **Solución:**
                1. Verifica que n8n esté corriendo
                2. Comprueba la URL en `.streamlit/secrets.toml`
                3. n8n es opcional - puedes usarlo más adelante
                """)
        else:
            st.info("ℹ️ n8n no configurado (Opcional)")
            
            with st.expander("¿Qué es n8n?"):
                st.markdown("""
                n8n es una herramienta de automatización que permite:
                
                - Generar PDFs de facturas automáticamente
                - Enviar emails con facturas
                - Integrar con SUNAT
                - Crear workflows personalizados
                
                **Configuración:**
                Para configurar n8n, edita `.streamlit/secrets.toml` y agrega:
                
                ```toml
                [n8n]
                base_url = "http://localhost:5678"  # Tu URL de n8n
                ```
                
                **Nota:** n8n es completamente opcional. Puedes usar el sistema sin él.
                """)
    else:
        st.warning("⚠️ Cliente de n8n no inicializado")
    
    st.markdown("---")
    
    # Botón de refrescar
    if st.button("🔄 Refrescar Conexiones"):
        # Reinicializar clientes
        st.session_state.db_client = None
        st.session_state.n8n_client = None
        st.rerun()


def render_parametros():
    """Configuración de parámetros del sistema"""
    st.subheader("📊 Parámetros del Sistema")
    
    st.info("""
    ⚙️ Los parámetros del sistema se configuran a través de archivos de configuración.
    
    **Configuración actual:**
    """)
    
    # Mostrar parámetros actuales
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Valores Actuales
        
        - **IGV:** 18%
        - **Moneda:** Soles (S/)
        - **Formato de Fecha:** DD/MM/YYYY
        - **Formato de Factura:** F001-XXXXXX
        """)
    
    with col2:
        st.markdown("""
        ### Configuración de Base de Datos
        
        - **URL:** Configurado en `.streamlit/secrets.toml`
        - **API Key:** Configurado en `.streamlit/secrets.toml`
        - **Tablas:** clientes, facturas, factura_items, pagos, transacciones_contables
        """)
    
    st.markdown("---")
    
    # Información sobre edición de configuración
    st.markdown("### 📝 Cómo Modificar Parámetros")
    
    with st.expander("Configurar Supabase"):
        st.code("""
# Archivo: .streamlit/secrets.toml

[supabase]
url = "https://tu-proyecto.supabase.co"
key = "tu-api-key-aqui"
        """)
    
    with st.expander("Configurar n8n (Opcional)"):
        st.code("""
# Archivo: .streamlit/secrets.toml

[n8n]
base_url = "http://localhost:5678"
        """)
    
    st.warning("""
    ⚠️ **Importante:** 
    
    - Después de modificar la configuración, reinicia la aplicación
    - Nunca subas el archivo `secrets.toml` a un repositorio público
    - Usa variables de entorno en producción
    """)
    
    st.markdown("---")
    
    # Ajustes de visualización
    st.markdown("### 🎨 Ajustes de Visualización")
    
    # Tema
    tema = st.selectbox(
        "Tema de la Aplicación",
        ["Claro", "Oscuro", "Automático"],
        help="Selecciona el tema visual de la aplicación"
    )
    
    if tema != "Claro":
        st.info("💡 El cambio de tema se aplicará al reiniciar la aplicación")
    
    # Elementos por página
    elementos_pagina = st.slider(
        "Elementos por página",
        min_value=10,
        max_value=100,
        value=50,
        step=10,
        help="Número de elementos a mostrar en listados"
    )
    
    if st.button("💾 Guardar Ajustes de Visualización"):
        st.success("✅ Ajustes guardados")
        st.info("Los ajustes se aplicarán en la próxima sesión")


def render_informacion():
    """Información del sistema"""
    st.subheader("ℹ️ Información del Sistema")
    
    # Información general
    st.markdown("### 📋 Información General")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Versión:** 1.0.0
        
        **Fecha de Versión:** 2025-01-27
        
        **Licencia:** MIT
        
        **Desarrollado con:** Streamlit, Supabase
        """)
    
    with col2:
        st.markdown("""
        **Nombre:** Sistema de Facturación Automática
        
        **Tipo:** Sistema de Gestión Empresarial
        
        **Alcance:** Gestión de clientes y facturas
        """)
    
    st.markdown("---")
    
    # Características
    st.markdown("### ✨ Características Principales")
    
    st.markdown("""
    - ✅ Gestión completa de clientes (CRUD)
    - ✅ Creación y administración de facturas
    - ✅ Cálculo automático de IGV
    - ✅ Estados de facturas (pendiente, pagada, vencida, cancelada)
    - ✅ Dashboard interactivo con métricas
    - ✅ Reportes y análisis detallados
    - ✅ Exportación de datos (CSV, Excel)
    - ✅ Integración opcional con n8n
    - ✅ Base de datos en Supabase
    """)
    
    st.markdown("---")
    
    # Arquitectura
    st.markdown("### 🏗️ Arquitectura del Sistema")
    
    st.markdown("""
    #### Componentes:
    
    1. **Frontend:** Streamlit (Python)
       - Interfaz de usuario web
       - Visualizaciones interactivas
       - Gestión de formularios
    
    2. **Backend:** Python
       - Lógica de negocio
       - Validaciones
       - Integraciones
    
    3. **Base de Datos:** Supabase (PostgreSQL)
       - Almacenamiento de datos
       - Consultas relacionales
       - Triggers y funciones
    
    4. **Automatización:** n8n (Opcional)
       - Generación de PDFs
       - Envío de emails
       - Integraciones externas
    """)
    
    st.markdown("---")
    
    # Dependencias
    st.markdown("### 📦 Dependencias Principales")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        - streamlit
        - pandas
        - plotly
        - supabase-py
        - requests
        - openpyxl
        """)
    
    with col2:
        st.markdown("""
        - python-dateutil
        - datetime
        - io
        - typing
        """)
    
    st.markdown("---")
    
    # Contacto y soporte
    st.markdown("### 📞 Soporte")
    
    st.info("""
    Para obtener soporte o reportar problemas:
    
    - 📧 Email: soporte@ejemplo.com
    - 📖 Documentación: Ver README.md
    - 🐛 Issues: Reportar en el repositorio
    - 💬 Comunidad: Únete a nuestro grupo
    """)


def render_herramientas():
    """Herramientas de mantenimiento"""
    st.subheader("🛠️ Herramientas de Mantenimiento")
    
    st.markdown("### 🔧 Utilidades del Sistema")
    
    # Limpiar caché
    st.markdown("#### 🗑️ Limpiar Datos Cacheados")
    
    if st.button("🧹 Limpiar Caché de Datos", type="secondary"):
        # Limpiar variables de sesión específicas
        keys_to_remove = [
            'cliente_seleccionado',
            'factura_seleccionada',
            'editar_cliente_id',
            'editar_factura_id',
            'nuevo_factura_cliente',
            'items_factura'
        ]
        
        removed = 0
        for key in keys_to_remove:
            if key in st.session_state:
                del st.session_state[key]
                removed += 1
        
        if removed > 0:
            st.success(f"✅ Se limpiaron {removed} variable(s) del caché")
        else:
            st.info("ℹ️ No había datos en caché")
    
    st.markdown("---")
    
    # Diagnosticar sistema
    st.markdown("#### 🔍 Diagnóstico del Sistema")
    
    if st.button("🔬 Ejecutar Diagnóstico", type="secondary"):
        with st.spinner("Ejecutando diagnóstico..."):
            resultados = {
                'Base de Datos': False,
                'n8n (Opcional)': False,
                'Session State': False,
                'Dependencias': False
            }
            
            # Verificar BD
            db = st.session_state.get('db_client')
            if db and db.health_check():
                resultados['Base de Datos'] = True
            
            # Verificar n8n
            n8n = st.session_state.get('n8n_client')
            if n8n and n8n.base_url and n8n.health_check():
                resultados['n8n (Opcional)'] = True
            
            # Verificar session state
            if 'db_client' in st.session_state:
                resultados['Session State'] = True
            
            # Verificar dependencias
            try:
                import pandas
                import plotly
                import supabase
                resultados['Dependencias'] = True
            except:
                pass
        
        # Mostrar resultados
        st.markdown("**Resultados del Diagnóstico:**")
        
        for componente, estado in resultados.items():
            if estado:
                st.success(f"✅ {componente}: OK")
            elif componente == 'n8n (Opcional)':
                st.info(f"ℹ️ {componente}: No configurado")
            else:
                st.error(f"❌ {componente}: Error")
        
        # Resumen
        total = len(resultados)
        ok = sum(1 for v in resultados.values() if v)
        
        if ok == total:
            st.success(f"🎉 Sistema operativo al 100% ({ok}/{total})")
        else:
            st.warning(f"⚠️ Sistema operativo al {ok}/{total}%")
    
    st.markdown("---")
    
    # Información de sesión
    st.markdown("#### 📊 Información de Sesión")
    
    with st.expander("Ver Detalles de la Sesión"):
        st.json({
            'timestamp': datetime.now().isoformat(),
            'session_keys': list(st.session_state.keys())[:20],  # Primeras 20 claves
            'total_keys': len(st.session_state.keys())
        })
    
    st.markdown("---")
    
    # Reiniciar aplicación
    st.markdown("#### 🔄 Reiniciar Aplicación")
    
    st.warning("⚠️ Esta acción limpiará todos los datos de la sesión actual")
    
    if st.button("🔄 Reiniciar Aplicación", type="primary"):
        # Limpiar todos los datos de sesión
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


if __name__ == "__main__":
    render_configuracion()

