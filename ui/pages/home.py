"""
BasketStats Pro - Página de Inicio
===================================
Dashboard principal con resumen y accesos rápidos.
"""

import streamlit as st
from config.settings import settings
from database import teams_repository, games_repository, player_stats_repository


def render_home_page():
    """
    Renderiza la página de inicio con dashboard de resumen.
    """
    st.title("🏀 Bienvenido a BasketStats Pro")
    st.markdown("Tu plataforma de análisis de estadísticas de baloncesto")
    
    # Verificar configuración
    is_valid, errors = settings.validate()
    
    if not is_valid:
        st.error("⚠️ Configuración incompleta")
        for error in errors:
            st.warning(f"• {error}")
        
        st.info("""
        **Para configurar la aplicación:**
        1. Copia `.env.example` a `.env`
        2. Completa las variables de entorno necesarias
        3. Reinicia la aplicación
        """)
        return
    
    user_id = st.session_state.get("user_id") or settings.app.default_user_id
    
    # Estadísticas generales
    st.subheader("📊 Resumen General")
    
    col1, col2, col3, col4 = st.columns(4)
    
    try:
        # Contar equipos
        my_teams = teams_repository.get_my_teams(user_id)
        all_teams = teams_repository.get_user_teams(user_id)
        
        with col1:
            st.metric(
                label="🏀 Mis Equipos",
                value=len(my_teams)
            )
        
        with col2:
            opponent_count = len(all_teams) - len(my_teams)
            st.metric(
                label="🆚 Rivales Registrados",
                value=opponent_count
            )
        
        # Contar partidos
        games = games_repository.get_user_games(user_id)
        
        with col3:
            st.metric(
                label="📅 Partidos Totales",
                value=len(games)
            )
        
        with col4:
            wins = sum(1 for g in games if g.get("outcome") == "W")
            win_pct = (wins / len(games) * 100) if games else 0
            st.metric(
                label="🏆 % Victorias",
                value=f"{win_pct:.1f}%"
            )
    
    except Exception as e:
        st.warning(f"No se pudieron cargar las estadísticas: {e}")
    
    st.divider()
    
    # Accesos rápidos
    st.subheader("🚀 Acciones Rápidas")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 📤 Cargar Datos
        Importa estadísticas desde PDF o CSV
        """)
        if st.button("Ir a Carga", key="quick_upload", use_container_width=True):
            st.session_state.current_page = "upload"
            st.rerun()
    
    with col2:
        st.markdown("""
        ### 📊 Ver Partido
        Analiza las estadísticas de un partido
        """)
        if st.button("Ver Partidos", key="quick_game", use_container_width=True):
            st.session_state.current_page = "game_view"
            st.rerun()
    
    with col3:
        st.markdown("""
        ### 📈 Temporada
        Estadísticas acumuladas del equipo
        """)
        if st.button("Ver Temporada", key="quick_season", use_container_width=True):
            st.session_state.current_page = "season_view"
            st.rerun()
    
    st.divider()
    
    # Últimos partidos
    st.subheader("📅 Últimos Partidos")
    
    try:
        current_team_id = st.session_state.get("current_team_id")
        
        if current_team_id:
            recent_games = games_repository.get_team_games(current_team_id)[:5]
            
            if recent_games:
                for game in recent_games:
                    outcome_emoji = "✅" if game.get("outcome") == "W" else "❌"
                    result = game.get("result", "Sin resultado")
                    date_str = game.get("game_date", "Fecha desconocida")
                    
                    # Obtener nombre del rival
                    opponent_id = game.get("opponent_team_id")
                    if opponent_id:
                        opponent = teams_repository.get_by_id(opponent_id)
                        opponent_name = opponent["name"] if opponent else "Rival desconocido"
                    else:
                        opponent_name = "Rival desconocido"
                    
                    st.markdown(
                        f"{outcome_emoji} **{date_str}** vs {opponent_name} - {result}"
                    )
            else:
                st.info("No hay partidos registrados aún. ¡Carga tu primer partido!")
        else:
            st.info("👈 Selecciona un equipo en la barra lateral para ver los últimos partidos")
    
    except Exception as e:
        st.warning(f"Error cargando partidos: {e}")
    
    # Tips
    with st.expander("💡 Consejos de uso", expanded=False):
        st.markdown("""
        1. **Crea tu equipo primero** - Ve a "Mis Equipos" para registrar tu equipo
        2. **Carga estadísticas** - Sube PDFs o CSVs con las hojas de stats de tus partidos
        3. **Revisa los datos** - Usa la Staging Area para verificar la extracción
        4. **Analiza resultados** - Explora los dashboards de partido y temporada
        
        **Formatos soportados:**
        - PDF con tablas de estadísticas
        - CSV/Excel con columnas de stats
        - PDFs multipágina con varios partidos
        """)
