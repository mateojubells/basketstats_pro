"""
BasketStats Pro - Conexión a Supabase
=====================================
Gestión de la conexión a la base de datos Supabase.
"""

from supabase import create_client, Client
from config.settings import settings
import streamlit as st


def get_supabase_client() -> Client:
    """
    Obtiene el cliente de Supabase.
    Usa caché de Streamlit para reutilizar la conexión.
    """
    # Validar configuración
    if not settings.supabase.url or not settings.supabase.key:
        raise ValueError("Supabase no está configurado. Revisa las variables de entorno.")
    
    return create_client(settings.supabase.url, settings.supabase.key)


@st.cache_resource
def get_cached_supabase_client() -> Client:
    """
    Obtiene el cliente de Supabase con caché de Streamlit.
    Ideal para uso en la aplicación principal.
    """
    return get_supabase_client()
