"""
BasketStats Pro - Utilidades
=============================
Funciones auxiliares y helpers de la aplicación.
"""

from datetime import date, datetime
from typing import Optional, Any
import pandas as pd


def parse_date(date_str: Optional[str]) -> Optional[date]:
    """
    Parsea una fecha desde string a objeto date.
    
    Args:
        date_str: Fecha en formato string
    
    Returns:
        Objeto date o None
    """
    if not date_str:
        return None
    
    # Formatos comunes
    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%Y",
        "%d.%m.%Y",
        "%Y/%m/%d"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    return None


def safe_int(value: Any) -> Optional[int]:
    """
    Convierte un valor a int de forma segura.
    
    Args:
        value: Valor a convertir
    
    Returns:
        Int o None
    """
    if value is None or value == "" or value == "-":
        return None
    
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def safe_float(value: Any) -> Optional[float]:
    """
    Convierte un valor a float de forma segura.
    
    Args:
        value: Valor a convertir
    
    Returns:
        Float o None
    """
    if value is None or value == "" or value == "-":
        return None
    
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def calculate_efficiency(stats: dict) -> float:
    """
    Calcula la eficiencia/valoración de un jugador.
    Fórmula: (PTS + REB + AST + STL + BLK) - (TO + Missed FG + Missed FT)
    
    Args:
        stats: Diccionario con estadísticas
    
    Returns:
        Valor de eficiencia
    """
    positive = (
        (stats.get("points") or 0) +
        (stats.get("reb_total") or 0) +
        (stats.get("assists") or 0) +
        (stats.get("steals") or 0) +
        (stats.get("blocks") or 0)
    )
    
    fg_missed = (stats.get("fg_att") or 0) - (stats.get("fg_made") or 0)
    ft_missed = (stats.get("ft_att") or 0) - (stats.get("ft_made") or 0)
    
    negative = (
        (stats.get("turnovers") or 0) +
        fg_missed +
        ft_missed
    )
    
    return positive - negative


def format_percentage(value: Optional[float], decimals: int = 1) -> str:
    """
    Formatea un porcentaje para display.
    
    Args:
        value: Valor del porcentaje
        decimals: Decimales a mostrar
    
    Returns:
        String formateado
    """
    if value is None:
        return "-"
    return f"{value:.{decimals}f}%"


def format_stat(value: Any, is_percentage: bool = False) -> str:
    """
    Formatea una estadística para display.
    
    Args:
        value: Valor de la estadística
        is_percentage: Si es un porcentaje
    
    Returns:
        String formateado
    """
    if value is None:
        return "-"
    
    if is_percentage:
        return format_percentage(value)
    
    if isinstance(value, float):
        return f"{value:.1f}"
    
    return str(value)


def determine_outcome(team_score: int, opponent_score: int) -> str:
    """
    Determina el resultado del partido (W/L).
    
    Args:
        team_score: Puntos del equipo
        opponent_score: Puntos del rival
    
    Returns:
        "W" para victoria, "L" para derrota
    """
    if team_score > opponent_score:
        return "W"
    elif team_score < opponent_score:
        return "L"
    else:
        return "T"  # Empate (raro en baloncesto)


def format_result(team_score: int, opponent_score: int) -> str:
    """
    Formatea el resultado del partido.
    
    Args:
        team_score: Puntos del equipo
        opponent_score: Puntos del rival
    
    Returns:
        String con formato "XX-YY"
    """
    return f"{team_score}-{opponent_score}"


def stats_dict_to_row(stats: dict, stat_columns: list[str]) -> dict:
    """
    Convierte un diccionario de stats a una fila para DataFrame.
    
    Args:
        stats: Diccionario con estadísticas
        stat_columns: Lista de columnas requeridas
    
    Returns:
        Diccionario con todas las columnas
    """
    row = {}
    for col in stat_columns:
        row[col] = stats.get(col)
    return row


def dataframe_to_stats_list(df: pd.DataFrame) -> list[dict]:
    """
    Convierte un DataFrame a lista de diccionarios de estadísticas.
    
    Args:
        df: DataFrame con estadísticas
    
    Returns:
        Lista de diccionarios
    """
    # Reemplazar NaN por None
    df = df.where(pd.notnull(df), None)
    return df.to_dict("records")


def clean_stats_dict(stats: dict) -> dict:
    """
    Limpia un diccionario de estadísticas (convierte tipos, elimina vacíos).
    Mapea los nombres de columnas al schema de la BD Supabase v2.0.
    
    Args:
        stats: Diccionario con estadísticas (puede tener nombres cortos del LLM)
    
    Returns:
        Diccionario limpio con nombres correctos de BD
    """
    # Mapa de nombres cortos/alternativos a nombres largos de BD
    field_mapping = {
        # Rebotes
        "reb_off": "rebounds_offensive",
        "reb_def": "rebounds_defensive",
        "reb_total": "rebounds_total",
        "o_reb": "rebounds_offensive",
        "d_reb": "rebounds_defensive",
        "tot_reb": "rebounds_total",
        # Tiros de campo
        "fg_att": "fg_attempted",
        "fga": "fg_attempted",
        "fgm": "fg_made",
        # Triples
        "fg3_made": "t3_made",
        "fg3_att": "t3_attempted",
        "3pm": "t3_made",
        "3pa": "t3_attempted",
        "three_made": "t3_made",
        "three_att": "t3_attempted",
        # Dobles (tiros de 2)
        "fg2_made": "t2_made",
        "fg2_att": "t2_attempted",
        "2pm": "t2_made",
        "2pa": "t2_attempted",
        "two_made": "t2_made",
        "two_att": "t2_attempted",
        # Tiros libres
        "ft_att": "ft_attempted",
        "fta": "ft_attempted",
        "ftm": "ft_made",
        # Otros
        "blocks": "blocks_made",
        "blk": "blocks_made",
        "fouls": "fouls_committed",
        "pf": "fouls_committed",
        "stl": "steals",
        "ast": "assists",
        "to": "turnovers",
        "pts": "points",
        "min": "minutes",
        # Porcentajes (del LLM)
        "fg_pct": "t2_percentage",  # Si viene como porcentaje de campo general
        "3pt_pct": "t3_percentage",
        "ft_pct": "ft_percentage",
        "t2_pct": "t2_percentage",
        "t3_pct": "t3_percentage",
        # Valoración
        "val": "valuation",
        "eff": "efficiency",
    }
    
    int_fields = [
        "minutes", "points", "rebounds_offensive", "rebounds_defensive", "rebounds_total",
        "assists", "steals", "blocks_made", "blocks_received", "turnovers", 
        "fouls_committed", "fouls_drawn",
        "fg_made", "fg_attempted", "t3_made", "t3_attempted", 
        "t2_made", "t2_attempted", "ft_made", "ft_attempted",
        "plus_minus", "efficiency", "valuation"
    ]
    
    float_fields = [
        "t2_percentage", "t3_percentage", "ft_percentage"
    ]
    
    cleaned = {}
    
    for key, value in stats.items():
        # Normalizar key a lowercase y remover espacios
        lower_key = str(key).lower().strip()
        
        # Mapear nombres cortos a largos
        db_key = field_mapping.get(lower_key, lower_key)
        
        # Saltar valores None, strings vacíos o guiones
        if value is None or value == "" or value == "-":
            continue
        
        # Convertir a string para procesamiento
        str_value = str(value).strip()
        
        # Si es un porcentaje como "25.0%" o "62.5%", remover el %
        if isinstance(value, str) and "%" in str_value:
            str_value = str_value.replace("%", "").strip()
        
        # Procesamiento por tipo de campo
        if db_key in int_fields:
            int_val = safe_int(str_value)
            if int_val is not None:
                cleaned[db_key] = int_val
        elif db_key in float_fields:
            float_val = safe_float(str_value)
            if float_val is not None:
                cleaned[db_key] = float_val
        else:
            # Mantener el valor como-está para otros campos
            if str_value:
                cleaned[db_key] = str_value
    
    return cleaned


def get_color_for_percentage(value: float, thresholds: tuple = (40, 50)) -> str:
    """
    Obtiene un color basado en el valor del porcentaje.
    
    Args:
        value: Valor del porcentaje
        thresholds: Tupla (bajo, alto)
    
    Returns:
        Color en formato hex
    """
    low, high = thresholds
    
    if value < low:
        return "#FF6B6B"  # Rojo
    elif value < high:
        return "#FFE66D"  # Amarillo
    else:
        return "#4ECDC4"  # Verde
