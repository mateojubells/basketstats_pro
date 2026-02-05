"""
BasketStats Pro - Repositorio de Estadísticas de Jugadores
===========================================================
Operaciones CRUD y análisis de estadísticas.
"""

from typing import Optional
import pandas as pd
from .base import BaseRepository


class PlayerStatsRepository(BaseRepository):
    """Repositorio para la tabla 'player_stats'."""
    
    def __init__(self):
        super().__init__("player_stats")
    
    def get_game_stats(self, game_id: int) -> list[dict]:
        """
        Obtiene todas las estadísticas de un partido.
        
        Args:
            game_id: ID del partido
        
        Returns:
            Lista de estadísticas de jugadores
        """
        response = (
            self.table
            .select("*, player:players(*)")
            .eq("game_id", game_id)
            .execute()
        )
        return response.data
    
    def get_game_stats_by_team(
        self, 
        game_id: int, 
        team_id: int
    ) -> list[dict]:
        """
        Obtiene estadísticas de un partido filtradas por equipo.
        
        Args:
            game_id: ID del partido
            team_id: ID del equipo
        
        Returns:
            Lista de estadísticas del equipo en ese partido
        """
        response = (
            self.table
            .select("*, player:players!inner(*)")
            .eq("game_id", game_id)
            .eq("player.team_id", team_id)
            .execute()
        )
        return response.data
    
    def get_player_stats(self, player_id: int) -> list[dict]:
        """
        Obtiene todas las estadísticas de un jugador.
        
        Args:
            player_id: ID del jugador
        
        Returns:
            Lista de estadísticas del jugador (ordenadas por fecha descendente)
        """
        response = (
            self.table
            .select("*, game:games(*)")
            .eq("player_id", player_id)
            .execute()
        )
        
        # Ordenar en Python porque Supabase no soporta order en relaciones
        data = response.data
        if data:
            data.sort(
                key=lambda x: x.get("game", {}).get("game_date", "1900-01-01"),
                reverse=True
            )
        
        return data
    
    def get_team_season_stats(self, team_id: int) -> pd.DataFrame:
        """
        Obtiene estadísticas acumuladas de todos los jugadores de un equipo.
        
        Args:
            team_id: ID del equipo
        
        Returns:
            DataFrame con estadísticas agregadas por jugador
        """
        # Obtener estadísticas con información del jugador y partido
        response = (
            self.table
            .select("*, player:players!inner(*), game:games!inner(*)")
            .eq("player.team_id", team_id)
            .execute()
        )
        
        if not response.data:
            return pd.DataFrame()
        
        df = pd.DataFrame(response.data)
        
        # Extraer nombre del jugador
        df["player_name"] = df["player"].apply(lambda x: x["name"] if x else "")
        df["player_number"] = df["player"].apply(lambda x: x.get("number", "") if x else "")
        
        # Columnas numéricas para agregación (nombres de BD)
        numeric_cols = [
            "minutes", "points", "rebounds_offensive", "rebounds_defensive", "rebounds_total",
            "assists", "steals", "blocks_made", "turnovers", "fouls_committed",
            "fg_made", "fg_attempted", "t3_made", "t3_attempted", "ft_made", "ft_attempted"
        ]
        
        # Agrupar por jugador
        agg_dict = {col: "sum" for col in numeric_cols if col in df.columns}
        agg_dict["game_id"] = "count"  # Contar partidos
        
        grouped = df.groupby(["player_id", "player_name", "player_number"]).agg(agg_dict).reset_index()
        grouped = grouped.rename(columns={"game_id": "games_played"})
        
        # Calcular promedios
        for col in numeric_cols:
            if col in grouped.columns:
                grouped[f"{col}_avg"] = grouped[col] / grouped["games_played"]
        
        # Calcular porcentajes de tiro
        if "fg_made" in grouped.columns and "fg_attempted" in grouped.columns:
            grouped["fg_pct"] = (grouped["fg_made"] / grouped["fg_attempted"] * 100).fillna(0)
        if "t3_made" in grouped.columns and "t3_attempted" in grouped.columns:
            grouped["t3_pct"] = (grouped["t3_made"] / grouped["t3_attempted"] * 100).fillna(0)
        if "ft_made" in grouped.columns and "ft_attempted" in grouped.columns:
            grouped["ft_pct"] = (grouped["ft_made"] / grouped["ft_attempted"] * 100).fillna(0)
        
        return grouped
    
    def create_player_stats(
        self,
        game_id: int,
        player_id: int,
        stats: dict,
        is_starter: bool = False
    ) -> dict:
        """
        Crea estadísticas para un jugador en un partido.
        
        Args:
            game_id: ID del partido
            player_id: ID del jugador
            stats: Diccionario con estadísticas
            is_starter: Si es titular
        
        Returns:
            Estadísticas creadas
        """
        data = {
            "game_id": game_id,
            "player_id": player_id,
            "is_starter": is_starter,
            **stats
        }
        
        # Limpiar valores None
        data = {k: v for k, v in data.items() if v is not None}
        
        return self.create(data)
    
    def check_existing_stats(self, game_id: int, player_id: int) -> Optional[dict]:
        """
        Verifica si ya existen estadísticas para un jugador en un partido.
        
        Args:
            game_id: ID del partido
            player_id: ID del jugador
        
        Returns:
            Estadísticas existentes o None
        """
        response = (
            self.table
            .select("*")
            .eq("game_id", game_id)
            .eq("player_id", player_id)
            .execute()
        )
        return response.data[0] if response.data else None
    
    def get_team_leaders(
        self, 
        team_id: int, 
        stat: str = "points",
        limit: int = 5
    ) -> list[dict]:
        """
        Obtiene los líderes del equipo en una estadística.
        
        Args:
            team_id: ID del equipo
            stat: Estadística a ordenar
            limit: Número de líderes a retornar
        
        Returns:
            Lista de líderes
        """
        df = self.get_team_season_stats(team_id)
        
        if df.empty or stat not in df.columns:
            return []
        
        # Ordenar y tomar los top
        leaders = df.nlargest(limit, stat)[["player_name", "player_number", stat, "games_played"]]
        return leaders.to_dict("records")
    
    def get_game_totals(self, game_id: int, team_id: int) -> dict:
        """
        Obtiene los totales del equipo en un partido.
        Usa nombres de columnas según schema BD Supabase v2.0
        
        Args:
            game_id: ID del partido
            team_id: ID del equipo
        
        Returns:
            Dict con totales
        """
        stats = self.get_game_stats_by_team(game_id, team_id)
        
        if not stats:
            return {}
        
        df = pd.DataFrame(stats)
        
        # Nombres correctos según schema BD v2.0
        numeric_cols = [
            "points", "rebounds_total", "rebounds_offensive", "rebounds_defensive",
            "assists", "steals", "blocks_made", "blocks_received",
            "turnovers", "fouls_committed", "fouls_drawn",
            "fg_made", "fg_attempted", "t3_made", "t3_attempted",
            "t2_made", "t2_attempted", "ft_made", "ft_attempted"
        ]
        
        totals = {}
        for col in numeric_cols:
            if col in df.columns:
                totals[col] = df[col].fillna(0).sum()
        
        # Calcular porcentajes (con nombres legacy para compatibilidad)
        if totals.get("fg_attempted", 0) > 0:
            totals["fg_pct"] = totals["fg_made"] / totals["fg_attempted"] * 100
        if totals.get("t3_attempted", 0) > 0:
            totals["t3_pct"] = totals["t3_made"] / totals["t3_attempted"] * 100
            totals["fg3_pct"] = totals["t3_pct"]  # Alias legacy
        if totals.get("t2_attempted", 0) > 0:
            totals["t2_pct"] = totals["t2_made"] / totals["t2_attempted"] * 100
        if totals.get("ft_attempted", 0) > 0:
            totals["ft_pct"] = totals["ft_made"] / totals["ft_attempted"] * 100
        
        # Alias legacy para compatibilidad
        totals["reb_total"] = totals.get("rebounds_total", 0)
        
        return totals


# Instancia global del repositorio
player_stats_repository = PlayerStatsRepository()
