"""
BasketStats Pro - Vista de Partido
===================================
Dashboard de análisis de un partido individual.
"""

import streamlit as st
import pandas as pd
from config.settings import settings, STAT_DISPLAY_NAMES
from database import (
    teams_repository, 
    games_repository, 
    player_stats_repository
)
from ui.components.charts import (
    create_points_distribution_pie,
    create_efficiency_bar_chart,
    create_shooting_comparison,
    create_team_comparison_chart,
    create_stats_radar_chart
)


def render_game_view_page():
    """
    Renderiza la vista de análisis de un partido.
    """
    st.title("📊 Vista de Partido")
    st.markdown("Análisis detallado de un partido individual")
    
    user_id = st.session_state.get("user_id") or settings.app.default_user_id
    current_team_id = st.session_state.get("current_team_id")
    
    if not current_team_id:
        st.warning("👈 Selecciona un equipo en la barra lateral")
        return
    
    # Obtener partidos del equipo
    games = games_repository.get_team_games(current_team_id)
    
    if not games:
        st.info("No hay partidos registrados para este equipo")
        if st.button("📤 Cargar Datos"):
            st.session_state.current_page = "upload"
            st.rerun()
        return
    
    # Selector de partido
    game_options = {}
    for game in games:
        opponent_id = game.get("opponent_team_id")
        opponent_name = "Rival desconocido"
        if opponent_id:
            opponent = teams_repository.get_by_id(opponent_id)
            if opponent:
                opponent_name = opponent["name"]
        
        outcome_emoji = "✅" if game.get("outcome") == "W" else "❌" if game.get("outcome") == "L" else "⚪"
        # Usar result_score (nombre BD v2.0) o result como fallback
        result = game.get("result_score") or game.get("result", "")
        
        label = f"{outcome_emoji} {game['game_date']} vs {opponent_name} ({result})"
        game_options[label] = game["id"]
    
    selected_game_label = st.selectbox(
        "Selecciona un partido",
        options=list(game_options.keys()),
        key="game_selector"
    )
    
    if not selected_game_label:
        return
    
    game_id = game_options[selected_game_label]
    game = games_repository.get_by_id(game_id)
    
    st.divider()
    
    # Información del partido
    render_game_header(game)
    
    # Tabs de análisis
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Box Score", 
        "📊 Gráficos", 
        "🆚 Comparativa",
        "⭐ Destacados"
    ])
    
    with tab1:
        render_box_score(game_id, current_team_id, game)
    
    with tab2:
        render_game_charts(game_id, current_team_id)
    
    with tab3:
        render_comparison(game_id, current_team_id, game)
    
    with tab4:
        render_highlights(game_id, current_team_id)


def render_game_header(game: dict):
    """
    Renderiza el encabezado con información del partido.
    Usa result_score según schema BD v2.0
    """
    col1, col2, col3 = st.columns([2, 1, 2])
    
    # Mi equipo
    team = teams_repository.get_by_id(game["team_id"])
    team_name = team["name"] if team else "Mi Equipo"
    
    # Rival
    opponent_name = "Rival"
    if game.get("opponent_team_id"):
        opponent = teams_repository.get_by_id(game["opponent_team_id"])
        if opponent:
            opponent_name = opponent["name"]
    
    with col1:
        st.markdown(f"### 🏀 {team_name}")
    
    with col2:
        # Usar result_score (nombre BD) o result (legacy)
        result = game.get("result_score") or game.get("result", "vs")
        outcome = game.get("outcome", "")
        
        if outcome == "W":
            st.markdown(f"### ✅ {result}")
        elif outcome == "L":
            st.markdown(f"### ❌ {result}")
        else:
            st.markdown(f"### ⚪ {result}")
        
        st.caption(f"📅 {game.get('game_date', 'Sin fecha')}")
        
        # Mostrar info adicional si existe
        if game.get("location"):
            location_emoji = "🏠" if game["location"] == "home" else "✈️"
            st.caption(f"{location_emoji} {game['location'].title()}")
    
    with col3:
        st.markdown(f"### 🆚 {opponent_name}")


def render_box_score(game_id: int, team_id: int, game: dict):
    """
    Renderiza el box score (tabla de estadísticas) con visualización dual.
    Muestra ambos equipos: Mi equipo vs Rival
    """
    st.subheader("📋 Box Score")
    
    # Mi equipo (columna izquierda)
    team = teams_repository.get_by_id(team_id)
    team_name = team["name"] if team else "Mi Equipo"
    
    # Rival (columna derecha)
    opponent_name = "Rival"
    opponent_id = game.get("opponent_team_id")
    if opponent_id:
        opponent = teams_repository.get_by_id(opponent_id)
        if opponent:
            opponent_name = opponent["name"]
    
    # Layout dual: dos columnas para ambos equipos
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### 🏀 {team_name}")
        
        stats = player_stats_repository.get_game_stats_by_team(game_id, team_id)
        
        if stats:
            df = create_box_score_df(stats)
            st.dataframe(df, use_container_width=True, hide_index=True, height=400)
            
            # Totales
            totals = player_stats_repository.get_game_totals(game_id, team_id)
            if totals:
                st.caption(
                    f"**Totales:** {totals.get('points', 0):.0f} PTS | "
                    f"{totals.get('rebounds_total', 0):.0f} REB | "
                    f"{totals.get('assists', 0):.0f} AST | "
                    f"FG: {totals.get('fg_pct', 0):.1f}%"
                )
        else:
            st.info("No hay estadísticas registradas")
    
    with col2:
        if opponent_id:
            st.markdown(f"#### 🆚 {opponent_name}")
            
            opp_stats = player_stats_repository.get_game_stats_by_team(
                game_id, opponent_id
            )
            
            if opp_stats:
                opp_df = create_box_score_df(opp_stats)
                st.dataframe(opp_df, use_container_width=True, hide_index=True, height=400)
                
                # Totales rival
                opp_totals = player_stats_repository.get_game_totals(
                    game_id, opponent_id
                )
                if opp_totals:
                    st.caption(
                        f"**Totales:** {opp_totals.get('points', 0):.0f} PTS | "
                        f"{opp_totals.get('rebounds_total', 0):.0f} REB | "
                        f"{opp_totals.get('assists', 0):.0f} AST | "
                        f"FG: {opp_totals.get('fg_pct', 0):.1f}%"
                    )
            else:
                st.info("No hay estadísticas del rival")
        else:
            st.info("👆 No hay datos del rival en este partido")


def create_box_score_df(stats: list[dict]) -> pd.DataFrame:
    """
    Crea un DataFrame formateado para el box score.
    Usa los nombres correctos de columnas según schema BD Supabase v2.0
    """
    rows = []
    
    for stat in stats:
        player = stat.get("player", {})
        
        # Indicador de titular
        starter = "★" if stat.get("is_starter") else ""
        
        # Obtener valores con nombres correctos de BD
        fg_made = stat.get("fg_made", 0) or 0
        fg_attempted = stat.get("fg_attempted", 0) or 0
        t3_made = stat.get("t3_made", 0) or 0
        t3_attempted = stat.get("t3_attempted", 0) or 0
        ft_made = stat.get("ft_made", 0) or 0
        ft_attempted = stat.get("ft_attempted", 0) or 0
        
        row = {
            "": starter,
            "Jugador": player.get("name", "Desconocido"),
            "#": player.get("number", "") or "",
            "MIN": stat.get("minutes", "-") or "-",
            "PTS": stat.get("points", "-") or "-",
            "REB": stat.get("rebounds_total", "-") or "-",
            "AST": stat.get("assists", "-") or "-",
            "STL": stat.get("steals", "-") or "-",
            "BLK": stat.get("blocks_made", "-") or "-",
            "TO": stat.get("turnovers", "-") or "-",
            "PF": stat.get("fouls_committed", "-") or "-",
            "FG": f"{fg_made}/{fg_attempted}",
            "3P": f"{t3_made}/{t3_attempted}",
            "FT": f"{ft_made}/{ft_attempted}",
            "+/-": stat.get("plus_minus", "-") or "-",
        }
        
        rows.append(row)
    
    return pd.DataFrame(rows)


def render_game_charts(game_id: int, team_id: int):
    """
    Renderiza los gráficos del partido.
    """
    st.subheader("Análisis Visual")
    
    stats = player_stats_repository.get_game_stats_by_team(game_id, team_id)
    
    if not stats:
        st.info("No hay datos suficientes para generar gráficos")
        return
    
    # Preparar DataFrame
    df = pd.DataFrame(stats)
    df["player_name"] = df["player"].apply(lambda x: x.get("name", "") if x else "")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribución de puntos
        fig_pie = create_points_distribution_pie(df)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Eficiencia
        fig_bar = create_efficiency_bar_chart(df)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Porcentajes de tiro
    totals = player_stats_repository.get_game_totals(game_id, team_id)
    
    if totals:
        st.subheader("Porcentajes de Tiro")
        
        col1, col2, col3 = st.columns(3)
        
        fg_pct = totals.get("fg_pct", 0)
        fg3_pct = totals.get("fg3_pct", 0)
        ft_pct = totals.get("ft_pct", 0)
        
        with col1:
            st.metric(
                "FG%", 
                f"{fg_pct:.1f}%",
                delta=f"{fg_pct - 45:.1f}%" if fg_pct else None,
                delta_color="normal"
            )
        
        with col2:
            st.metric(
                "3P%", 
                f"{fg3_pct:.1f}%",
                delta=f"{fg3_pct - 35:.1f}%" if fg3_pct else None,
                delta_color="normal"
            )
        
        with col3:
            st.metric(
                "FT%", 
                f"{ft_pct:.1f}%",
                delta=f"{ft_pct - 75:.1f}%" if ft_pct else None,
                delta_color="normal"
            )


def render_comparison(game_id: int, team_id: int, game: dict):
    """
    Renderiza la comparativa entre equipos.
    """
    st.subheader("Comparativa de Equipos")
    
    if not game.get("opponent_team_id"):
        st.info("No hay datos del rival para este partido")
        return
    
    opponent_team_id = game["opponent_team_id"]
    
    # Obtener totales de ambos equipos
    team_totals = player_stats_repository.get_game_totals(game_id, team_id)
    opp_totals = player_stats_repository.get_game_totals(game_id, opponent_team_id)
    
    if not team_totals or not opp_totals:
        st.info("No hay datos suficientes para la comparativa")
        return
    
    # Nombres
    team = teams_repository.get_by_id(team_id)
    opponent = teams_repository.get_by_id(opponent_team_id)
    
    team_name = team["name"] if team else "Mi Equipo"
    opp_name = opponent["name"] if opponent else "Rival"
    
    # Gráfico de comparación
    fig = create_team_comparison_chart(
        team_totals, opp_totals,
        team_name, opp_name
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Gráfico de tiro
    fig_shooting = create_shooting_comparison(
        team_totals, opp_totals,
        team_name, opp_name
    )
    st.plotly_chart(fig_shooting, use_container_width=True)
    
    # Tabla comparativa
    st.markdown("#### 📊 Resumen Comparativo")
    
    comparison_data = {
        "Estadística": ["Puntos", "Rebotes", "Asistencias", "Robos", "Tapones", "Pérdidas", "FG%", "3P%", "FT%"],
        team_name: [
            team_totals.get("points", 0),
            team_totals.get("reb_total", 0),
            team_totals.get("assists", 0),
            team_totals.get("steals", 0),
            team_totals.get("blocks", 0),
            team_totals.get("turnovers", 0),
            f"{team_totals.get('fg_pct', 0):.1f}%",
            f"{team_totals.get('fg3_pct', 0):.1f}%",
            f"{team_totals.get('ft_pct', 0):.1f}%",
        ],
        opp_name: [
            opp_totals.get("points", 0),
            opp_totals.get("reb_total", 0),
            opp_totals.get("assists", 0),
            opp_totals.get("steals", 0),
            opp_totals.get("blocks", 0),
            opp_totals.get("turnovers", 0),
            f"{opp_totals.get('fg_pct', 0):.1f}%",
            f"{opp_totals.get('fg3_pct', 0):.1f}%",
            f"{opp_totals.get('ft_pct', 0):.1f}%",
        ]
    }
    
    comp_df = pd.DataFrame(comparison_data)
    st.dataframe(comp_df, use_container_width=True, hide_index=True, height=300)


def render_highlights(game_id: int, team_id: int):
    """
    Renderiza los jugadores destacados del partido.
    """
    st.subheader("Jugadores Destacados")
    
    stats = player_stats_repository.get_game_stats_by_team(game_id, team_id)
    
    if not stats:
        st.info("No hay estadísticas disponibles")
        return
    
    df = pd.DataFrame(stats)
    df["player_name"] = df["player"].apply(lambda x: x.get("name", "") if x else "")
    
    # Líderes por categoría
    categories = [
        ("points", "🏀 Máximo Anotador", "PTS"),
        ("reb_total", "📊 Máximo Reboteador", "REB"),
        ("assists", "🎯 Máximo Asistente", "AST"),
        ("steals", "🔥 Más Robos", "STL"),
        ("blocks", "🖐️ Más Tapones", "BLK"),
    ]
    
    cols = st.columns(len(categories))
    
    for idx, (stat, label, abbr) in enumerate(categories):
        with cols[idx]:
            if stat in df.columns and df[stat].notna().any():
                max_idx = df[stat].idxmax()
                player_name = df.loc[max_idx, "player_name"]
                value = df.loc[max_idx, stat]
                
                st.metric(label, player_name, f"{int(value)} {abbr}")
            else:
                st.metric(label, "-", "N/A")
    
    # Mejor jugador (eficiencia)
    st.divider()
    st.markdown("#### ⭐ MVP del Partido")
    
    # Calcular eficiencia si no existe
    if "efficiency" not in df.columns:
        df["efficiency"] = (
            df.get("points", 0).fillna(0) +
            df.get("reb_total", 0).fillna(0) +
            df.get("assists", 0).fillna(0) +
            df.get("steals", 0).fillna(0) +
            df.get("blocks", 0).fillna(0) -
            df.get("turnovers", 0).fillna(0)
        )
    
    if not df.empty and df["efficiency"].notna().any():
        mvp_idx = df["efficiency"].idxmax()
        mvp = df.loc[mvp_idx]
        mvp_name = mvp["player_name"]
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f"### 🏆 {mvp_name}")
            st.markdown(f"**Eficiencia:** {mvp['efficiency']:.0f}")
        
        with col2:
            # Radar chart del MVP
            mvp_stats = {
                "points": mvp.get("points", 0),
                "reb_total": mvp.get("reb_total", 0),
                "assists": mvp.get("assists", 0),
                "steals": mvp.get("steals", 0),
                "blocks": mvp.get("blocks", 0),
            }
            
            fig = create_stats_radar_chart(mvp_stats, mvp_name)
            st.plotly_chart(fig, use_container_width=True)
