"""
BasketStats Pro - Aplicación Principal
=======================================
Punto de entrada de la aplicación SaaS de análisis de baloncesto.

Para ejecutar:
    streamlit run app.py

Autor: BasketStats Pro Team
Versión: 2.0.0
"""

import streamlit as st
import sys
from pathlib import Path

# Agregar el directorio raíz al path para imports
ROOT_DIR = Path(__file__).parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import settings
from auth import get_current_user, is_authenticated
from ui.components.sidebar import render_sidebar, get_current_page
from ui.pages import (
    render_home_page,
    render_teams_page,
    render_upload_page,
    render_staging_page,
    render_game_view_page,
    render_season_view_page
)
from ui.pages.auth import render_auth_page, render_user_menu


def configure_page():
    """
    Configura la página de Streamlit.
    """
    st.set_page_config(
        page_title=settings.app.app_name,
        page_icon="🏀",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "Get Help": "https://github.com/basketstats-pro/help",
            "Report a bug": "https://github.com/basketstats-pro/issues",
            "About": f"""
            ## {settings.app.app_name}
            
            Versión: {settings.app.version}
            
            Plataforma SaaS para análisis de estadísticas de baloncesto.
            """
        }
    )


def apply_custom_styles():
    """
    Aplica estilos CSS personalizados.
    """
    st.markdown("""
    <style>
        /* Estilos generales */
        .stApp {
            max-width: 100%;
        }
        
        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #1a1a2e;
        }
        
        [data-testid="stSidebar"] .stMarkdown {
            color: white;
        }
        
        /* Métricas */
        [data-testid="stMetric"] {
            background-color: #262730;
            padding: 15px;
            border-radius: 10px;
        }
        
        /* Botones primarios */
        .stButton > button[kind="primary"] {
            background-color: #4ECDC4;
            border-color: #4ECDC4;
        }
        
        .stButton > button[kind="primary"]:hover {
            background-color: #3dbdb5;
            border-color: #3dbdb5;
        }
        
        /* Tablas */
        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
        }
        
        /* Expanders */
        .streamlit-expanderHeader {
            font-weight: 600;
        }
        
        /* Divisores */
        hr {
            margin: 1.5rem 0;
        }
        
        /* Alertas personalizadas */
        .success-box {
            background-color: #d4edda;
            border-color: #c3e6cb;
            color: #155724;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        }
        
        .warning-box {
            background-color: #fff3cd;
            border-color: #ffeeba;
            color: #856404;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        }
        
        /* Ocultar elementos de Streamlit innecesarios */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)


def initialize_session_state():
    """
    Inicializa el estado de la sesión con valores por defecto.
    """
    defaults = {
        "current_page": "home",
        "user_id": None,  # Ahora se establece desde auth
        "active_team_id": None,  # Equipo seleccionado globalmente
        "active_team_name": None,
        "staging_data": None,
        "auth_user": None,  # Usuario autenticado
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def route_to_page(user=None):
    """
    Enruta a la página correspondiente según el estado actual.
    
    Args:
        user: Usuario autenticado (opcional, se obtiene de session si no se pasa)
    """
    current_page = get_current_page()
    
    # Mapeo de páginas a funciones de renderizado
    page_routes = {
        "home": render_home_page,
        "teams": render_teams_page,
        "upload": render_upload_page,
        "staging": render_staging_page,
        "game_view": render_game_view_page,
        "season_view": render_season_view_page,
    }
    
    # Obtener la función de renderizado
    render_function = page_routes.get(current_page, render_home_page)
    
    # Renderizar la página
    try:
        render_function()
    except Exception as e:
        st.error(f"Error al cargar la página: {e}")
        
        if settings.app.debug_mode:
            st.exception(e)
        
        # Botón para volver al inicio
        if st.button("🏠 Volver al Inicio"):
            st.session_state.current_page = "home"
            st.rerun()


def main():
    """
    Función principal de la aplicación.
    """
    # Inicializar estado (antes de configurar página)
    initialize_session_state()
    
    # Verificar autenticación
    user = get_current_user()
    
    if not user:
        # Mostrar página de login (tiene su propia configuración)
        render_auth_page()
        return
    
    # Usuario autenticado - mostrar app principal
    # Configurar página
    configure_page()
    
    # Aplicar estilos
    apply_custom_styles()
    
    # Renderizar sidebar
    render_sidebar()
    
    # Enrutar a la página correspondiente
    route_to_page()


if __name__ == "__main__":
    main()
