"""
Página de Reportes
Análisis detallados y exportación de datos
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from io import BytesIO


def render_reportes():
    """Función principal de la página de reportes"""
    st.title("📈 Reportes y Análisis")
    st.markdown("Análisis detallados y exportación de datos")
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
    
    # Tabs principales
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Reporte General", 
        "👥 Análisis por Cliente", 
        "📅 Análisis Temporal",
        "💾 Exportar Datos"
    ])
    
    with tab1:
        render_reporte_general(db)
    
    with tab2:
        render_analisis_clientes(db)
    
    with tab3:
        render_analisis_temporal(db)
    
    with tab4:
        render_exportar_datos(db)


def render_reporte_general(db):
    """Genera reporte general de facturación"""
    st.subheader("📊 Reporte General de Facturación")
    
    # Obtener datos
    with st.spinner("Generando reporte..."):
        facturas = db.get_facturas()
        pagos = db.get_pagos()
        clientes = db.get_clientes()
    
    if not facturas or len(facturas) == 0:
        st.info("No hay suficientes datos para generar reportes.")
        return
    
    df_facturas = pd.DataFrame(facturas)
    
    # ==================== RESUMEN EJECUTIVO ====================
    st.markdown("### 📋 Resumen Ejecutivo")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_facturado = df_facturas['total'].sum()
        st.metric("Total Facturado", f"S/ {total_facturado:,.2f}")
    
    with col2:
        total_igv = df_facturas['igv'].sum()
        st.metric("Total IGV", f"S/ {total_igv:,.2f}")
    
    with col3:
        total_subtotal = df_facturas['subtotal'].sum()
        st.metric("Subtotal", f"S/ {total_subtotal:,.2f}")
    
    with col4:
        cant_facturas = len(df_facturas)
        st.metric("Cantidad Facturas", cant_facturas)
    
    st.markdown("---")
    
    # ==================== ANÁLISIS POR ESTADO ====================
    st.markdown("### 🎯 Análisis por Estado")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gráfico de cantidad
        estados_count = df_facturas['estado'].value_counts()
        
        fig_cantidad = px.bar(
            x=estados_count.index,
            y=estados_count.values,
            labels={'x': 'Estado', 'y': 'Cantidad de Facturas'},
            title='Cantidad de Facturas por Estado',
            color=estados_count.index,
            color_discrete_map={
                'pendiente': '#FFC107',
                'pagada': '#4CAF50',
                'vencida': '#F44336',
                'cancelada': '#9E9E9E'
            }
        )
        fig_cantidad.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_cantidad, use_container_width=True)
    
    with col2:
        # Gráfico de montos
        montos_estado = df_facturas.groupby('estado')['total'].sum().reset_index()
        
        fig_montos = px.bar(
            montos_estado,
            x='estado',
            y='total',
            labels={'estado': 'Estado', 'total': 'Monto Total (S/)'},
            title='Monto Total por Estado',
            color='estado',
            color_discrete_map={
                'pendiente': '#FFC107',
                'pagada': '#4CAF50',
                'vencida': '#F44336',
                'cancelada': '#9E9E9E'
            }
        )
        fig_montos.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_montos, use_container_width=True)
    
    # Tabla resumen
    resumen_estados = df_facturas.groupby('estado').agg({
        'id': 'count',
        'total': 'sum',
        'igv': 'sum'
    }).reset_index()
    resumen_estados.columns = ['Estado', 'Cantidad', 'Total', 'IGV']
    resumen_estados['Total %'] = (resumen_estados['Total'] / resumen_estados['Total'].sum() * 100).round(2)
    
    st.dataframe(
        resumen_estados.style.format({
            'Total': 'S/ {:,.2f}',
            'IGV': 'S/ {:,.2f}',
            'Total %': '{:.2f}%'
        }),
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("---")
    
    # ==================== TOP CLIENTES ====================
    st.markdown("### 🏆 Top 10 Clientes por Facturación")
    
    # Extraer datos del cliente
    df_facturas['cliente_nombre'] = df_facturas['clientes'].apply(
        lambda x: x.get('razon_social', 'N/A') if isinstance(x, dict) else 'N/A'
    )
    df_facturas['cliente_ruc'] = df_facturas['clientes'].apply(
        lambda x: x.get('ruc', 'N/A') if isinstance(x, dict) else 'N/A'
    )
    
    top_clientes = df_facturas.groupby(['cliente_id', 'cliente_nombre', 'cliente_ruc']).agg({
        'total': 'sum',
        'id': 'count'
    }).reset_index()
    top_clientes.columns = ['cliente_id', 'Cliente', 'RUC', 'Total Facturado', 'Cantidad Facturas']
    top_clientes = top_clientes.sort_values('Total Facturado', ascending=False).head(10)
    
    # Gráfico
    fig_top = px.bar(
        top_clientes,
        x='Total Facturado',
        y='Cliente',
        orientation='h',
        title='Top 10 Clientes por Facturación',
        labels={'Total Facturado': 'Total Facturado (S/)', 'Cliente': 'Cliente'},
        color='Total Facturado',
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig_top, use_container_width=True)
    
    # Tabla
    st.dataframe(
        top_clientes[['Cliente', 'RUC', 'Cantidad Facturas', 'Total Facturado']].style.format({
            'Total Facturado': 'S/ {:,.2f}'
        }),
        use_container_width=True,
        hide_index=True
    )


def render_analisis_clientes(db):
    """Análisis detallado por cliente"""
    st.subheader("👥 Análisis por Cliente")
    
    # Obtener datos
    with st.spinner("Cargando datos..."):
        facturas = db.get_facturas()
        clientes = db.get_clientes()
    
    if not facturas or len(facturas) == 0:
        st.info("No hay datos para analizar")
        return
    
    df_facturas = pd.DataFrame(facturas)
    df_clientes = pd.DataFrame(clientes)
    
    # Selector de cliente
    if not df_clientes.empty:
        # Crear opciones de cliente
        df_facturas['cliente_nombre'] = df_facturas['clientes'].apply(
            lambda x: x.get('razon_social', 'N/A') if isinstance(x, dict) else 'N/A'
        )
        
        clientes_opciones = ["Todos los clientes"] + sorted(df_facturas['cliente_nombre'].unique().tolist())
        
        cliente_seleccionado = st.selectbox(
            "Seleccionar Cliente",
            options=clientes_opciones,
            key="cliente_reporte"
        )
        
        if cliente_seleccionado != "Todos los clientes":
            df_facturas = df_facturas[df_facturas['cliente_nombre'] == cliente_seleccionado]
            
            st.markdown(f"### 📊 Análisis de {cliente_seleccionado}")
        else:
            st.markdown("### 📊 Análisis de Todos los Clientes")
        
        st.markdown("---")
        
        # Métricas del cliente
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total = df_facturas['total'].sum()
            st.metric("Total Facturado", f"S/ {total:,.2f}")
        
        with col2:
            cant_facturas = len(df_facturas)
            st.metric("Cantidad Facturas", cant_facturas)
        
        with col3:
            promedio = df_facturas['total'].mean() if len(df_facturas) > 0 else 0
            st.metric("Promedio por Factura", f"S/ {promedio:,.2f}")
        
        with col4:
            pendientes = len(df_facturas[df_facturas['estado'] == 'pendiente'])
            st.metric("Pendientes", pendientes)
        
        st.markdown("---")
        
        # Evolución temporal del cliente
        if len(df_facturas) > 0:
            st.markdown("### 📅 Evolución Temporal")
            
            df_facturas['fecha_emision_dt'] = pd.to_datetime(df_facturas['fecha_emision'])
            df_facturas['mes'] = df_facturas['fecha_emision_dt'].dt.to_period('M').astype(str)
            
            evolucion = df_facturas.groupby('mes').agg({
                'total': 'sum',
                'id': 'count'
            }).reset_index()
            evolucion.columns = ['Mes', 'Total', 'Cantidad']
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=evolucion['Mes'],
                y=evolucion['Total'],
                name='Total Facturado (S/)',
                marker_color='#2196F3'
            ))
            
            fig.add_trace(go.Scatter(
                x=evolucion['Mes'],
                y=evolucion['Cantidad'],
                name='Cantidad de Facturas',
                yaxis='y2',
                marker_color='#FF9800',
                mode='lines+markers'
            ))
            
            fig.update_layout(
                title='Evolución Mensual',
                xaxis_title='Mes',
                yaxis_title='Total Facturado (S/)',
                yaxis2=dict(
                    title='Cantidad de Facturas',
                    overlaying='y',
                    side='right'
                ),
                hovermode='x unified',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)


def render_analisis_temporal(db):
    """Análisis temporal de facturación"""
    st.subheader("📅 Análisis Temporal")
    
    # Obtener datos
    with st.spinner("Cargando datos..."):
        facturas = db.get_facturas()
    
    if not facturas or len(facturas) == 0:
        st.info("No hay datos para analizar")
        return
    
    df_facturas = pd.DataFrame(facturas)
    
    # Filtros temporales
    col1, col2 = st.columns(2)
    
    with col1:
        fecha_min = st.date_input(
            "Fecha Inicial",
            value=pd.to_datetime(df_facturas['fecha_emision']).min().date(),
            key="fecha_inicio_temporal"
        )
    
    with col2:
        fecha_max = st.date_input(
            "Fecha Final",
            value=pd.to_datetime(df_facturas['fecha_emision']).max().date(),
            key="fecha_fin_temporal"
        )
    
    # Filtrar datos
    df_facturas['fecha_emision_dt'] = pd.to_datetime(df_facturas['fecha_emision'])
    df_filtrado = df_facturas[
        (df_facturas['fecha_emision_dt'].dt.date >= fecha_min) &
        (df_facturas['fecha_emision_dt'].dt.date <= fecha_max)
    ].copy()
    
    if len(df_filtrado) == 0:
        st.warning("No hay datos en el rango de fechas seleccionado")
        return
    
    st.markdown("---")
    
    # Agrupar por diferentes períodos
    periodo = st.selectbox(
        "Agrupar por",
        ["Día", "Semana", "Mes", "Año"],
        key="periodo_temporal"
    )
    
    if periodo == "Día":
        df_filtrado['periodo'] = df_filtrado['fecha_emision_dt'].dt.date
        formato_fecha = '%Y-%m-%d'
    elif periodo == "Semana":
        df_filtrado['periodo'] = df_filtrado['fecha_emision_dt'].dt.to_period('W').astype(str)
        formato_fecha = None
    elif periodo == "Mes":
        df_filtrado['periodo'] = df_filtrado['fecha_emision_dt'].dt.to_period('M').astype(str)
        formato_fecha = None
    else:  # Año
        df_filtrado['periodo'] = df_filtrado['fecha_emision_dt'].dt.to_period('Y').astype(str)
        formato_fecha = None
    
    # Agrupar
    temporal = df_filtrado.groupby('periodo').agg({
        'total': 'sum',
        'igv': 'sum',
        'id': 'count'
    }).reset_index()
    temporal.columns = ['Período', 'Total Facturado', 'Total IGV', 'Cantidad Facturas']
    temporal = temporal.sort_values('Período')
    
    # Métricas
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total en el Período", f"S/ {temporal['Total Facturado'].sum():,.2f}")
    
    with col2:
        st.metric("Total IGV", f"S/ {temporal['Total IGV'].sum():,.2f}")
    
    with col3:
        st.metric("Promedio por Período", f"S/ {temporal['Total Facturado'].mean():,.2f}")
    
    st.markdown("---")
    
    # Gráfico
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=temporal['Período'],
        y=temporal['Total Facturado'],
        name='Total Facturado (S/)',
        marker_color='#2196F3'
    ))
    
    fig.add_trace(go.Scatter(
        x=temporal['Período'],
        y=temporal['Cantidad Facturas'],
        name='Cantidad de Facturas',
        yaxis='y2',
        marker_color='#FF9800',
        mode='lines+markers'
    ))
    
    fig.update_layout(
        title=f'Facturación por {periodo}',
        xaxis_title=f'{periodo}',
        yaxis_title='Total Facturado (S/)',
        yaxis2=dict(
            title='Cantidad de Facturas',
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabla
    st.dataframe(
        temporal.style.format({
            'Total Facturado': 'S/ {:,.2f}',
            'Total IGV': 'S/ {:,.2f}'
        }),
        use_container_width=True,
        hide_index=True
    )


def render_exportar_datos(db):
    """Permite exportar datos en diferentes formatos"""
    st.subheader("💾 Exportar Datos")
    
    # Obtener datos
    with st.spinner("Preparando datos para exportar..."):
        facturas = db.get_facturas()
        clientes = db.get_clientes()
    
    if not facturas:
        st.info("No hay datos para exportar")
        return
    
    # Preparar datos
    df_facturas = pd.DataFrame(facturas)
    df_clientes = pd.DataFrame(clientes) if clientes else pd.DataFrame()
    
    # Extraer datos del cliente en facturas
    if 'clientes' in df_facturas.columns:
        df_facturas['cliente_nombre'] = df_facturas['clientes'].apply(
            lambda x: x.get('razon_social', 'N/A') if isinstance(x, dict) else 'N/A'
        )
        df_facturas['cliente_ruc'] = df_facturas['clientes'].apply(
            lambda x: x.get('ruc', 'N/A') if isinstance(x, dict) else 'N/A'
        )
    
    # Seleccionar qué exportar
    tipo_exportacion = st.radio(
        "Seleccionar datos a exportar",
        ["Facturas", "Clientes", "Ambos"],
        horizontal=True
    )
    
    st.markdown("---")
    
    # Vista previa de los datos
    st.markdown("### 👁️ Vista Previa")
    
    if tipo_exportacion in ["Facturas", "Ambos"]:
        st.markdown("**Facturas:**")
        # Preparar columnas para mostrar
        cols_display = ['numero_factura', 'cliente_nombre', 'fecha_emision', 'total', 'estado']
        if all(col in df_facturas.columns for col in cols_display):
            st.dataframe(df_facturas[cols_display], use_container_width=True, hide_index=True)
        else:
            st.dataframe(df_facturas.head(10), use_container_width=True, hide_index=True)
    
    if tipo_exportacion in ["Clientes", "Ambos"]:
        st.markdown("**Clientes:**")
        if not df_clientes.empty:
            st.dataframe(df_clientes[['razon_social', 'ruc', 'email', 'telefono']], 
                        use_container_width=True, hide_index=True)
        else:
            st.info("No hay clientes para exportar")
    
    st.markdown("---")
    
    # Botones de exportación
    st.markdown("### 📥 Descargar")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if tipo_exportacion in ["Facturas", "Ambos"]:
            # CSV Facturas
            if st.button("📄 Descargar Facturas (CSV)", use_container_width=True):
                csv = df_facturas.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="⬇️ Descargar CSV",
                    data=csv,
                    file_name=f"facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    key="download_facturas_csv"
                )
        
        if tipo_exportacion == "Clientes":
            # CSV Clientes
            if not df_clientes.empty:
                csv_clientes = df_clientes.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="⬇️ Descargar Clientes (CSV)",
                    data=csv_clientes,
                    file_name=f"clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    key="download_clientes_csv"
                )
    
    with col2:
        if tipo_exportacion in ["Facturas", "Ambos"]:
            # Excel Facturas
            if st.button("📊 Descargar Facturas (Excel)", use_container_width=True):
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df_facturas.to_excel(writer, sheet_name='Facturas', index=False)
                    if tipo_exportacion == "Ambos" and not df_clientes.empty:
                        df_clientes.to_excel(writer, sheet_name='Clientes', index=False)
                
                excel_data = output.getvalue()
                st.download_button(
                    label="⬇️ Descargar Excel",
                    data=excel_data,
                    file_name=f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key="download_excel"
                )
        
        if tipo_exportacion == "Clientes" and not df_clientes.empty:
            # Excel Clientes
            output_clientes = BytesIO()
            with pd.ExcelWriter(output_clientes, engine='openpyxl') as writer:
                df_clientes.to_excel(writer, sheet_name='Clientes', index=False)
            
            excel_data = output_clientes.getvalue()
            st.download_button(
                label="⬇️ Descargar Clientes (Excel)",
                data=excel_data,
                file_name=f"clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_clientes_excel"
            )
    
    st.info("💡 Los datos se descargan con el formato y codificación correctos para usar en Excel u otras herramientas")


if __name__ == "__main__":
    render_reportes()

