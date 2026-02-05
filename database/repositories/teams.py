"""
BasketStats Pro - Repositorio de Equipos
=========================================
Operaciones CRUD y consultas específicas para equipos.
"""

from typing import Optional
from .base import BaseRepository


class TeamsRepository(BaseRepository):
    """Repositorio para la tabla 'teams'."""
    
    def __init__(self):
        super().__init__("teams")
    
    def get_user_teams(self, user_id: str) -> list[dict]:
        """
        Obtiene todos los equipos de un usuario.
        
        Args:
            user_id: ID del usuario (UUID string)
        
        Returns:
            Lista de equipos del usuario
        """
        return self.get_all({"user_id": user_id})
    
    def get_my_teams(self, user_id: str) -> list[dict]:
        """
        Obtiene los equipos marcados como 'mi equipo' del usuario.
        
        Args:
            user_id: ID del usuario (UUID string)
        
        Returns:
            Lista de mis equipos
        """
        response = (
            self.table
            .select("*")
            .eq("user_id", user_id)
            .eq("is_my_team", True)
            .execute()
        )
        return response.data
    
    def get_opponent_teams(self, user_id: str) -> list[dict]:
        """
        Obtiene los equipos rivales (no 'mi equipo') del usuario.
        
        Args:
            user_id: ID del usuario (UUID string)
        
        Returns:
            Lista de equipos rivales
        """
        response = (
            self.table
            .select("*")
            .eq("user_id", user_id)
            .eq("is_my_team", False)
            .execute()
        )
        return response.data
    
    def find_by_name(self, user_id: str, name: str) -> Optional[dict]:
        """
        Busca un equipo por nombre exacto.
        
        Args:
            user_id: ID del usuario (UUID string)
            name: Nombre del equipo
        
        Returns:
            Equipo encontrado o None
        """
        response = (
            self.table
            .select("*")
            .eq("user_id", user_id)
            .ilike("name", name)
            .execute()
        )
        return response.data[0] if response.data else None
    
    def create_team(
        self, 
        user_id: str, 
        name: str, 
        is_my_team: bool = False
    ) -> dict:
        """
        Crea un nuevo equipo.
        
        Args:
            user_id: ID del usuario (UUID string)
            name: Nombre del equipo
            is_my_team: Si es el equipo del usuario
        
        Returns:
            Equipo creado
        """
        return self.create({
            "user_id": user_id,
            "name": name,
            "is_my_team": is_my_team
        })
    
    def get_or_create(
        self, 
        user_id: str, 
        name: str, 
        is_my_team: bool = False
    ) -> tuple[dict, bool]:
        """
        Obtiene un equipo por nombre o lo crea si no existe.
        
        Args:
            user_id: ID del usuario (UUID string)
            name: Nombre del equipo
            is_my_team: Si es el equipo del usuario
        
        Returns:
            Tupla (equipo, fue_creado)
        """
        existing = self.find_by_name(user_id, name)
        if existing:
            return existing, False
        
        new_team = self.create_team(user_id, name, is_my_team)
        return new_team, True


# Instancia global del repositorio
teams_repository = TeamsRepository()
