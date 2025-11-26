"""
Cliente para comunicarse con n8n via webhooks
SOLO se usa para procesos de facturación (generar PDF, enviar emails, etc.)
Las operaciones de base de datos se hacen directo con Supabase
"""
import requests
import streamlit as st
from typing import Dict, List, Any, Optional


class N8NClient:
    """Cliente para interactuar con n8n webhooks - SOLO para facturación"""
    
    def __init__(self, base_url: str = None, email_webhook_url: str = None):
        """
        Inicializa el cliente de n8n
        
        Args:
            base_url: URL base de n8n (ej: http://localhost:5678)
        """
        # Intentar obtener de secrets de Streamlit primero
        try:
            self.base_url = st.secrets.get("n8n", {}).get("base_url", "")
            self.email_webhook_url = st.secrets.get("n8n", {}).get("email_webhook_url", "")
        except:
            self.base_url = ""
            self.email_webhook_url = ""
        
        # Si no está en secrets, usar el parámetro o variable de entorno
        if not self.base_url:
            import os
            self.base_url = base_url or os.getenv("N8N_BASE_URL", "")
        
        if not self.email_webhook_url:
            import os
            # Se permite enviar el webhook completo vía parámetro o variable de entorno
            self.email_webhook_url = (
                email_webhook_url
                or os.getenv("N8N_EMAIL_WEBHOOK_URL", "")
                or ""  # Se asigna más adelante un valor por defecto si aplica
            )
        
        # URL por defecto proporcionada por el usuario (solo para el flujo de envío de correos)
        if not self.email_webhook_url:
            self.email_webhook_url = "https://n8n.yamboly.lat/webhook/crear-factura"
    
    def _make_request(self, endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
        """
        Hace una petición HTTP a n8n
        
        Args:
            endpoint: Endpoint del webhook (ej: /webhook/get-facturas)
            method: Método HTTP (GET, POST, PUT, DELETE)
            data: Datos a enviar en el body
            
        Returns:
            Respuesta JSON del webhook
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=10)
            elif method == "PUT":
                response = requests.put(url, json=data, timeout=10)
            elif method == "DELETE":
                response = requests.delete(url, json=data, timeout=10)
            else:
                raise ValueError(f"Método HTTP no soportado: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            st.error(f"Error al conectar con n8n: {str(e)}")
            return {"error": str(e), "data": []}
    
    # ==================== FACTURACIÓN (Webhooks n8n) ====================
    
    def generar_pdf_factura(self, factura_id: str) -> Dict[str, Any]:
        """
        Genera el PDF de una factura usando n8n
        
        Args:
            factura_id: ID de la factura
            
        Returns:
            {success: bool, pdf_url: str, error?: str}
        """
        response = self._make_request("/webhook/generar-pdf-factura", "POST", {"factura_id": factura_id})
        return response
    
    def enviar_factura_email(self, factura_id: str, email: str) -> Dict[str, Any]:
        """
        Envía una factura por email usando n8n
        
        Args:
            factura_id: ID de la factura
            email: Email del destinatario
            
        Returns:
            {success: bool, message: str}
        """
        response = self._make_request("/webhook/enviar-factura-email", "POST", {
            "factura_id": factura_id,
            "email": email
        })
        return response
    
    def procesar_facturacion_sunat(self, factura_id: str) -> Dict[str, Any]:
        """
        Procesa la facturación con SUNAT usando n8n
        
        Args:
            factura_id: ID de la factura
            
        Returns:
            {success: bool, sunat_response: dict}
        """
        response = self._make_request("/webhook/procesar-sunat", "POST", {"factura_id": factura_id})
        return response
    
    # ==================== HEALTH CHECK ====================
    
    def health_check(self) -> bool:
        """Verifica si n8n está disponible"""
        try:
            response = requests.get(f"{self.base_url}/healthz", timeout=5)
            return response.status_code == 200
        except:
            return False

    # ==================== WEBHOOK PERSONALIZADO ====================

    def enviar_factura_email_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Envía los datos de la factura al webhook configurado
        para que n8n gestione el envío de correos.
        """
        if not self.email_webhook_url:
            return {"success": False, "error": "Webhook de n8n no configurado"}

        try:
            response = requests.post(self.email_webhook_url, json=payload, timeout=15)
            response.raise_for_status()
            # Algunos flujos de n8n no retornan JSON válido; capturamos esa situación
            try:
                return response.json()
            except ValueError:
                return {"success": True, "message": "Webhook enviado correctamente", "raw_response": response.text}
        except requests.exceptions.RequestException as exc:
            return {"success": False, "error": str(exc)}

