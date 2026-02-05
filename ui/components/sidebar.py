"""
BasketStats Pro - Componente Sidebar
=====================================
Barra lateral con navegación, selector de equipo global y menú de usuario.
"""

import streamlit as st
from config.settings import settings
from database import teams_repository
from auth import get_current_user, logout


def render_user_header():
    """
    Renderiza el header con información del usuario autenticado.
    """
    user = get_current_user()
    
    if user:
        # Mostrar email del usuario y botón de logout
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"👤 **{user.email}**")
        
        with col2:
            if st.button("🚪", key="logout_btn", help="Cerrar sesión"):
                logout()
                st.rerun()


def render_team_selector():
    """
    Renderiza el selector global de equipo.
    Este selector afecta a toda la aplicación.
    
    Returns:
        tuple: (team_id, team_name) o (None, None) si no hay equipos
    """
    st.subheader("🎯 Mi Equipo")
    
    user_id = st.session_state.get("user_id")
    
    if not user_id:
        st.warning("⚠️ Usuario no autenticado")
        return None, None
    
    try:
        my_teams = teams_repository.get_my_teams(user_id)
        
        if not my_teams:
            st.info("👆 Crea tu primer equipo en 'Mis Equipos'")
            return None, None
        
        # Construir opciones
        team_options = {team["name"]: team["id"] for team in my_teams}
        team_names = list(team_options.keys())
        
        # Determinar índice actual
        active_team_id = st.session_state.get("active_team_id")
        default_index = 0
        
        if active_team_id:
            for i, (name, tid) in enumerate(team_options.items()):
                if tid == active_team_id:
                    default_index = i
                    break
        
        # Selector con on_change para detectar cambios
        selected_team = st.selectbox(
            "Selecciona tu equipo",
            options=team_names,
            index=default_index,
            key="global_team_selector",
            help="Este equipo se usará en todas las vistas"
        )
        
        if selected_team:
            new_team_id = team_options[selected_team]
            old_team_id = st.session_state.get("active_team_id")
            
            # Actualizar session state
            st.session_state.active_team_id = new_team_id
            st.session_state.active_team_name = selected_team
            
            # También actualizar current_team_id para compatibilidad
            st.session_state.current_team_id = new_team_id
            st.session_state.current_team_name = selected_team
            
            # Si cambió el equipo, forzar rerun para actualizar vistas
            if old_team_id and old_team_id != new_team_id:
                st.rerun()
            
            return new_team_id, selected_team
        
        return None, None
    
    except Exception as e:
        st.warning(f"⚠️ Error cargando equipos: {e}")
        return None, None


def render_sidebar():
    """
    Renderiza la barra lateral de la aplicación.
    """
    with st.sidebar:
        # Logo y título
        st.markdown(
            f"""
            <div style="text-align: center; padding: 1rem 0;">
                <h1 style="margin: 0;">🏀</h1>
                <h2 style="margin: 0;">{settings.app.app_name}</h2>
                <p style="color: gray; font-size: 0.8rem;">v{settings.app.version}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.divider()
        
        # Header de usuario
        render_user_header()
        
        st.divider()
        
        # Selector de equipo global (PRIMERO - más importante)
        team_id, team_name = render_team_selector()
        
        st.divider()
        
        # Navegación principal
        st.subheader("📍 Navegación")
        
        pages = {
            "🏠 Inicio": "home",
            "🏀 Mis Equipos": "teams",
            "📤 Cargar Datos": "upload",
            "📊 Vista de Partido": "game_view",
            "📈 Temporada": "season_view"
        }
        
        current_page = st.session_state.get("current_page", "home")
        
        for label, page_key in pages.items():
            # Deshabilitar algunas páginas si no hay equipo
            disabled = page_key in ["upload", "game_view", "season_view"] and not team_id
            
            if st.button(
                label, 
                key=f"nav_{page_key}",
                use_container_width=True,
                type="primary" if current_page == page_key else "secondary",
                disabled=disabled
            ):
                st.session_state.current_page = page_key
                # Limpiar estados de staging si salimos de esa área
                if page_key not in ["upload", "staging"]:
                    if "staging_data" in st.session_state:
                        del st.session_state.staging_data
                st.rerun()
        
        st.divider()
        
        # Información de configuración (simplificada)
        with st.expander("⚙️ Info Sistema", expanded=False):
            st.caption("**LLM:** Google Gemini 2.5 Flash")
            
            if team_id:
                st.caption(f"**Equipo activo:** {team_name}")
            
            if settings.app.debug_mode:
                st.caption("🐛 Modo Debug: Activo")
                st.caption(f"User ID: `{st.session_state.get('user_id', 'N/A')}`")


def get_current_page() -> str:
    """
    Obtiene la página actual de navegación.
    
    Returns:
        Nombre de la página actual
    """
    return st.session_state.get("current_page", "home")


def set_current_page(page: str):
    """
    Establece la página actual de navegación.
    
    Args:
        page: Nombre de la página
    """
    st.session_state.current_page = page
