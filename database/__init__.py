"""
BasketStats Pro - Database Package
"""

from .connection import get_supabase_client, get_cached_supabase_client
from .models import (
    Team, Player, Game, PlayerStats,
    ExtractedPlayerData, ExtractedGameData
)
from .repositories import (
    teams_repository,
    players_repository,
    games_repository,
    player_stats_repository
)

__all__ = [
    # Connection
    "get_supabase_client",
    "get_cached_supabase_client",
    # Models
    "Team", "Player", "Game", "PlayerStats",
    "ExtractedPlayerData", "ExtractedGameData",
    # Repositories
    "teams_repository",
    "players_repository",
    "games_repository",
    "player_stats_repository"
]
