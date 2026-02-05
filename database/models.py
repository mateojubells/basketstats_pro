"""
BasketStats Pro - Modelos de Datos
==================================
Definición de modelos Pydantic para la aplicación.
Sincronizado con el esquema de Supabase v2.0
"""

from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel, Field


class Team(BaseModel):
    """Modelo de equipo."""
    id: Optional[int] = None
    user_id: str
    name: str
    is_my_team: bool = False


class Player(BaseModel):
    """Modelo de jugador."""
    id: Optional[int] = None
    team_id: int
    name: str
    number: Optional[int] = None


class Game(BaseModel):
    """
    Modelo de partido.
    Columnas según esquema Supabase:
    - result_score: "85-78" (antes era 'result')
    - outcome: "W" o "L"
    - location: "home" o "away"
    """
    id: Optional[int] = None
    user_id: str
    team_id: int
    opponent_team_id: Optional[int] = None
    game_date: date
    location: Optional[str] = None  # "home" o "away"
    result_score: Optional[str] = None  # Ej: "85-78" (nombre columna BD)
    outcome: Optional[str] = None  # "W" o "L"
    # Campos adicionales v2.0
    league: Optional[str] = None
    match_number: Optional[int] = None
    stadium: Optional[str] = None
    attendance: Optional[int] = None
    referees: Optional[str] = None
    times_tied: Optional[int] = None
    lead_changes: Optional[int] = None
    created_at: Optional[datetime] = None


class PlayerStats(BaseModel):
    """
    Modelo de estadísticas de jugador.
    Columnas según esquema Supabase (nombres exactos):
    - rebounds_offensive (antes reb_off)
    - rebounds_defensive (antes reb_def)
    - fg_attempted (antes fg_att)
    - t3_made (antes fg3_made)
    - blocks_made (antes blocks)
    - fouls_committed (antes fouls)
    - t2_percentage, t3_percentage, ft_percentage, valuation son nuevos
    """
    id: Optional[int] = None
    game_id: int
    player_id: int
    is_starter: bool = False
    minutes: Optional[str] = None  # "32:45" o "32"
    points: Optional[int] = None
    # Tiros de campo totales
    fg_made: Optional[int] = None
    fg_attempted: Optional[int] = None
    # Tiros de 3
    t3_made: Optional[int] = None
    t3_attempted: Optional[int] = None
    # Tiros de 2
    t2_made: Optional[int] = None
    t2_attempted: Optional[int] = None
    # Tiros libres
    ft_made: Optional[int] = None
    ft_attempted: Optional[int] = None
    # Porcentajes (calculados)
    t2_percentage: Optional[float] = None
    t3_percentage: Optional[float] = None
    ft_percentage: Optional[float] = None
    # Otras estadísticas
    assists: Optional[int] = None
    rebounds_offensive: Optional[int] = None
    rebounds_defensive: Optional[int] = None
    rebounds_total: Optional[int] = None
    steals: Optional[int] = None
    blocks_made: Optional[int] = None
    blocks_received: Optional[int] = None
    turnovers: Optional[int] = None
    fouls_committed: Optional[int] = None
    fouls_drawn: Optional[int] = None
    plus_minus: Optional[int] = None
    efficiency: Optional[int] = None
    valuation: Optional[int] = None  # Valoración (similar a efficiency en algunas ligas)


class TeamGameStats(BaseModel):
    """
    Modelo de estadísticas de equipo por partido.
    Tabla nueva en v2.0 para datos por cuarto y avanzados.
    """
    id: Optional[int] = None
    game_id: int
    team_id: int
    # Puntos por cuarto
    q1_score: Optional[int] = None
    q2_score: Optional[int] = None
    q3_score: Optional[int] = None
    q4_score: Optional[int] = None
    ot_score: Optional[int] = None
    # Estadísticas avanzadas de equipo
    max_lead: Optional[int] = None
    best_scoring_run: Optional[int] = None
    points_off_turnovers: Optional[int] = None
    points_in_paint: Optional[int] = None
    second_chance_points: Optional[int] = None
    fast_break_points: Optional[int] = None
    bench_points: Optional[int] = None


class ExtractedPlayerData(BaseModel):
    """Modelo para datos extraídos del PDF/CSV (antes de matching)."""
    raw_name: str
    is_starter: bool = False
    number: Optional[int] = None
    stats: dict = Field(default_factory=dict)
    matched_player_id: Optional[int] = None
    matched_player_name: Optional[str] = None
    match_confidence: float = 0.0
    action: str = "match"  # "match", "create_new", "skip"


class ExtractedGameData(BaseModel):
    """Modelo para datos de partido extraídos."""
    team_name: str
    opponent_name: Optional[str] = None
    game_date: Optional[date] = None
    team_score: Optional[int] = None
    opponent_score: Optional[int] = None
    players: list[ExtractedPlayerData] = Field(default_factory=list)
    opponent_players: list[ExtractedPlayerData] = Field(default_factory=list)
