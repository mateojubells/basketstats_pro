"""
BasketStats Pro - Repositorio Base
===================================
Clase base para todos los repositorios con operaciones CRUD genéricas.
"""

from typing import TypeVar, Generic, Optional, Any
from supabase import Client
from database.connection import get_cached_supabase_client

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """
    Repositorio base con operaciones CRUD genéricas.
    Implementa el patrón Repository para abstracción de la capa de datos.
    """
    
    def __init__(self, table_name: str):
        self.table_name = table_name
        self._client: Optional[Client] = None
    
    @property
    def client(self) -> Client:
        """Obtiene el cliente de Supabase (lazy loading)."""
        if self._client is None:
            self._client = get_cached_supabase_client()
        return self._client
    
    @property
    def table(self):
        """Acceso directo a la tabla."""
        return self.client.table(self.table_name)
    
    def get_all(self, filters: Optional[dict] = None) -> list[dict]:
        """
        Obtiene todos los registros, opcionalmente filtrados.
        
        Args:
            filters: Diccionario de filtros {columna: valor}
        
        Returns:
            Lista de registros
        """
        query = self.table.select("*")
        
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        response = query.execute()
        return response.data
    
    def get_by_id(self, record_id: int) -> Optional[dict]:
        """
        Obtiene un registro por su ID.
        
        Args:
            record_id: ID del registro
        
        Returns:
            Registro o None si no existe
        """
        response = self.table.select("*").eq("id", record_id).execute()
        return response.data[0] if response.data else None
    
    def create(self, data: dict) -> dict:
        """
        Crea un nuevo registro.
        
        Args:
            data: Datos del registro (sin ID)
        
        Returns:
            Registro creado con ID
        """
        # Eliminar ID si viene None
        if "id" in data and data["id"] is None:
            del data["id"]
        
        response = self.table.insert(data).execute()
        return response.data[0] if response.data else {}
    
    def update(self, record_id: int, data: dict) -> dict:
        """
        Actualiza un registro existente.
        
        Args:
            record_id: ID del registro
            data: Datos a actualizar
        
        Returns:
            Registro actualizado
        """
        # Eliminar campos que no deben actualizarse
        update_data = {k: v for k, v in data.items() if k != "id"}
        
        response = self.table.update(update_data).eq("id", record_id).execute()
        return response.data[0] if response.data else {}
    
    def delete(self, record_id: int) -> bool:
        """
        Elimina un registro.
        
        Args:
            record_id: ID del registro
        
        Returns:
            True si se eliminó correctamente
        """
        response = self.table.delete().eq("id", record_id).execute()
        return len(response.data) > 0
    
    def upsert(self, data: dict, on_conflict: str = "id") -> dict:
        """
        Inserta o actualiza un registro.
        
        Args:
            data: Datos del registro
            on_conflict: Columna para detectar conflicto
        
        Returns:
            Registro creado/actualizado
        """
        response = self.table.upsert(data, on_conflict=on_conflict).execute()
        return response.data[0] if response.data else {}
    
    def count(self, filters: Optional[dict] = None) -> int:
        """
        Cuenta registros con filtros opcionales.
        
        Args:
            filters: Diccionario de filtros
        
        Returns:
            Número de registros
        """
        query = self.table.select("*", count="exact")
        
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        response = query.execute()
        return response.count or 0
