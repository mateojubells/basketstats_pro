"""
BasketStats Pro - Repositorio de Partidos
==========================================
Operaciones CRUD y consultas específicas para partidos.
"""

from typing import Optional
from datetime import date
from .base import BaseRepository


class GamesRepository(BaseRepository):
    """Repositorio para la tabla 'games'."""
    
    def __init__(self):
        super().__init__("games")
    
    def get_user_games(self, user_id: str) -> list[dict]:
        """
        Obtiene todos los partidos de un usuario.
        
        Args:
            user_id: ID del usuario (UUID string)
        
        Returns:
            Lista de partidos ordenados por fecha
        """
        response = (
            self.table
            .select("*")
            .eq("user_id", user_id)
            .order("game_date", desc=True)
            .execute()
        )
        return response.data
    
    def get_team_games(self, team_id: int) -> list[dict]:
        """
        Obtiene todos los partidos de un equipo.
        
        Args:
            team_id: ID del equipo
        
        Returns:
            Lista de partidos del equipo
        """
        response = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .order("game_date", desc=True)
            .execute()
        )
        return response.data
    
    def get_game_with_teams(self, game_id: int) -> Optional[dict]:
        """
        Obtiene un partido con información de los equipos.
        
        Args:
            game_id: ID del partido
        
        Returns:
            Partido con datos de equipos o None
        """
        response = (
            self.table
            .select("*, team:teams!games_team_id_fkey(*), opponent:teams!games_opponent_team_id_fkey(*)")
            .eq("id", game_id)
            .execute()
        )
        return response.data[0] if response.data else None
    
    def find_duplicate(
        self, 
        team_id: int, 
        opponent_team_id: Optional[int], 
        game_date: date
    ) -> Optional[dict]:
        """
        Busca un partido potencialmente duplicado.
        
        Args:
            team_id: ID del equipo
            opponent_team_id: ID del equipo rival
            game_date: Fecha del partido
        
        Returns:
            Partido duplicado o None
        """
        query = (
            self.table
            .select("*")
            .eq("team_id", team_id)
            .eq("game_date", game_date.isoformat())
        )
        
        if opponent_team_id:
            query = query.eq("opponent_team_id", opponent_team_id)
        
        response = query.execute()
        return response.data[0] if response.data else None
    
    def create_game(
        self,
        user_id: str,
        team_id: int,
        game_date: date,
        opponent_team_id: Optional[int] = None,
        result_score: Optional[str] = None,
        outcome: Optional[str] = None
    ) -> dict:
        """
        Crea un nuevo partido.
        
        Args:
            user_id: ID del usuario (UUID string)
            team_id: ID del equipo
            game_date: Fecha del partido
            opponent_team_id: ID del rival (opcional)
            result_score: Resultado ej: "85-78"
            outcome: "W" o "L"
        
        Returns:
            Partido creado
        """
        data = {
            "user_id": user_id,
            "team_id": team_id,
            "game_date": game_date.isoformat()
        }
        
        if opponent_team_id:
            data["opponent_team_id"] = opponent_team_id
        if result_score:
            data["result_score"] = result_score
        if outcome:
            data["outcome"] = outcome
        
        return self.create(data)
    
    def get_season_games(
        self, 
        team_id: int, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> list[dict]:
        """
        Obtiene partidos de una temporada (rango de fechas).
        
        Args:
            team_id: ID del equipo
            start_date: Fecha inicial
            end_date: Fecha final
        
        Returns:
            Lista de partidos en el rango
        """
        query = (
            self.table
            .select("*")
            .eq("team_id", team_id)
        )
        
        if start_date:
            query = query.gte("game_date", start_date.isoformat())
        if end_date:
            query = query.lte("game_date", end_date.isoformat())
        
        response = query.order("game_date").execute()
        return response.data
    
    def get_record(self, team_id: int) -> dict:
        """
        Obtiene el récord de victorias/derrotas de un equipo.
        
        Args:
            team_id: ID del equipo
        
        Returns:
            Dict con wins, losses, total
        """
        games = self.get_team_games(team_id)
        
        wins = sum(1 for g in games if g.get("outcome") == "W")
        losses = sum(1 for g in games if g.get("outcome") == "L")
        
        return {
            "wins": wins,
            "losses": losses,
            "total": len(games),
            "win_pct": wins / len(games) if games else 0
        }


# Instancia global del repositorio
games_repository = GamesRepository()
