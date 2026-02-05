"""
BasketStats Pro - Gestión de Sesión
====================================
Helpers para manejo de sesión en Streamlit.
"""

import streamlit as st
from typing import Optional
from .service import auth_service, User


def get_current_user() -> Optional[User]:
    """
    Obtiene el usuario actualmente autenticado.
    
    Primero verifica el session_state, luego la sesión de Supabase.
    
    Returns:
        User si hay sesión, None si no
    """
    # Verificar si hay usuario en session_state
    if "auth_user" in st.session_state and st.session_state.auth_user:
        return st.session_state.auth_user
    
    # Intentar obtener de Supabase
    user = auth_service.get_session()
    
    if user:
        st.session_state.auth_user = user
        st.session_state.user_id = user.id
        return user
    
    return None


def is_authenticated() -> bool:
    """
    Verifica si hay un usuario autenticado.
    
    Returns:
        True si hay sesión activa
    """
    return get_current_user() is not None


def require_auth() -> Optional[User]:
    """
    Requiere autenticación para continuar.
    Si no hay usuario, muestra mensaje y retorna None.
    
    Returns:
        User si autenticado, None si no (la página debe manejar esto)
    """
    user = get_current_user()
    
    if not user:
        return None
    
    return user


def logout():
    """
    Cierra la sesión del usuario actual.
    Limpia session_state y sesión de Supabase.
    """
    # Cerrar sesión en Supabase
    auth_service.sign_out()
    
    # Limpiar session_state
    keys_to_clear = [
        "auth_user",
        "user_id",
        "current_team_id",
        "current_team_name",
        "staging_data",
        "active_team_id"
    ]
    
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    
    # Forzar recarga
    st.rerun()


def set_user(user: User):
    """
    Establece el usuario en la sesión.
    
    Args:
        user: Usuario autenticado
    """
    st.session_state.auth_user = user
    st.session_state.user_id = user.id


def get_user_id() -> Optional[str]:
    """
    Obtiene el ID del usuario actual.
    
    Returns:
        UUID del usuario como string, o None
    """
    user = get_current_user()
    return user.id if user else None
