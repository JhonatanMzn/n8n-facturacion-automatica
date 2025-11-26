"""
Cliente para interactuar con Supabase
Maneja todas las operaciones de base de datos (SELECT, INSERT, UPDATE, DELETE)
"""
import streamlit as st
from supabase import create_client, Client
from typing import List, Dict, Any, Optional
import os


class SupabaseClient:
    """Cliente para todas las operaciones de base de datos con Supabase"""
    
    def __init__(self):
        """Inicializa la conexión con Supabase"""
        # Intentar obtener credenciales de secrets de Streamlit
        try:
            self.url = st.secrets["supabase"]["url"]
            self.key = st.secrets["supabase"]["key"]
        except:
            # Si no están en secrets, usar variables de entorno
            self.url = os.getenv("SUPABASE_URL", "")
            self.key = os.getenv("SUPABASE_KEY", "")
        
        if not self.url or not self.key:
            st.error("⚠️ Credenciales de Supabase no configuradas")
            self.client = None
        else:
            try:
                self.client: Client = create_client(self.url, self.key)
            except Exception as e:
                st.error(f"Error al conectar con Supabase: {str(e)}")
                self.client = None
    
    def _execute_query(self, query):
        """
        Ejecuta una consulta y maneja errores
        
        Args:
            query: Query builder de Supabase
            
        Returns:
            Datos de la respuesta o lista vacía
        """
        if not self.client:
            st.error("Cliente de Supabase no inicializado")
            return []
        
        try:
            response = query.execute()
            return response.data
        except Exception as e:
            st.error(f"Error en consulta: {str(e)}")
            return []
    
    def health_check(self) -> bool:
        """Verifica si la conexión con Supabase está activa"""
        if not self.client:
            return False
        try:
            # Intenta hacer una consulta simple
            self.client.table('clientes').select("id").limit(1).execute()
            return True
        except:
            return False
    
    # ==================== CLIENTES ====================
    
    def get_clientes(self) -> List[Dict[str, Any]]:
        """Obtiene todos los clientes"""
        query = self.client.table('clientes').select('*').order('created_at', desc=True)
        return self._execute_query(query)
    
    def get_cliente_by_id(self, cliente_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por ID"""
        try:
            response = self.client.table('clientes').select('*').eq('id', cliente_id).single().execute()
            return response.data
        except:
            return None
    
    def get_cliente_by_ruc(self, ruc: str) -> Optional[Dict[str, Any]]:
        """Obtiene un cliente por RUC"""
        try:
            response = self.client.table('clientes').select('*').eq('ruc', ruc).single().execute()
            return response.data
        except:
            return None
    
    def crear_cliente(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Crea un nuevo cliente
        
        Args:
            datos: Diccionario con datos del cliente
                   {ruc, razon_social, email, telefono?, direccion?}
        """
        try:
            response = self.client.table('clientes').insert(datos).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            st.error(f"Error al crear cliente: {str(e)}")
            return None
    
    def actualizar_cliente(self, cliente_id: str, datos: Dict[str, Any]) -> bool:
        """Actualiza un cliente existente"""
        try:
            # Remover NOW() y usar la función de PostgreSQL
            if 'updated_at' in datos and datos['updated_at'] == 'NOW()':
                del datos['updated_at']
                from datetime import datetime
                datos['updated_at'] = datetime.now().isoformat()
            
            self.client.table('clientes').update(datos).eq('id', cliente_id).execute()
            return True
        except Exception as e:
            st.error(f"Error al actualizar cliente: {str(e)}")
            return False
    
    def eliminar_cliente(self, cliente_id: str) -> bool:
        """
        Elimina un cliente (solo si no tiene facturas)
        
        Args:
            cliente_id: ID del cliente a eliminar
            
        Returns:
            True si se eliminó correctamente
        """
        try:
            # Verificar si tiene facturas
            facturas = self.get_facturas_by_cliente(cliente_id)
            if facturas:
                st.error(f"No se puede eliminar el cliente porque tiene {len(facturas)} factura(s) asociada(s)")
                return False
            
            self.client.table('clientes').delete().eq('id', cliente_id).execute()
            return True
        except Exception as e:
            st.error(f"Error al eliminar cliente: {str(e)}")
            return False
    
    # ==================== FACTURAS ====================
    
    def get_facturas(self, limite: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Obtiene todas las facturas con datos del cliente
        
        Args:
            limite: Número máximo de facturas a retornar
        """
        query = self.client.table('facturas').select(
            '*, clientes(ruc, razon_social, email)'
        ).order('fecha_emision', desc=True)
        if limite:
            query = query.limit(limite)
        return self._execute_query(query)
    
    def get_factura_by_id(self, factura_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene una factura por ID con datos del cliente"""
        try:
            response = self.client.table('facturas').select(
                '*, clientes(ruc, razon_social, email, telefono, direccion)'
            ).eq('id', factura_id).single().execute()
            return response.data
        except:
            return None
    
    def get_facturas_by_cliente(self, cliente_id: str) -> List[Dict[str, Any]]:
        """Obtiene todas las facturas de un cliente con sus datos"""
        query = self.client.table('facturas').select(
            '*, clientes(ruc, razon_social, email)'
        ).eq('cliente_id', cliente_id).order('fecha_emision', desc=True)
        return self._execute_query(query)
    
    def get_facturas_by_estado(self, estado: str) -> List[Dict[str, Any]]:
        """Obtiene facturas por estado (pendiente, pagada, vencida, cancelada)"""
        query = self.client.table('facturas').select('*').eq('estado', estado)
        return self._execute_query(query)
    
    def crear_factura(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Crea una nueva factura
        NOTA: El trigger en Supabase genera automáticamente el numero_factura
        
        Args:
            datos: Diccionario con datos de la factura
                   Campos requeridos: cliente_id, fecha_emision, fecha_vencimiento,
                   subtotal, igv, total
        """
        try:
            response = self.client.table('facturas').insert(datos).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            st.error(f"Error al crear factura: {str(e)}")
            return None
    
    def actualizar_factura(self, factura_id: str, datos: Dict[str, Any]) -> bool:
        """Actualiza una factura existente"""
        try:
            self.client.table('facturas').update(datos).eq('id', factura_id).execute()
            return True
        except Exception as e:
            st.error(f"Error al actualizar factura: {str(e)}")
            return False
    
    # ==================== ITEMS DE FACTURA ====================
    
    def get_items_factura(self, factura_id: str) -> List[Dict[str, Any]]:
        """Obtiene todos los items de una factura"""
        query = self.client.table('factura_items').select('*').eq('factura_id', factura_id)
        return self._execute_query(query)
    
    def crear_item_factura(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Crea un nuevo item de factura"""
        try:
            response = self.client.table('factura_items').insert(datos).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            st.error(f"Error al crear item: {str(e)}")
            return None
    
    # ==================== PAGOS ====================
    
    def get_pagos(self) -> List[Dict[str, Any]]:
        """Obtiene todos los pagos"""
        query = self.client.table('pagos').select('*').order('fecha_pago', desc=True)
        return self._execute_query(query)
    
    def get_pagos_by_factura(self, factura_id: str) -> List[Dict[str, Any]]:
        """Obtiene todos los pagos de una factura"""
        query = self.client.table('pagos').select('*').eq('factura_id', factura_id)
        return self._execute_query(query)
    
    def crear_pago(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Registra un nuevo pago"""
        try:
            response = self.client.table('pagos').insert(datos).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            st.error(f"Error al crear pago: {str(e)}")
            return None
    
    # ==================== TRANSACCIONES CONTABLES ====================
    
    def get_transacciones(self) -> List[Dict[str, Any]]:
        """Obtiene todas las transacciones contables"""
        query = self.client.table('transacciones_contables').select('*').order('fecha', desc=True)
        return self._execute_query(query)
    
    def crear_transaccion(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Crea una nueva transacción contable"""
        try:
            response = self.client.table('transacciones_contables').insert(datos).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            st.error(f"Error al crear transacción: {str(e)}")
            return None
    
    # ==================== ESTADÍSTICAS ====================
    
    def get_estadisticas_dashboard(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas generales para el dashboard
        
        Returns:
            Diccionario con métricas clave
        """
        facturas = self.get_facturas()
        pagos = self.get_pagos()
        
        if not facturas:
            return {
                'total_facturado': 0,
                'facturas_pendientes': 0,
                'igv_recaudado': 0,
                'cantidad_facturas': 0,
                'comisiones_totales': 0
            }
        
        import pandas as pd
        df_facturas = pd.DataFrame(facturas)
        df_pagos = pd.DataFrame(pagos) if pagos else pd.DataFrame()
        
        return {
            'total_facturado': float(df_facturas['total'].sum()),
            'facturas_pendientes': int(len(df_facturas[df_facturas['estado'] == 'pendiente'])),
            'igv_recaudado': float(df_facturas['igv'].sum()),
            'cantidad_facturas': len(facturas),
            'comisiones_totales': float(df_pagos['comision'].sum() if not df_pagos.empty and 'comision' in df_pagos.columns else 0)
        }

