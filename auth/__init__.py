"""
BasketStats Pro - Módulo de Autenticación
==========================================
Sistema de autenticación con Supabase Auth.
"""

from .service import AuthService, auth_service
from .session import (
    get_current_user,
    is_authenticated,
    require_auth,
    logout
)

__all__ = [
    "AuthService",
    "auth_service",
    "get_current_user",
    "is_authenticated",
    "require_auth",
    "logout"
]
