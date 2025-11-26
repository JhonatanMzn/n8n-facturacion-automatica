"""
Página de Dashboard
Vista principal con métricas y visualizaciones en tiempo real
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta


def render_dashboard():
    """Función principal de la página de dashboard"""
    st.title("📊 Dashboard")
    st.markdown("Vista general de la facturación y métricas clave")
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
    
    # Obtener estadísticas generales
    with st.spinner("Cargando datos..."):
        stats = db.get_estadisticas_dashboard()
        facturas = db.get_facturas(limite=50)  # Últimas 50 facturas
        pagos = db.get_pagos()
        clientes = db.get_clientes()
    
    # ==================== MÉTRICAS PRINCIPALES ====================
    st.markdown("### 💰 Métricas Principales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Facturado",
            f"S/ {stats['total_facturado']:,.2f}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Facturas Pendientes",
            stats['facturas_pendientes'],
            delta=None
        )
    
    with col3:
        st.metric(
            "IGV Recaudado",
            f"S/ {stats['igv_recaudado']:,.2f}",
            delta=None
        )
    
    with col4:
        st.metric(
            "Total de Facturas",
            stats['cantidad_facturas'],
            delta=None
        )
    
    st.markdown("---")
    
    # ==================== VISUALIZACIONES PRINCIPALES ====================
    
    if facturas and len(facturas) > 0:
        df_facturas = pd.DataFrame(facturas)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de estado de facturas
            st.markdown("### 🎨 Estado de Facturas")
            
            estados_count = df_facturas['estado'].value_counts()
            
            fig_estados = px.pie(
                values=estados_count.values,
                names=estados_count.index,
                color_discrete_map={
                    'pendiente': '#FFC107',
                    'pagada': '#4CAF50',
                    'vencida': '#F44336',
                    'cancelada': '#9E9E9E'
                },
                hole=0.4
            )
            
            fig_estados.update_traces(textposition='inside', textinfo='percent+label')
            fig_estados.update_layout(showlegend=False, height=300)
            
            st.plotly_chart(fig_estados, use_container_width=True)
        
        with col2:
            # Gráfico de montos por estado
            st.markdown("### 💵 Montos por Estado")
            
            montos_estado = df_facturas.groupby('estado')['total'].sum().reset_index()
            
            fig_montos = px.bar(
                montos_estado,
                x='estado',
                y='total',
                labels={'estado': 'Estado', 'total': 'Monto (S/)'},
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
        
        st.markdown("---")
        
        # ==================== EVOLUCIÓN TEMPORAL ====================
        st.markdown("### 📅 Evolución de Facturación")
        
        # Convertir fechas
        df_facturas['fecha_emision_dt'] = pd.to_datetime(df_facturas['fecha_emision'])
        df_facturas['mes'] = df_facturas['fecha_emision_dt'].dt.to_period('M').astype(str)
        
        # Agrupar por mes
        evolucion = df_facturas.groupby('mes').agg({
            'total': 'sum',
            'id': 'count'
        }).reset_index()
        evolucion.columns = ['Mes', 'Total Facturado', 'Cantidad Facturas']
        
        fig_evolucion = go.Figure()
        
        # Barras para total facturado
        fig_evolucion.add_trace(go.Bar(
            x=evolucion['Mes'],
            y=evolucion['Total Facturado'],
            name='Total Facturado (S/)',
            marker_color='#2196F3'
        ))
        
        # Línea para cantidad de facturas
        fig_evolucion.add_trace(go.Scatter(
            x=evolucion['Mes'],
            y=evolucion['Cantidad Facturas'],
            name='Cantidad de Facturas',
            yaxis='y2',
            marker_color='#FF9800',
            mode='lines+markers',
            line=dict(width=3)
        ))
        
        fig_evolucion.update_layout(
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
        
        st.plotly_chart(fig_evolucion, use_container_width=True)
        
        st.markdown("---")
    
    # ==================== ACTIVIDAD RECIENTE ====================
    st.markdown("### 📋 Actividad Reciente")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Últimas facturas
        st.markdown("#### Facturas Recientes")
        
        if facturas and len(facturas) > 0:
            df_recent = pd.DataFrame(facturas[:10])  # Últimas 10
            
            # Extraer datos del cliente
            df_recent['cliente_nombre'] = df_recent['clientes'].apply(
                lambda x: x.get('razon_social', 'N/A') if isinstance(x, dict) else 'N/A'
            )
            
            # Formatear para mostrar
            display_cols = ['numero_factura', 'cliente_nombre', 'fecha_emision', 'total', 'estado']
            df_display = df_recent[display_cols].copy()
            df_display.columns = ['Factura', 'Cliente', 'Fecha', 'Total', 'Estado']
            df_display['Total'] = df_display['Total'].apply(lambda x: f"S/ {x:,.2f}")
            
            st.dataframe(
                df_display,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No hay facturas recientes")
    
    with col2:
        # Métricas adicionales
        st.markdown("#### 📊 Resumen")
        
        if facturas and len(facturas) > 0:
            df_facturas = pd.DataFrame(facturas)
            
            # Promedio por factura
            promedio = df_facturas['total'].mean()
            st.metric("Promedio por Factura", f"S/ {promedio:,.2f}")
            
            # Tasa de pago
            pagadas = len(df_facturas[df_facturas['estado'] == 'pagada'])
            tasa_pago = (pagadas / len(df_facturas)) * 100 if len(df_facturas) > 0 else 0
            st.metric("Tasa de Pago", f"{tasa_pago:.1f}%")
            
            # Total de clientes
            st.metric("Total Clientes", len(clientes) if clientes else 0)
            
            # Clientes activos (con facturas)
            if facturas:
                clientes_activos = df_facturas['cliente_id'].nunique()
                st.metric("Clientes Activos", clientes_activos)
    
    st.markdown("---")
    
    # ==================== ACCIONES RÁPIDAS ====================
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
        if st.button("📊 Ver Reportes", use_container_width=True):
            st.session_state.current_page = "Reportes"
            st.rerun()
    
    with col4:
        if st.button("🔄 Refrescar", use_container_width=True):
            # Limpiar cache si existe
            if 'refresh_dashboard' in st.session_state:
                st.session_state.refresh_dashboard = datetime.now()
            st.rerun()
    
    st.markdown("---")
    
    # ==================== ALERTAS Y NOTIFICACIONES ====================
    if facturas and len(facturas) > 0:
        st.markdown("### ⚠️ Alertas")
        
        df_facturas = pd.DataFrame(facturas)
        
        # Facturas vencidas
        vencidas = df_facturas[df_facturas['estado'] == 'vencida']
        if len(vencidas) > 0:
            st.error(f"🔴 Tienes {len(vencidas)} factura(s) vencida(s) por un total de S/ {vencidas['total'].sum():,.2f}")
            
            # Mostrar lista
            with st.expander("Ver facturas vencidas"):
                df_vencidas = vencidas[['numero_factura', 'fecha_emision', 'fecha_vencimiento', 'total']].copy()
                df_vencidas.columns = ['Factura', 'Emisión', 'Vencimiento', 'Total']
                df_vencidas['Total'] = df_vencidas['Total'].apply(lambda x: f"S/ {x:,.2f}")
                st.dataframe(df_vencidas, use_container_width=True, hide_index=True)
        
        # Facturas pendientes próximas a vencer (7 días)
        hoy = datetime.now().date()
        proximos_7_dias = hoy + timedelta(days=7)
        
        pendientes = df_facturas[df_facturas['estado'] == 'pendiente'].copy()
        if len(pendientes) > 0:
            pendientes['fecha_vencimiento_dt'] = pd.to_datetime(pendientes['fecha_vencimiento'])
            pendientes_proximas = pendientes[
                (pendientes['fecha_vencimiento_dt'].dt.date >= hoy) &
                (pendientes['fecha_vencimiento_dt'].dt.date <= proximos_7_dias)
            ]
            
            if len(pendientes_proximas) > 0:
                st.warning(f"⚠️ Tienes {len(pendientes_proximas)} factura(s) pendiente(s) que vencen en los próximos 7 días")
        
        # Si no hay alertas
        if len(vencidas) == 0 and len(pendientes_proximas) == 0:
            st.success("✅ No hay alertas. Todo está al día.")


if __name__ == "__main__":
    render_dashboard()

