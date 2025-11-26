"""
Página de Gestión de Clientes
CRUD completo de clientes
"""
import streamlit as st
import pandas as pd
import re
from datetime import datetime


def validar_ruc(ruc: str) -> bool:
    """Valida que el RUC tenga 11 dígitos"""
    ruc_limpio = ''.join(filter(str.isdigit, ruc))
    return len(ruc_limpio) == 11


def validar_email(email: str) -> bool:
    """Valida formato de email"""
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(patron, email) is not None


def render_clientes():
    """Función principal de la página de clientes"""
    st.title("👥 Gestión de Clientes")
    st.markdown("---")
    
    # Obtener cliente de base de datos
    db = st.session_state.get('db_client')
    if not db:
        st.error("Error: No se pudo conectar con la base de datos")
        return
    
    # Verificar conexión
    if not db.health_check():
        st.error("❌ No hay conexión con Supabase")
        st.info("Verifica las credenciales en `.streamlit/secrets.toml`")
        return
    
    # Verificar si hay un cliente para editar
    if st.session_state.get('editar_cliente_id'):
        render_editar_cliente(db, st.session_state.editar_cliente_id)
        return
    
    # Tabs principales
    tab1, tab2, tab3 = st.tabs(["📋 Listado de Clientes", "➕ Nuevo Cliente", "📊 Análisis"])
    
    with tab1:
        render_listado_clientes(db)
    
    with tab2:
        render_nuevo_cliente(db)
    
    with tab3:
        render_analisis_clientes(db)


def render_listado_clientes(db):
    """Renderiza el listado de clientes"""
    st.subheader("📋 Listado de Clientes")
    
    # Botón para refrescar
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("🔄 Refrescar", use_container_width=True, key="refresh_clientes"):
            # Limpiar cache de cliente seleccionado si existe
            if 'cliente_seleccionado' in st.session_state:
                del st.session_state.cliente_seleccionado
            # Marcar como refrescado y continuar (no hacer rerun)
            st.session_state.refresh_timestamp = pd.Timestamp.now()
    
    # Obtener clientes
    with st.spinner("Cargando clientes..."):
        clientes = db.get_clientes()
    
    if not clientes:
        st.info("📝 No hay clientes registrados aún.")
        st.markdown("Crea tu primer cliente en la pestaña **Nuevo Cliente**")
        return
    
    # Convertir a DataFrame
    df_clientes = pd.DataFrame(clientes)
    
    # Filtros
    col1, col2 = st.columns([3, 1])
    
    with col1:
        buscar = st.text_input(
            "🔍 Buscar cliente",
            placeholder="Buscar por razón social, RUC o email...",
            key="buscar_cliente"
        )
    
    with col2:
        st.metric("Total Clientes", len(df_clientes))
    
    # Aplicar filtro de búsqueda
    if buscar:
        mask = (
            df_clientes['razon_social'].str.contains(buscar, case=False, na=False) |
            df_clientes['ruc'].str.contains(buscar, case=False, na=False) |
            df_clientes['email'].str.contains(buscar, case=False, na=False)
        )
        df_clientes = df_clientes[mask]
        
        if df_clientes.empty:
            st.warning(f"No se encontraron clientes con: '{buscar}'")
            return
    
    st.markdown("---")
    
    # Mostrar clientes en tarjetas
    for idx, cliente in df_clientes.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.markdown(f"### {cliente['razon_social']}")
                st.caption(f"RUC: {cliente['ruc']}")
            
            with col2:
                st.markdown(f"**📧 Email:** {cliente['email']}")
                if pd.notna(cliente.get('telefono')):
                    st.markdown(f"**📱 Teléfono:** {cliente['telefono']}")
            
            with col3:
                # Botón para ver detalles
                if st.button("👁️ Ver", key=f"ver_{cliente['id']}"):
                    st.session_state.cliente_seleccionado = cliente['id']
                    # NO usar st.rerun() aquí - causa bucle infinito
            
            # Dirección si existe
            if pd.notna(cliente.get('direccion')) and cliente['direccion']:
                st.caption(f"📍 {cliente['direccion']}")
            
            st.markdown("---")
    
    # Modal de detalles (si hay cliente seleccionado)
    if st.session_state.get('cliente_seleccionado'):
        render_detalle_cliente(db, st.session_state.cliente_seleccionado)


def render_detalle_cliente(db, cliente_id: str):
    """Muestra los detalles completos de un cliente"""
    cliente = db.get_cliente_by_id(cliente_id)
    
    if not cliente:
        st.error("Cliente no encontrado")
        del st.session_state.cliente_seleccionado
        return
    
    # Modal con detalles
    with st.expander(f"📄 Detalles de {cliente['razon_social']}", expanded=True):
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Información Básica")
            st.markdown(f"**Razón Social:** {cliente['razon_social']}")
            st.markdown(f"**RUC:** {cliente['ruc']}")
            st.markdown(f"**Email:** {cliente['email']}")
            if cliente.get('telefono'):
                st.markdown(f"**Teléfono:** {cliente['telefono']}")
            if cliente.get('direccion'):
                st.markdown(f"**Dirección:** {cliente['direccion']}")
        
        with col2:
            st.markdown("#### Información de Registro")
            created = pd.to_datetime(cliente['created_at'])
            st.markdown(f"**Creado:** {created.strftime('%d/%m/%Y %H:%M')}")
            
            if cliente.get('updated_at'):
                updated = pd.to_datetime(cliente['updated_at'])
                st.markdown(f"**Actualizado:** {updated.strftime('%d/%m/%Y %H:%M')}")
        
        st.markdown("---")
        
        # Facturas del cliente
        st.markdown("#### 📄 Facturas del Cliente")
        facturas = db.get_facturas_by_cliente(cliente_id)
        
        if facturas:
            df_facturas = pd.DataFrame(facturas)
            
            # Métricas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Facturas", len(df_facturas))
            with col2:
                total = df_facturas['total'].sum()
                st.metric("Total Facturado", f"S/ {total:,.2f}")
            with col3:
                pendientes = len(df_facturas[df_facturas['estado'] == 'pendiente'])
                st.metric("Pendientes", pendientes)
            
            # Tabla de facturas
            st.dataframe(
                df_facturas[['numero_factura', 'fecha_emision', 'total', 'estado']].rename(columns={
                    'numero_factura': 'N° Factura',
                    'fecha_emision': 'Fecha',
                    'total': 'Total (S/)',
                    'estado': 'Estado'
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Este cliente no tiene facturas aún")
        
        # Botones de acción
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✏️ Editar", key=f"editar_{cliente_id}", use_container_width=True):
                st.session_state.editar_cliente_id = cliente_id
                del st.session_state.cliente_seleccionado
                st.rerun()
        
        with col2:
            if st.button("📄 Nueva Factura", key=f"factura_{cliente_id}", use_container_width=True):
                st.session_state.current_page = "Facturas"
                st.session_state.nuevo_factura_cliente = cliente_id
                st.rerun()
        
        with col3:
            # Botón de eliminar (solo si no tiene facturas)
            if not facturas:
                if st.button("🗑️ Eliminar", key=f"eliminar_{cliente_id}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f'confirmar_eliminar_{cliente_id}'):
                        # Eliminar
                        if db.eliminar_cliente(cliente_id):
                            st.success("Cliente eliminado")
                            if 'cliente_seleccionado' in st.session_state:
                                del st.session_state.cliente_seleccionado
                            st.rerun()
                    else:
                        st.session_state[f'confirmar_eliminar_{cliente_id}'] = True
                        st.warning("⚠️ Haz clic de nuevo para confirmar la eliminación")
                        st.rerun()
            else:
                st.caption("🔒 Tiene facturas")
        
        with col4:
            if st.button("❌ Cerrar", key=f"cerrar_{cliente_id}", use_container_width=True):
                if 'cliente_seleccionado' in st.session_state:
                    del st.session_state.cliente_seleccionado
                st.rerun()


def render_nuevo_cliente(db):
    """Renderiza el formulario para crear un nuevo cliente"""
    st.subheader("➕ Registrar Nuevo Cliente")
    
    # Mostrar mensaje de éxito si existe
    if st.session_state.get('cliente_creado_exitosamente'):
        st.success(f"✅ Cliente **{st.session_state.get('ultimo_cliente_nombre')}** registrado exitosamente")
        st.balloons()
        del st.session_state.cliente_creado_exitosamente
        if 'ultimo_cliente_nombre' in st.session_state:
            del st.session_state.ultimo_cliente_nombre
        # Mostrar información del cliente creado
        st.info("💡 El cliente se registró correctamente. Puedes ver el listado en la pestaña **Listado de Clientes**")
    
    # Verificar si hay un proceso de creación en curso
    if st.session_state.get('creando_cliente'):
        st.warning("⏳ Guardando cliente... Por favor espera.")
        return
    
    # Usar un key único para el formulario para forzar limpieza después de éxito
    if 'form_cliente_key' not in st.session_state:
        st.session_state.form_cliente_key = 0
    
    with st.form(f"form_nuevo_cliente_{st.session_state.form_cliente_key}", clear_on_submit=True):
        
        st.markdown("#### Información Básica")
        
        col1, col2 = st.columns(2)
        
        with col1:
            razon_social = st.text_input(
                "Razón Social *",
                placeholder="Empresa SAC",
                help="Nombre completo o razón social del cliente"
            )
        
        with col2:
            ruc = st.text_input(
                "RUC *",
                placeholder="20123456789",
                max_chars=11,
                help="RUC de 11 dígitos"
            )
        
        st.markdown("#### Información de Contacto")
        
        col1, col2 = st.columns(2)
        
        with col1:
            email = st.text_input(
                "Email *",
                placeholder="contacto@empresa.com",
                help="Email principal del cliente"
            )
        
        with col2:
            telefono = st.text_input(
                "Teléfono",
                placeholder="+51 999 999 999",
                help="Número de contacto (opcional)"
            )
        
        direccion = st.text_area(
            "Dirección Fiscal",
            placeholder="Av. Principal 123, Distrito, Ciudad",
            help="Dirección completa (opcional)"
        )
        
        st.markdown("---")
        st.caption("* Campos obligatorios")
        
        # Botones
        col1, col2 = st.columns([1, 3])
        
        with col1:
            submit = st.form_submit_button("💾 Guardar Cliente", type="primary", use_container_width=True)
        
        if submit:
            # Validaciones
            errores = []
            
            if not razon_social or razon_social.strip() == "":
                errores.append("La Razón Social es obligatoria")
            
            if not ruc or not validar_ruc(ruc):
                errores.append("El RUC debe tener exactamente 11 dígitos")
            
            if not email or not validar_email(email):
                errores.append("El Email no tiene un formato válido")
            
            if errores:
                for error in errores:
                    st.error(f"❌ {error}")
            else:
                # Verificar si el RUC ya existe
                cliente_existente = db.get_cliente_by_ruc(ruc.strip())
                if cliente_existente:
                    st.error(f"❌ Ya existe un cliente con el RUC: {ruc}")
                else:
                    # Marcar que estamos creando un cliente
                    st.session_state.creando_cliente = True
                    
                    # Crear el cliente
                    datos_cliente = {
                        'razon_social': razon_social.strip(),
                        'ruc': ruc.strip(),
                        'email': email.strip().lower(),
                        'telefono': telefono.strip() if telefono else None,
                        'direccion': direccion.strip() if direccion else None
                    }
                    
                    with st.spinner("Guardando cliente..."):
                        cliente_creado = db.crear_cliente(datos_cliente)
                    
                    # Limpiar bandera de creación
                    if 'creando_cliente' in st.session_state:
                        del st.session_state.creando_cliente
                    
                    if cliente_creado:
                        # Incrementar el key del formulario para forzar limpieza
                        st.session_state.form_cliente_key += 1
                        # Guardar en session state para mostrar después
                        st.session_state.cliente_creado_exitosamente = True
                        st.session_state.ultimo_cliente_nombre = razon_social
                        st.rerun()
                    else:
                        st.error("❌ Error al registrar el cliente")


def render_editar_cliente(db, cliente_id: str):
    """Renderiza el formulario para editar un cliente"""
    st.subheader("✏️ Editar Cliente")
    
    # Obtener datos del cliente
    cliente = db.get_cliente_by_id(cliente_id)
    
    if not cliente:
        st.error("Cliente no encontrado")
        if 'editar_cliente_id' in st.session_state:
            del st.session_state.editar_cliente_id
        return
    
    # Botón para volver
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Volver"):
            del st.session_state.editar_cliente_id
            st.rerun()
    
    st.markdown("---")
    
    # Formulario de edición
    with st.form("form_editar_cliente"):
        
        st.markdown("#### Información Básica")
        
        col1, col2 = st.columns(2)
        
        with col1:
            razon_social = st.text_input(
                "Razón Social *",
                value=cliente['razon_social'],
                help="Nombre completo o razón social del cliente"
            )
        
        with col2:
            ruc = st.text_input(
                "RUC *",
                value=cliente['ruc'],
                max_chars=11,
                help="RUC de 11 dígitos",
                disabled=True  # RUC no se puede cambiar
            )
            st.caption("⚠️ El RUC no se puede modificar")
        
        st.markdown("#### Información de Contacto")
        
        col1, col2 = st.columns(2)
        
        with col1:
            email = st.text_input(
                "Email *",
                value=cliente['email'],
                help="Email principal del cliente"
            )
        
        with col2:
            telefono = st.text_input(
                "Teléfono",
                value=cliente.get('telefono', '') or '',
                help="Número de contacto (opcional)"
            )
        
        direccion = st.text_area(
            "Dirección Fiscal",
            value=cliente.get('direccion', '') or '',
            help="Dirección completa (opcional)"
        )
        
        st.markdown("---")
        st.caption("* Campos obligatorios")
        
        # Botones
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            submit = st.form_submit_button("💾 Guardar Cambios", type="primary", use_container_width=True)
        
        with col2:
            if st.form_submit_button("❌ Cancelar", use_container_width=True):
                if 'editar_cliente_id' in st.session_state:
                    del st.session_state.editar_cliente_id
                st.rerun()
        
        if submit:
            # Validaciones
            errores = []
            
            if not razon_social or razon_social.strip() == "":
                errores.append("La Razón Social es obligatoria")
            
            if not email or not validar_email(email):
                errores.append("El Email no tiene un formato válido")
            
            if errores:
                for error in errores:
                    st.error(f"❌ {error}")
            else:
                # Verificar si el email cambió y ya existe en otro cliente
                if email.strip().lower() != cliente['email'].lower():
                    # Aquí podrías agregar validación de email duplicado si lo necesitas
                    pass
                
                # Actualizar el cliente
                datos_actualizados = {
                    'razon_social': razon_social.strip(),
                    'email': email.strip().lower(),
                    'telefono': telefono.strip() if telefono else None,
                    'direccion': direccion.strip() if direccion else None,
                    'updated_at': 'NOW()'
                }
                
                with st.spinner("Actualizando cliente..."):
                    actualizado = db.actualizar_cliente(cliente_id, datos_actualizados)
                
                if actualizado:
                    st.success(f"✅ Cliente **{razon_social}** actualizado exitosamente")
                    st.balloons()
                    
                    # Limpiar y volver
                    del st.session_state.editar_cliente_id
                    st.info("Volviendo al listado...")
                    st.rerun()
                else:
                    st.error("❌ Error al actualizar el cliente")


def render_analisis_clientes(db):
    """Renderiza análisis y estadísticas de clientes"""
    st.subheader("📊 Análisis de Clientes")
    
    # Obtener datos
    with st.spinner("Analizando datos..."):
        clientes = db.get_clientes()
        facturas = db.get_facturas()
    
    if not clientes:
        st.info("No hay clientes para analizar")
        return
    
    if not facturas:
        st.info("No hay facturas para analizar")
        return
    
    # Convertir a DataFrames
    df_clientes = pd.DataFrame(clientes)
    df_facturas = pd.DataFrame(facturas)
    
    # Métricas generales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Clientes", len(df_clientes))
    
    with col2:
        clientes_con_facturas = df_facturas['cliente_id'].nunique()
        st.metric("Clientes Activos", clientes_con_facturas)
    
    with col3:
        promedio_facturas = len(df_facturas) / clientes_con_facturas if clientes_con_facturas > 0 else 0
        st.metric("Promedio Facturas", f"{promedio_facturas:.1f}")
    
    with col4:
        clientes_sin_facturas = len(df_clientes) - clientes_con_facturas
        st.metric("Sin Facturas", clientes_sin_facturas)
    
    st.markdown("---")
    
    # Top 10 clientes por facturación
    st.markdown("### 🏆 Top 10 Clientes por Facturación")
    
    # Agrupar facturas por cliente
    facturas_por_cliente = df_facturas.groupby('cliente_id').agg({
        'total': 'sum',
        'id': 'count'
    }).reset_index()
    facturas_por_cliente.columns = ['cliente_id', 'total_facturado', 'cantidad_facturas']
    
    # Merge con datos de clientes
    facturas_por_cliente = facturas_por_cliente.merge(
        df_clientes[['id', 'razon_social', 'ruc']],
        left_on='cliente_id',
        right_on='id',
        how='left'
    )
    
    # Top 10
    top_10 = facturas_por_cliente.nlargest(10, 'total_facturado')
    
    # Mostrar tabla
    st.dataframe(
        top_10[['razon_social', 'ruc', 'cantidad_facturas', 'total_facturado']].rename(columns={
            'razon_social': 'Cliente',
            'ruc': 'RUC',
            'cantidad_facturas': 'N° Facturas',
            'total_facturado': 'Total (S/)'
        }),
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("---")
    
    # Gráfico de barras
    import plotly.express as px
    
    fig = px.bar(
        top_10,
        x='razon_social',
        y='total_facturado',
        title='Top 10 Clientes por Facturación Total',
        labels={'razon_social': 'Cliente', 'total_facturado': 'Total Facturado (S/)'},
        color='total_facturado',
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Clientes sin actividad
    if clientes_sin_facturas > 0:
        st.markdown("### 📋 Clientes Sin Facturas")
        
        clientes_ids_con_facturas = set(df_facturas['cliente_id'].unique())
        clientes_sin_actividad = df_clientes[~df_clientes['id'].isin(clientes_ids_con_facturas)]
        
        if not clientes_sin_actividad.empty:
            st.dataframe(
                clientes_sin_actividad[['razon_social', 'ruc', 'email']].rename(columns={
                    'razon_social': 'Cliente',
                    'ruc': 'RUC',
                    'email': 'Email'
                }),
                use_container_width=True,
                hide_index=True
            )
            
            st.info("💡 Considera contactar a estos clientes para generar nuevas facturas")


if __name__ == "__main__":
    render_clientes()

