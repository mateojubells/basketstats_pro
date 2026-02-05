"""
BasketStats Pro - Configuración Central
========================================
Gestión centralizada de todas las configuraciones de la aplicación.
"""

import os
from typing import Literal
from pydantic import BaseModel
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class SupabaseConfig(BaseModel):
    """Configuración de Supabase."""
    url: str = os.getenv("SUPABASE_URL", "")
    key: str = os.getenv("SUPABASE_KEY", "")


class LLMConfig(BaseModel):
    """Configuración del proveedor LLM."""
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    google_model: str = os.getenv("GOOGLE_MODEL", "gemini-2.5-flash")


class AppConfig(BaseModel):
    """Configuración general de la aplicación."""
    default_user_id: str = os.getenv("DEFAULT_USER_ID", "00000000-0000-0000-0000-000000000001")
    debug_mode: bool = os.getenv("DEBUG_MODE", "false").lower() == "true"
    app_name: str = "BasketStats Pro"
    version: str = "2.0.0"


class Settings:
    """Configuración global de la aplicación."""
    
    def __init__(self):
        self.supabase = SupabaseConfig()
        self.llm = LLMConfig()
        self.app = AppConfig()
    
    def validate(self) -> tuple[bool, list[str]]:
        """Valida que todas las configuraciones necesarias estén presentes."""
        errors = []
        
        if not self.supabase.url:
            errors.append("SUPABASE_URL no está configurado")
        if not self.supabase.key:
            errors.append("SUPABASE_KEY no está configurado")
        
        if not self.llm.google_api_key:
            errors.append("GOOGLE_API_KEY no está configurado")
        
        return len(errors) == 0, errors


# Instancia global de configuración
settings = Settings()


# Constantes de la aplicación
STAT_COLUMNS = [
    "minutes", "points", "reb_off", "reb_def", "reb_total",
    "assists", "steals", "blocks", "turnovers", "fouls",
    "fg_made", "fg_att", "fg_pct", "fg3_made", "fg3_att", "fg3_pct",
    "ft_made", "ft_att", "ft_pct", "plus_minus", "efficiency"
]

STAT_DISPLAY_NAMES = {
    "minutes": "MIN",
    "points": "PTS",
    "reb_off": "OREB",
    "reb_def": "DREB",
    "reb_total": "REB",
    "assists": "AST",
    "steals": "STL",
    "blocks": "BLK",
    "turnovers": "TO",
    "fouls": "PF",
    "fg_made": "FGM",
    "fg_att": "FGA",
    "fg_pct": "FG%",
    "fg3_made": "3PM",
    "fg3_att": "3PA",
    "fg3_pct": "3P%",
    "ft_made": "FTM",
    "ft_att": "FTA",
    "ft_pct": "FT%",
    "plus_minus": "+/-",
    "efficiency": "EFF"
}
