import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from fpdf import FPDF


PRIMARY_COLOR = (74, 144, 226)
TEXT_COLOR = (51, 51, 51)
MUTED_TEXT_COLOR = (102, 102, 102)
BACKGROUND_LIGHT = (248, 249, 250)
WARNING_BG = (255, 243, 205)
WARNING_BORDER = (255, 193, 7)


def _format_currency(value: Any) -> str:
    try:
        return f"S/ {float(value):,.2f}"
    except (TypeError, ValueError):
        return "S/ 0.00"


def _format_date(value: Any) -> str:
    if not value:
        return "-"
    return str(value).split("T")[0]


class InvoicePDF(FPDF):
    def header(self):
        self.set_fill_color(*PRIMARY_COLOR)
        self.rect(0, 0, 210, 60, "F")

        self.set_xy(20, 15)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 22)
        self.cell(0, 10, "Factura Electrónica", ln=1)

        self.set_font("Helvetica", "", 12)
        self.set_text_color(230, 240, 255)
        self.cell(0, 8, "Comprobante de Pago", ln=1)

    def footer(self):
        self.set_y(-30)
        self.set_fill_color(*BACKGROUND_LIGHT)
        self.rect(0, self.get_y(), 210, 30, "F")
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*MUTED_TEXT_COLOR)
        self.cell(0, 5, "Este es un documento generado automáticamente, por favor no responder.", align="C", ln=1)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 5, "Si tiene alguna consulta, contáctenos: soporte@tuempresa.com", align="C", ln=1)


def generar_pdf_factura_local(factura: Dict[str, Any], cliente: Dict[str, Any], items: List[Dict[str, Any]]) -> bytes:
    pdf = InvoicePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_text_color(*TEXT_COLOR)
    pdf.set_font("Helvetica", "", 12)

    cliente_nombre = cliente.get("razon_social") or cliente.get("nombre") or "Estimado cliente"
    pdf.set_xy(20, 70)
    saludo = (
        f"Estimado/a {cliente_nombre},\n\n"
        "Le hacemos llegar la factura correspondiente a los servicios prestados. "
        "A continuación encontrará los detalles:"
    )
    pdf.multi_cell(0, 8, saludo)

    pdf.set_fill_color(*BACKGROUND_LIGHT)
    pdf.set_draw_color(*PRIMARY_COLOR)
    pdf.set_line_width(0.6)
    card_y = pdf.get_y() + 5
    pdf.set_xy(20, card_y)
    pdf.rect(20, card_y, 170, 60, "DF")

    pdf.set_xy(25, card_y + 7)
    pdf.set_font("Helvetica", "B", 14)
    numero_factura = factura.get("numero_factura", "N/A")
    pdf.cell(0, 8, f"Factura {numero_factura}", ln=1)

    pdf.set_font("Helvetica", "", 11)
    detalle_rows = [
        ("Número de Factura", numero_factura),
        ("Fecha de Emisión", _format_date(factura.get("fecha_emision"))),
        ("Fecha de Vencimiento", _format_date(factura.get("fecha_vencimiento"))),
        ("Cliente", cliente.get("razon_social") or cliente.get("nombre") or "-"),
        ("RUC", cliente.get("ruc") or "-"),
    ]

    y_position = pdf.get_y() + 2
    for label, value in detalle_rows:
        pdf.set_xy(25, y_position)
        pdf.set_text_color(*MUTED_TEXT_COLOR)
        pdf.cell(60, 7, label)
        pdf.set_text_color(*TEXT_COLOR)
        pdf.cell(0, 7, str(value))
        y_position += 7

    pdf.set_xy(20, card_y + 65)
    pdf.set_fill_color(*PRIMARY_COLOR)
    pdf.set_text_color(255, 255, 255)
    pdf.rect(20, card_y + 65, 170, 25, "F")
    pdf.set_xy(20, card_y + 65)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(170, 8, "MONTO TOTAL A PAGAR", align="C", ln=1)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(170, 12, _format_currency(factura.get("total")), align="C")

    pdf.set_xy(20, card_y + 92)
    pdf.set_fill_color(*WARNING_BG)
    pdf.set_draw_color(*WARNING_BORDER)
    pdf.rect(20, card_y + 92, 170, 20, "DF")
    pdf.set_xy(24, card_y + 96)
    pdf.set_text_color(*TEXT_COLOR)
    pdf.set_font("Helvetica", "", 10)
    advertencia = (
        "Importante: por favor proceda con el pago antes de la fecha de vencimiento para evitar recargos adicionales."
    )
    pdf.multi_cell(162, 6, advertencia)

    pdf.ln(25)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*TEXT_COLOR)
    pdf.cell(0, 8, "Detalle de Ítems", ln=1)

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(*PRIMARY_COLOR)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(90, 8, "Descripción", border=0, fill=True)
    pdf.cell(30, 8, "Cantidad", border=0, fill=True, align="C")
    pdf.cell(40, 8, "Precio Unit.", border=0, fill=True, align="R")
    pdf.cell(30, 8, "Subtotal", border=0, fill=True, align="R")
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*TEXT_COLOR)

    if items:
        for item in items:
            descripcion = item.get("descripcion", "-")
            cantidad = item.get("cantidad", 0)
            precio = item.get("precio_unitario") or item.get("precio") or 0
            subtotal = item.get("subtotal") or (float(precio or 0) * float(cantidad or 0))

            pdf.cell(90, 8, str(descripcion), border=0)
            pdf.cell(30, 8, str(cantidad), border=0, align="C")
            pdf.cell(40, 8, _format_currency(precio), border=0, align="R")
            pdf.cell(30, 8, _format_currency(subtotal), border=0, align="R")
            pdf.ln()
    else:
        pdf.cell(0, 8, "Sin ítems registrados para esta factura.", ln=1)

    pdf.ln(10)
    pdf.set_text_color(*MUTED_TEXT_COLOR)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0,
        6,
        "Gracias por confiar en nuestros servicios. Si tiene consultas, comuníquese con nosotros.",
    )

    pdf_bytes = pdf.output(dest="S")
    return bytes(pdf_bytes)


def render_facturas():
    """Renderiza la página de gestión de facturas"""
    st.header("📄 Gestión de Facturas")
    
    db = st.session_state.db_client
    n8n = st.session_state.n8n_client
    
    # Verificar conexión
    if not db.health_check():
        st.error("❌ No hay conexión con Supabase")
        st.info("Verifica las credenciales en `.streamlit/secrets.toml`")
        return
    
    # Verificar si hay una factura para editar
    if st.session_state.get('editar_factura_id'):
        render_editar_factura(db, st.session_state.editar_factura_id)
        return
    
    # Verificar si se debe crear una nueva factura para un cliente específico
    if st.session_state.get('nuevo_factura_cliente'):
        render_nueva_factura(db, n8n, cliente_id=st.session_state.nuevo_factura_cliente)
        return
    
    # Tabs principales
    tab1, tab2, tab3 = st.tabs(["📋 Listado de Facturas", "➕ Nueva Factura", "📊 Análisis"])
    
    with tab1:
        render_listado_facturas(db, n8n)
    
    with tab2:
        render_nueva_factura(db, n8n)
    
    with tab3:
        render_analisis_facturas(db)


def render_listado_facturas(db, n8n):
    """Renderiza el listado de facturas"""
    st.subheader("📋 Listado de Facturas")
    
    # Controles superiores
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        # Filtro por estado
        estados = ["Todas", "Pendiente", "Pagada", "Vencida", "Cancelada"]
        estado_filtro = st.selectbox(
            "🔍 Filtrar por Estado",
            estados,
            key="filtro_estado_factura"
        )
    
    with col2:
        # Búsqueda
        busqueda = st.text_input(
            "🔎 Buscar",
            placeholder="Número de factura o RUC del cliente...",
            key="busqueda_factura"
        )
    
    with col3:
        st.write("")  # Espaciador
        st.write("")  # Espaciador
        if st.button("🔄 Refrescar", use_container_width=True, key="refresh_facturas"):
            if 'factura_seleccionada' in st.session_state:
                del st.session_state.factura_seleccionada
            st.session_state.refresh_facturas_timestamp = pd.Timestamp.now()
    
    # Obtener facturas
    with st.spinner("Cargando facturas..."):
        if estado_filtro != "Todas":
            facturas = db.get_facturas_by_estado(estado_filtro.lower())
        else:
            facturas = db.get_facturas()
    
    if not facturas:
        st.info("📝 No hay facturas registradas aún.")
        st.markdown("Crea tu primera factura en la pestaña **Nueva Factura**")
        return
    
    # Convertir a DataFrame
    df_facturas = pd.DataFrame(facturas)
    
    # Aplicar búsqueda si existe
    if busqueda:
        mask = (
            df_facturas['numero_factura'].str.contains(busqueda, case=False, na=False) |
            df_facturas['clientes'].apply(lambda x: busqueda.lower() in str(x.get('ruc', '')).lower() if isinstance(x, dict) else False) |
            df_facturas['clientes'].apply(lambda x: busqueda.lower() in str(x.get('razon_social', '')).lower() if isinstance(x, dict) else False)
        )
        df_facturas = df_facturas[mask]
    
    if df_facturas.empty:
        st.warning(f"No se encontraron facturas con: '{busqueda}'")
        return
    
    # Mostrar métricas rápidas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 Total Facturado",
            f"S/ {df_facturas['total'].sum():,.2f}"
        )
    
    with col2:
        pendientes = df_facturas[df_facturas['estado'] == 'pendiente']
        st.metric(
            "⏳ Pendientes",
            len(pendientes),
            f"S/ {pendientes['total'].sum():,.2f}" if len(pendientes) > 0 else "S/ 0.00"
        )
    
    with col3:
        pagadas = df_facturas[df_facturas['estado'] == 'pagada']
        st.metric(
            "✅ Pagadas",
            len(pagadas),
            f"S/ {pagadas['total'].sum():,.2f}" if len(pagadas) > 0 else "S/ 0.00"
        )
    
    with col4:
        vencidas = df_facturas[df_facturas['estado'] == 'vencida']
        st.metric(
            "⚠️ Vencidas",
            len(vencidas),
            f"S/ {vencidas['total'].sum():,.2f}" if len(vencidas) > 0 else "S/ 0.00"
        )
    
    st.markdown("---")
    
    # Mostrar facturas
    st.markdown(f"**Total: {len(df_facturas)} factura(s)**")
    
    for idx, factura in df_facturas.iterrows():
        with st.container():
            # Extraer datos del cliente (viene del join)
            cliente_data = factura.get('clientes', {})
            cliente_ruc = cliente_data.get('ruc', 'N/A') if isinstance(cliente_data, dict) else 'N/A'
            cliente_nombre = cliente_data.get('razon_social', 'N/A') if isinstance(cliente_data, dict) else 'N/A'
            
            # Badge de estado
            estado_colors = {
                'pendiente': '🟡',
                'pagada': '🟢',
                'vencida': '🔴',
                'cancelada': '⚫'
            }
            estado_badge = estado_colors.get(factura['estado'], '⚪')
            
            col1, col2, col3, col4 = st.columns([2, 3, 2, 2])
            
            with col1:
                st.markdown(f"**📄 {factura['numero_factura']}**")
                st.markdown(f"{estado_badge} **{factura['estado'].upper()}**")
            
            with col2:
                st.markdown(f"**👤 Cliente:** {cliente_nombre}")
                st.caption(f"RUC: {cliente_ruc}")
            
            with col3:
                st.markdown(f"**📅 Emisión:** {factura['fecha_emision']}")
                st.caption(f"**⏰ Vencimiento:** {factura['fecha_vencimiento']}")
            
            with col4:
                st.markdown(f"**💰 Total**")
                st.markdown(f"### S/ {factura['total']:,.2f}")
            
            # Botón para ver detalles
            if st.button("👁️ Ver Detalles", key=f"ver_factura_{factura['id']}"):
                st.session_state.factura_seleccionada = factura['id']
            
            st.markdown("---")
        
        # Mostrar detalles si está seleccionada
        if st.session_state.get('factura_seleccionada') == factura['id']:
            render_detalles_factura(db, n8n, factura['id'])


def render_detalles_factura(db, n8n, factura_id: str):
    """Renderiza los detalles completos de una factura"""
    
    # Obtener factura con datos del cliente
    factura = db.get_factura_by_id(factura_id)
    
    if not factura:
        st.error("Factura no encontrada")
        del st.session_state.factura_seleccionada
        return
    
    # Obtener ítems de la factura
    items = db.get_items_factura(factura_id)
    
    # Modal con detalles
    with st.expander(f"📄 Detalles de {factura['numero_factura']}", expanded=True):
        
        # Información del cliente
        st.markdown("### 👤 Información del Cliente")
        cliente_data = factura.get('clientes', {})
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Razón Social:** {cliente_data.get('razon_social', 'N/A')}")
            st.markdown(f"**RUC:** {cliente_data.get('ruc', 'N/A')}")
        
        with col2:
            st.markdown(f"**Email:** {cliente_data.get('email', 'N/A')}")
            st.markdown(f"**Teléfono:** {cliente_data.get('telefono', 'N/A')}")
        
        if cliente_data.get('direccion'):
            st.markdown(f"**Dirección:** {cliente_data.get('direccion')}")
        
        st.markdown("---")
        
        # Información de la factura
        st.markdown("### 📋 Información de la Factura")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"**Número:** {factura['numero_factura']}")
            st.markdown(f"**Estado:** {factura['estado'].upper()}")
        
        with col2:
            st.markdown(f"**Fecha Emisión:** {factura['fecha_emision']}")
            st.markdown(f"**Fecha Vencimiento:** {factura['fecha_vencimiento']}")
        
        with col3:
            st.markdown(f"**Subtotal:** S/ {factura['subtotal']:,.2f}")
            st.markdown(f"**IGV (18%):** S/ {factura['igv']:,.2f}")
            st.markdown(f"**TOTAL:** S/ {factura['total']:,.2f}")
        
        if factura.get('notas'):
            st.markdown(f"**Notas:** {factura['notas']}")
        
        st.markdown("---")
        
        # Ítems de la factura
        st.markdown("### 📦 Ítems de la Factura")
        
        if items:
            df_items = pd.DataFrame(items)
            
            # Formatear para mostrar
            df_display = df_items[['descripcion', 'cantidad', 'precio_unitario', 'subtotal']].copy()
            df_display.columns = ['Descripción', 'Cantidad', 'Precio Unitario', 'Subtotal']
            df_display['Precio Unitario'] = df_display['Precio Unitario'].apply(lambda x: f"S/ {x:,.2f}")
            df_display['Subtotal'] = df_display['Subtotal'].apply(lambda x: f"S/ {x:,.2f}")
            
            st.dataframe(
                df_display,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Esta factura no tiene ítems registrados")
        
        st.markdown("---")
        
        # Acciones
        st.markdown("### 🔧 Acciones")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("✏️ Editar", key=f"editar_factura_{factura_id}", use_container_width=True):
                st.session_state.editar_factura_id = factura_id
                del st.session_state.factura_seleccionada
                st.rerun()
        
        with col2:
            # Cambiar estado
            nuevo_estado = st.selectbox(
                "Estado",
                ["pendiente", "pagada", "vencida", "cancelada"],
                index=["pendiente", "pagada", "vencida", "cancelada"].index(factura['estado']),
                key=f"estado_{factura_id}"
            )
            if nuevo_estado != factura['estado']:
                if st.button("💾 Guardar Estado", key=f"guardar_estado_{factura_id}", use_container_width=True):
                    if db.actualizar_factura(factura_id, {'estado': nuevo_estado}):
                        st.success(f"Estado actualizado a: {nuevo_estado}")
                        st.rerun()
        
        pdf_state_key = f"pdf_bytes_{factura_id}"
        pdf_name_key = f"pdf_name_{factura_id}"
        with col3:
            generar_pdf = st.button("📄 Generar PDF", key=f"pdf_{factura_id}", use_container_width=True)

            if generar_pdf:
                with st.spinner("Generando PDF..."):
                    pdf_bytes = generar_pdf_factura_local(
                        factura,
                        cliente_data if isinstance(cliente_data, dict) else {},
                        items or []
                    )
                st.session_state[pdf_state_key] = pdf_bytes
                st.session_state[pdf_name_key] = f"{factura.get('numero_factura', factura_id)}.pdf"
                st.success("PDF generado exitosamente")

            if st.session_state.get(pdf_state_key):
                st.download_button(
                    "⬇️ Descargar PDF",
                    data=st.session_state[pdf_state_key],
                    file_name=st.session_state.get(pdf_name_key, "factura.pdf"),
                    mime="application/pdf",
                    key=f"download_pdf_{factura_id}",
                    use_container_width=True
                )
        
        with col4:
            # Enviar por email (n8n)
            if st.button("📧 Enviar Email", key=f"email_{factura_id}", use_container_width=True):
                email = cliente_data.get('email')

                if not email:
                    st.error("El cliente no tiene email registrado")
                elif not getattr(n8n, "email_webhook_url", None):
                    st.warning("El webhook de n8n para envío de correos no está configurado")
                else:
                    # Construir payload utilizando la información disponible
                    payload = {}

                    campos_factura = [
                        ("cliente_id", factura.get("cliente_id")),
                        ("cliente_ruc", cliente_data.get("ruc")),
                        ("cliente_razon_social", cliente_data.get("razon_social")),
                        # Campos repetidos: usamos razón social como nombre comercial
                        ("cliente_nombre", cliente_data.get("razon_social")),
                        ("cliente_email", email),
                        ("cliente_telefono", cliente_data.get("telefono")),
                        ("total", factura.get("total")),
                    ]

                    for clave, valor in campos_factura:
                        if valor not in (None, "", []):
                            payload[clave] = valor

                    # Preparar items de la factura
                    items_payload = []
                    for item in items:
                        item_payload = {
                            "descripcion": item.get("descripcion"),
                            "cantidad": item.get("cantidad"),
                            "precio": item.get("precio_unitario"),
                        }
                        # Filtrar valores vacíos
                        item_payload = {k: v for k, v in item_payload.items() if v not in (None, "", [])}
                        if item_payload:
                            items_payload.append(item_payload)

                    payload["items"] = items_payload

                    with st.spinner(f"Enviando datos de la factura a n8n..."):
                        resultado = n8n.enviar_factura_email_webhook(payload)

                    if resultado.get("success"):
                        st.success(f"Datos enviados correctamente al webhook de n8n para {email}")
                    else:
                        st.error(f"No se pudo contactar con n8n: {resultado.get('error', 'Error desconocido')}")
        
        with col5:
            if st.button("❌ Cerrar", key=f"cerrar_factura_{factura_id}", use_container_width=True):
                if 'factura_seleccionada' in st.session_state:
                    del st.session_state.factura_seleccionada
                st.rerun()


def render_nueva_factura(db, n8n, cliente_id: Optional[str] = None):
    """Renderiza el formulario para crear una nueva factura"""
    st.subheader("➕ Crear Nueva Factura")
    
    # Botón para volver si viene de un cliente específico
    if cliente_id:
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("⬅️ Volver"):
                del st.session_state.nuevo_factura_cliente
                st.session_state.current_page = "Clientes"
                st.rerun()
        st.markdown("---")
    
    # Mostrar mensaje de éxito si existe
    if st.session_state.get('factura_creada_exitosamente'):
        st.success(f"✅ Factura **{st.session_state.get('ultimo_numero_factura')}** creada exitosamente")
        st.balloons()
        del st.session_state.factura_creada_exitosamente
        if 'ultimo_numero_factura' in st.session_state:
            del st.session_state.ultimo_numero_factura
        st.info("💡 La factura se creó correctamente. Puedes verla en el **Listado de Facturas**")
    
    # Verificar si hay un proceso de creación en curso
    if st.session_state.get('creando_factura'):
        st.warning("⏳ Guardando factura... Por favor espera.")
        return
    
    # Obtener clientes para el selector
    clientes = db.get_clientes()
    
    if not clientes:
        st.warning("⚠️ No hay clientes registrados")
        st.info("Primero debes crear al menos un cliente en la sección **Clientes**")
        return
    
    # Preparar opciones de clientes
    clientes_opciones = {f"{c['razon_social']} (RUC: {c['ruc']})": c['id'] for c in clientes}
    
    # Inicializar items en session state
    if 'items_factura' not in st.session_state:
        st.session_state.items_factura = []
    
    # Inicializar contador de ítem para limpiar campos
    if 'item_counter' not in st.session_state:
        st.session_state.item_counter = 0
    
    # Sección de ítems (fuera del formulario principal)
    st.markdown("#### 📦 Ítems de la Factura")
    
    # Campos para agregar ítems
    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
    
    with col1:
        item_descripcion = st.text_input("Descripción", key=f"item_desc_{st.session_state.item_counter}", placeholder="Descripción del ítem")
    
    with col2:
        item_cantidad = st.number_input("Cantidad", min_value=1, value=1, step=1, key=f"item_cant_{st.session_state.item_counter}")
    
    with col3:
        item_precio = st.number_input("Precio Unit.", min_value=0.01, value=1.00, step=0.01, key=f"item_precio_{st.session_state.item_counter}")
    
    with col4:
        st.write("")  # Espaciador
        st.write("")  # Espaciador
        agregar_item = st.button("➕ Agregar Ítem", use_container_width=True, key=f"btn_agregar_item_{st.session_state.item_counter}")
    
    # Procesar agregar ítem
    if agregar_item:
        if item_descripcion and item_descripcion.strip():
            item_subtotal = item_cantidad * item_precio
            st.session_state.items_factura.append({
                'descripcion': item_descripcion.strip(),
                'cantidad': item_cantidad,
                'precio_unitario': item_precio,
                'subtotal': item_subtotal
            })
            # Incrementar contador para limpiar campos
            st.session_state.item_counter += 1
            st.rerun()
    
    # Mostrar ítems agregados
    if st.session_state.items_factura:
        st.markdown("**Ítems agregados:**")
        
        df_items = pd.DataFrame(st.session_state.items_factura)
        df_display = df_items.copy()
        df_display['Precio Unitario'] = df_display['precio_unitario'].apply(lambda x: f"S/ {x:,.2f}")
        df_display['Subtotal'] = df_display['subtotal'].apply(lambda x: f"S/ {x:,.2f}")
        df_display = df_display[['descripcion', 'cantidad', 'Precio Unitario', 'Subtotal']]
        df_display.columns = ['Descripción', 'Cantidad', 'Precio Unit.', 'Subtotal']
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Botón para limpiar ítems
        if st.button("🗑️ Limpiar Todos los Ítems", use_container_width=True, type="secondary"):
            st.session_state.items_factura = []
            if 'item_counter' in st.session_state:
                st.session_state.item_counter = 0
            st.rerun()
        
        # Calcular totales
        subtotal_total = sum(item['subtotal'] for item in st.session_state.items_factura)
        igv_total = subtotal_total * 0.18
        total = subtotal_total + igv_total
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"**Subtotal:** S/ {subtotal_total:,.2f}")
        with col2:
            st.markdown(f"**IGV (18%):** S/ {igv_total:,.2f}")
        with col3:
            st.markdown(f"**TOTAL:** S/ {total:,.2f}")
    else:
        st.info("No hay ítems agregados. Agrega al menos un ítem para crear la factura.")
    
    st.markdown("---")
    
    # Usar un key único para el formulario
    if 'form_factura_key' not in st.session_state:
        st.session_state.form_factura_key = 0
    
    with st.form(f"form_nueva_factura_{st.session_state.form_factura_key}", clear_on_submit=True):
        
        st.markdown("#### 👤 Cliente")
        
        # Seleccionar cliente
        if cliente_id:
            # Cliente preseleccionado
            cliente_seleccionado = db.get_cliente_by_id(cliente_id)
            st.info(f"**Cliente:** {cliente_seleccionado['razon_social']} (RUC: {cliente_seleccionado['ruc']})")
            cliente_id_form = cliente_id
        else:
            # Selector de cliente
            cliente_nombre = st.selectbox(
                "Seleccionar Cliente *",
                options=list(clientes_opciones.keys()),
                help="Selecciona el cliente para esta factura"
            )
            cliente_id_form = clientes_opciones[cliente_nombre]
        
        st.markdown("---")
        st.markdown("#### 📅 Fechas")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fecha_emision = st.date_input(
                "Fecha de Emisión *",
                value=datetime.now(),
                help="Fecha en que se emite la factura"
            )
        
        with col2:
            # Sugerir vencimiento a 30 días
            fecha_vencimiento = st.date_input(
                "Fecha de Vencimiento *",
                value=datetime.now() + timedelta(days=30),
                help="Fecha límite de pago"
            )
        
        st.markdown("---")
        st.markdown("#### 📝 Información Adicional")
        
        notas = st.text_area(
            "Notas (Opcional)",
            placeholder="Observaciones, términos y condiciones, etc.",
            help="Información adicional sobre la factura"
        )
        
        st.markdown("---")
        st.caption("* Campos obligatorios")
        
        # Botón de envío
        col1, col2 = st.columns([1, 3])
        
        with col1:
            submit = st.form_submit_button("💾 Crear Factura", type="primary", use_container_width=True)
        
        if submit:
            # Validaciones
            errores = []
            
            if not st.session_state.items_factura:
                errores.append("Debes agregar al menos un ítem a la factura")
            
            if fecha_vencimiento < fecha_emision:
                errores.append("La fecha de vencimiento no puede ser anterior a la fecha de emisión")
            
            if errores:
                for error in errores:
                    st.error(f"❌ {error}")
            else:
                # Marcar que estamos creando una factura
                st.session_state.creando_factura = True
                
                # Calcular totales
                subtotal = sum(item['subtotal'] for item in st.session_state.items_factura)
                igv = subtotal * 0.18
                total = subtotal + igv
                
                # Crear la factura
                datos_factura = {
                    'cliente_id': cliente_id_form,
                    'fecha_emision': fecha_emision.isoformat(),
                    'fecha_vencimiento': fecha_vencimiento.isoformat(),
                    'subtotal': round(subtotal, 2),
                    'igv': round(igv, 2),
                    'total': round(total, 2),
                    'estado': 'pendiente',
                    # 'notas': notas.strip() if notas else None  # Comentado: la columna notas no existe en la tabla
                }
                
                with st.spinner("Creando factura..."):
                    factura_creada = db.crear_factura(datos_factura)
                
                if factura_creada:
                    # Crear los ítems
                    factura_id = factura_creada['id']
                    items_creados = True
                    
                    for item in st.session_state.items_factura:
                        item_data = {
                            'factura_id': factura_id,
                            'descripcion': item['descripcion'],
                            'cantidad': item['cantidad'],
                            'precio_unitario': item['precio_unitario'],
                            'subtotal': item['subtotal']
                        }
                        
                        if not db.crear_item_factura(item_data):
                            items_creados = False
                            break
                    
                    # Limpiar bandera de creación
                    if 'creando_factura' in st.session_state:
                        del st.session_state.creando_factura
                    
                    if items_creados:
                        # Enviar datos al webhook de n8n para procesar la factura
                        try:
                            # Obtener datos del cliente
                            cliente_data = db.get_cliente_by_id(cliente_id_form)
                            
                            if cliente_data:
                                # Preparar el payload para n8n
                                items_webhook = [
                                    {
                                        "descripcion": item['descripcion'],
                                        "cantidad": item['cantidad'],
                                        "precio": item['precio_unitario']
                                    }
                                    for item in st.session_state.items_factura
                                ]
                                
                                payload_n8n = {
                                    "cliente_id": cliente_data.get('id', ''),
                                    "cliente_ruc": cliente_data.get('ruc', ''),
                                    "cliente_razon_social": cliente_data.get('razon_social', ''),
                                    "cliente_nombre": cliente_data.get('razon_social', ''),
                                    "cliente_email": cliente_data.get('email', ''),
                                    "cliente_telefono": cliente_data.get('telefono', ''),
                                    "total": round(total, 2),
                                    "items": items_webhook
                                }
                                
                                # Enviar al webhook de n8n
                                with st.spinner("Enviando factura a n8n..."):
                                    response_n8n = n8n.enviar_factura_email_webhook(payload_n8n)
                                
                                if response_n8n.get('success') == False:
                                    st.warning(f"⚠️ Factura creada pero hubo un problema al enviar a n8n: {response_n8n.get('error', 'Error desconocido')}")
                        except Exception as e:
                            st.warning(f"⚠️ Factura creada pero hubo un problema al enviar a n8n: {str(e)}")
                        
                        # Limpiar ítems
                        st.session_state.items_factura = []
                        
                        # Resetear contador de ítems
                        if 'item_counter' in st.session_state:
                            st.session_state.item_counter = 0
                        
                        # Incrementar el key del formulario
                        st.session_state.form_factura_key += 1
                        
                        # Guardar en session state para mostrar después
                        st.session_state.factura_creada_exitosamente = True
                        st.session_state.ultimo_numero_factura = factura_creada.get('numero_factura', 'N/A')
                        
                        # Limpiar cliente preseleccionado si existe
                        if 'nuevo_factura_cliente' in st.session_state:
                            del st.session_state.nuevo_factura_cliente
                        
                        st.rerun()
                    else:
                        st.error("❌ Error al crear los ítems de la factura")
                else:
                    # Limpiar bandera de creación
                    if 'creando_factura' in st.session_state:
                        del st.session_state.creando_factura
                    st.error("❌ Error al crear la factura")


def render_editar_factura(db, factura_id: str):
    """Renderiza el formulario para editar una factura"""
    st.subheader("✏️ Editar Factura")
    
    # Obtener datos de la factura
    factura = db.get_factura_by_id(factura_id)
    
    if not factura:
        st.error("Factura no encontrada")
        if 'editar_factura_id' in st.session_state:
            del st.session_state.editar_factura_id
        return
    
    # Obtener ítems
    items = db.get_items_factura(factura_id)
    
    # Botón para volver
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ Volver"):
            del st.session_state.editar_factura_id
            st.rerun()
    
    st.markdown("---")
    
    # Información del cliente (no editable)
    st.markdown("#### 👤 Cliente")
    cliente_data = factura.get('clientes', {})
    st.info(f"**{cliente_data.get('razon_social', 'N/A')}** (RUC: {cliente_data.get('ruc', 'N/A')})")
    
    # Formulario de edición
    with st.form("form_editar_factura"):
        
        st.markdown("#### 📋 Información de la Factura")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input(
                "Número de Factura",
                value=factura['numero_factura'],
                disabled=True,
                help="El número de factura no se puede modificar"
            )
        
        with col2:
            estado = st.selectbox(
                "Estado",
                ["pendiente", "pagada", "vencida", "cancelada"],
                index=["pendiente", "pagada", "vencida", "cancelada"].index(factura['estado'])
            )
        
        st.markdown("#### 📅 Fechas")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fecha_emision = st.date_input(
                "Fecha de Emisión",
                value=datetime.fromisoformat(factura['fecha_emision'])
            )
        
        with col2:
            fecha_vencimiento = st.date_input(
                "Fecha de Vencimiento",
                value=datetime.fromisoformat(factura['fecha_vencimiento'])
            )
        
        st.markdown("#### 📝 Información Adicional")
        
        notas = st.text_area(
            "Notas",
            value=factura.get('notas', '') or '',
            placeholder="Observaciones, términos y condiciones, etc."
        )
        
        st.markdown("---")
        
        # Mostrar totales actuales
        st.markdown("#### 💰 Totales Actuales")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Subtotal", f"S/ {factura['subtotal']:,.2f}")
        with col2:
            st.metric("IGV (18%)", f"S/ {factura['igv']:,.2f}")
        with col3:
            st.metric("Total", f"S/ {factura['total']:,.2f}")
        
        st.caption("💡 Para modificar los totales, edita los ítems de la factura")
        
        st.markdown("---")
        
        # Botones
        col1, col2 = st.columns([1, 3])
        
        with col1:
            submit = st.form_submit_button("💾 Guardar Cambios", type="primary", use_container_width=True)
        
        with col2:
            if st.form_submit_button("❌ Cancelar", use_container_width=True):
                del st.session_state.editar_factura_id
                st.rerun()
        
        if submit:
            # Validaciones
            if fecha_vencimiento < fecha_emision:
                st.error("❌ La fecha de vencimiento no puede ser anterior a la fecha de emisión")
            else:
                # Actualizar la factura
                datos_actualizados = {
                    'estado': estado,
                    'fecha_emision': fecha_emision.isoformat(),
                    'fecha_vencimiento': fecha_vencimiento.isoformat(),
                    # 'notas': notas.strip() if notas else None  # Comentado: la columna notas no existe en la tabla
                }
                
                with st.spinner("Actualizando factura..."):
                    actualizado = db.actualizar_factura(factura_id, datos_actualizados)
                
                if actualizado:
                    st.success(f"✅ Factura **{factura['numero_factura']}** actualizada exitosamente")
                    st.balloons()
                    
                    # Limpiar y volver
                    del st.session_state.editar_factura_id
                    st.info("Volviendo al listado...")
                    st.rerun()
                else:
                    st.error("❌ Error al actualizar la factura")
    
    # Sección de ítems (fuera del formulario principal)
    st.markdown("---")
    st.markdown("#### 📦 Ítems de la Factura")
    
    if items:
        df_items = pd.DataFrame(items)
        
        # Mostrar ítems
        for idx, item in enumerate(items):
            with st.expander(f"📄 {item['descripcion']} (S/ {item['subtotal']:,.2f})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"**Cantidad:** {item['cantidad']}")
                
                with col2:
                    st.markdown(f"**Precio Unitario:** S/ {item['precio_unitario']:,.2f}")
                
                with col3:
                    st.markdown(f"**Subtotal:** S/ {item['subtotal']:,.2f}")
                
                st.caption(f"ID: {item['id']}")
        
        st.info("💡 La edición de ítems se implementará en una próxima versión")
    else:
        st.warning("Esta factura no tiene ítems")


def render_analisis_facturas(db):
    """Renderiza análisis y estadísticas de facturas"""
    st.subheader("📊 Análisis de Facturas")
    
    # Obtener datos
    with st.spinner("Analizando datos..."):
        facturas = db.get_facturas()
    
    if not facturas or len(facturas) == 0:
        st.info("No hay suficientes datos para mostrar análisis de facturas.")
        st.markdown("Crea algunas facturas para ver estadísticas y gráficos.")
        return
    
    df_facturas = pd.DataFrame(facturas)
    
    # Métricas generales
    st.markdown("### 📈 Métricas Generales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 Total Facturado",
            f"S/ {df_facturas['total'].sum():,.2f}"
        )
    
    with col2:
        st.metric(
            "📄 Total Facturas",
            len(df_facturas)
        )
    
    with col3:
        promedio = df_facturas['total'].mean()
        st.metric(
            "📊 Promedio por Factura",
            f"S/ {promedio:,.2f}"
        )
    
    with col4:
        # Tasa de pago
        pagadas = len(df_facturas[df_facturas['estado'] == 'pagada'])
        tasa = (pagadas / len(df_facturas)) * 100 if len(df_facturas) > 0 else 0
        st.metric(
            "✅ Tasa de Pago",
            f"{tasa:.1f}%"
        )
    
    st.markdown("---")
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        # Gráfico de estados
        st.markdown("### 🎨 Distribución por Estado")
        
        estados_count = df_facturas['estado'].value_counts()
        
        fig_estados = px.pie(
            values=estados_count.values,
            names=estados_count.index,
            title="Facturas por Estado",
            color_discrete_map={
                'pendiente': '#FFC107',
                'pagada': '#4CAF50',
                'vencida': '#F44336',
                'cancelada': '#9E9E9E'
            }
        )
        
        st.plotly_chart(fig_estados, use_container_width=True)
    
    with col2:
        # Gráfico de montos por estado
        st.markdown("### 💰 Montos por Estado")
        
        montos_estado = df_facturas.groupby('estado')['total'].sum().reset_index()
        
        fig_montos = px.bar(
            montos_estado,
            x='estado',
            y='total',
            title="Total Facturado por Estado",
            labels={'estado': 'Estado', 'total': 'Monto Total (S/)'},
            color='estado',
            color_discrete_map={
                'pendiente': '#FFC107',
                'pagada': '#4CAF50',
                'vencida': '#F44336',
                'cancelada': '#9E9E9E'
            }
        )
        
        st.plotly_chart(fig_montos, use_container_width=True)
    
    st.markdown("---")
    
    # Evolución temporal
    st.markdown("### 📅 Evolución Temporal")
    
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
    
    fig_evolucion.add_trace(go.Bar(
        x=evolucion['Mes'],
        y=evolucion['Total Facturado'],
        name='Total Facturado (S/)',
        marker_color='#2196F3'
    ))
    
    fig_evolucion.add_trace(go.Scatter(
        x=evolucion['Mes'],
        y=evolucion['Cantidad Facturas'],
        name='Cantidad Facturas',
        yaxis='y2',
        marker_color='#FF9800'
    ))
    
    fig_evolucion.update_layout(
        title='Evolución de Facturación Mensual',
        xaxis_title='Mes',
        yaxis_title='Total Facturado (S/)',
        yaxis2=dict(
            title='Cantidad Facturas',
            overlaying='y',
            side='right'
        ),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_evolucion, use_container_width=True)
    
    st.markdown("---")
    
    # Top clientes
    st.markdown("### 🏆 Top Clientes por Facturación")
    
    # Extraer datos de clientes y agrupar
    df_facturas['cliente_nombre'] = df_facturas['clientes'].apply(
        lambda x: x.get('razon_social', 'N/A') if isinstance(x, dict) else 'N/A'
    )
    
    top_clientes = df_facturas.groupby('cliente_nombre')['total'].agg(['sum', 'count']).reset_index()
    top_clientes.columns = ['Cliente', 'Total', 'Cantidad']
    top_clientes = top_clientes.sort_values('Total', ascending=False).head(10)
    
    fig_top = px.bar(
        top_clientes,
        x='Total',
        y='Cliente',
        orientation='h',
        title='Top 10 Clientes por Facturación',
        labels={'Total': 'Total Facturado (S/)', 'Cliente': 'Cliente'},
        color='Total',
        color_continuous_scale='Blues'
    )
    
    st.plotly_chart(fig_top, use_container_width=True)

