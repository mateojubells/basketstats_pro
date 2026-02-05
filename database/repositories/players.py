"""
BasketStats Pro - Repositorio de Jugadores
===========================================
Operaciones CRUD y consultas específicas para jugadores.
"""

from typing import Optional
from .base import BaseRepository


class PlayersRepository(BaseRepository):
    """Repositorio para la tabla 'players'."""
    
    def __init__(self):
        super().__init__("players")
    
    def get_team_players(self, team_id: int) -> list[dict]:
        """
        Obtiene todos los jugadores de un equipo.
        
        Args:
            team_id: ID del equipo
        
        Returns:
            Lista de jugadores del equipo
        """
        response = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .order("number")
            .execute()
        )
        return response.data
    
    def find_by_name(self, team_id: int, name: str) -> Optional[dict]:
        """
        Busca un jugador por nombre exacto en un equipo.
        
        Args:
            team_id: ID del equipo
            name: Nombre del jugador
        
        Returns:
            Jugador encontrado o None
        """
        response = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .ilike("name", name)
            .execute()
        )
        return response.data[0] if response.data else None
    
    def find_by_number(self, team_id: int, number: int) -> Optional[dict]:
        """
        Busca un jugador por número en un equipo.
        
        Args:
            team_id: ID del equipo
            number: Número del jugador
        
        Returns:
            Jugador encontrado o None
        """
        response = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .eq("number", number)
            .execute()
        )
        return response.data[0] if response.data else None
    
    def create_player(
        self, 
        team_id: int, 
        name: str, 
        number: Optional[int] = None
    ) -> dict:
        """
        Crea un nuevo jugador.
        
        Args:
            team_id: ID del equipo
            name: Nombre del jugador
            number: Número del jugador (opcional)
        
        Returns:
            Jugador creado
        """
        data = {
            "team_id": team_id,
            "name": name
        }
        if number is not None:
            data["number"] = number
        
        return self.create(data)
    
    def get_or_create(
        self, 
        team_id: int, 
        name: str, 
        number: Optional[int] = None
    ) -> tuple[dict, bool]:
        """
        Obtiene un jugador por nombre o lo crea si no existe.
        
        Args:
            team_id: ID del equipo
            name: Nombre del jugador
            number: Número del jugador
        
        Returns:
            Tupla (jugador, fue_creado)
        """
        existing = self.find_by_name(team_id, name)
        if existing:
            # Actualizar número si no lo tenía
            if number and not existing.get("number"):
                self.update(existing["id"], {"number": number})
                existing["number"] = number
            return existing, False
        
        new_player = self.create_player(team_id, name, number)
        return new_player, True
    
    def search_players(self, team_id: int, query: str) -> list[dict]:
        """
        Busca jugadores por nombre parcial.
        
        Args:
            team_id: ID del equipo
            query: Texto a buscar
        
        Returns:
            Lista de jugadores que coinciden
        """
        response = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .ilike("name", f"%{query}%")
            .execute()
        )
        return response.data
    
    def get_players_with_stats(self, team_id: int) -> list[dict]:
        """
        Obtiene jugadores con información resumida de sus estadísticas.
        
        Args:
            team_id: ID del equipo
        
        Returns:
            Lista de jugadores con conteo de partidos
        """
        # Primero obtenemos los jugadores
        players = self.get_team_players(team_id)
        
        # Luego contamos sus estadísticas
        for player in players:
            stats_count = (
                self.client.table("player_stats")
                .select("*", count="exact")
                .eq("player_id", player["id"])
                .execute()
            )
            player["games_played"] = stats_count.count or 0
        
        return players


# Instancia global del repositorio
players_repository = PlayersRepository()
