"""
BasketStats Pro - Vista de Temporada
=====================================
Dashboard de análisis acumulado de la temporada.
"""

import streamlit as st
import pandas as pd
from config.settings import settings
from database import (
    teams_repository, 
    games_repository, 
    player_stats_repository,
    players_repository
)
from ui.components.charts import (
    create_leaders_chart,
    create_season_trend_chart,
    create_efficiency_bar_chart
)


def render_season_view_page():
    """
    Renderiza la vista de análisis de temporada.
    """
    st.title("📈 Vista de Temporada")
    st.markdown("Estadísticas acumuladas y tendencias del equipo")
    
    user_id = st.session_state.get("user_id") or settings.app.default_user_id
    current_team_id = st.session_state.get("current_team_id")
    current_team_name = st.session_state.get("current_team_name", "Mi Equipo")
    
    if not current_team_id:
        st.warning("👈 Selecciona un equipo en la barra lateral")
        return
    
    # Verificar que hay partidos
    games = games_repository.get_team_games(current_team_id)
    
    if not games:
        st.info("No hay partidos registrados para este equipo")
        if st.button("📤 Cargar Datos"):
            st.session_state.current_page = "upload"
            st.rerun()
        return
    
    st.info(f"📊 Analizando temporada de **{current_team_name}** ({len(games)} partidos)")
    
    # Resumen de temporada
    render_season_summary(current_team_id, games)
    
    st.divider()
    
    # Tabs de análisis
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Estadísticas", 
        "🏆 Líderes", 
        "📈 Tendencias",
        "👤 Jugador"
    ])
    
    with tab1:
        render_season_stats(current_team_id)
    
    with tab2:
        render_leaders(current_team_id)
    
    with tab3:
        render_trends(current_team_id, games)
    
    with tab4:
        render_player_analysis(current_team_id)


def render_season_summary(team_id: int, games: list[dict]):
    """
    Renderiza el resumen de la temporada.
    """
    st.subheader("📊 Resumen de Temporada")
    
    # Calcular estadísticas
    record = games_repository.get_record(team_id)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("🏀 Partidos", record["total"])
    
    with col2:
        st.metric("✅ Victorias", record["wins"])
    
    with col3:
        st.metric("❌ Derrotas", record["losses"])
    
    with col4:
        win_pct = record["win_pct"] * 100
        st.metric("📈 % Victorias", f"{win_pct:.1f}%")
    
    with col5:
        # Racha actual
        streak = calculate_streak(games)
        streak_emoji = "🔥" if streak["type"] == "W" else "❄️"
        st.metric(
            f"{streak_emoji} Racha", 
            f"{streak['count']}{streak['type']}"
        )
    
    # Promedios del equipo
    st.markdown("#### 📊 Promedios por Partido")
    
    team_stats = player_stats_repository.get_team_season_stats(team_id)
    
    if not team_stats.empty:
        # Calcular promedios del equipo
        num_games = len(games)
        
        totals = {
            "points": team_stats["points"].sum() / num_games if "points" in team_stats else 0,
            "reb_total": team_stats["reb_total"].sum() / num_games if "reb_total" in team_stats else 0,
            "assists": team_stats["assists"].sum() / num_games if "assists" in team_stats else 0,
            "steals": team_stats["steals"].sum() / num_games if "steals" in team_stats else 0,
            "blocks": team_stats["blocks"].sum() / num_games if "blocks" in team_stats else 0,
            "turnovers": team_stats["turnovers"].sum() / num_games if "turnovers" in team_stats else 0,
        }
        
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            st.metric("PPG", f"{totals['points']:.1f}")
        with col2:
            st.metric("RPG", f"{totals['reb_total']:.1f}")
        with col3:
            st.metric("APG", f"{totals['assists']:.1f}")
        with col4:
            st.metric("SPG", f"{totals['steals']:.1f}")
        with col5:
            st.metric("BPG", f"{totals['blocks']:.1f}")
        with col6:
            st.metric("TOPG", f"{totals['turnovers']:.1f}")


def calculate_streak(games: list[dict]) -> dict:
    """
    Calcula la racha actual del equipo.
    """
    if not games:
        return {"type": "-", "count": 0}
    
    # Ordenar por fecha descendente
    sorted_games = sorted(games, key=lambda x: x.get("game_date", ""), reverse=True)
    
    streak_type = sorted_games[0].get("outcome", "")
    streak_count = 0
    
    for game in sorted_games:
        if game.get("outcome") == streak_type:
            streak_count += 1
        else:
            break
    
    return {"type": streak_type, "count": streak_count}


def render_season_stats(team_id: int):
    """
    Renderiza la tabla de estadísticas de temporada.
    """
    st.subheader("📋 Estadísticas de Jugadores")
    
    team_stats = player_stats_repository.get_team_season_stats(team_id)
    
    if team_stats.empty:
        st.info("No hay estadísticas disponibles")
        return
    
    # Preparar DataFrame para mostrar
    display_cols = [
        "player_name", "player_number", "games_played",
        "points", "reb_total", "assists", "steals", "blocks", "turnovers",
        "fg_made", "fg_att", "fg_pct",
        "fg3_made", "fg3_att", "fg3_pct",
        "ft_made", "ft_att", "ft_pct"
    ]
    
    # Filtrar columnas existentes
    available_cols = [c for c in display_cols if c in team_stats.columns]
    
    df = team_stats[available_cols].copy()
    
    # Renombrar columnas
    rename_map = {
        "player_name": "Jugador",
        "player_number": "#",
        "games_played": "PJ",
        "points": "PTS",
        "reb_total": "REB",
        "assists": "AST",
        "steals": "STL",
        "blocks": "BLK",
        "turnovers": "TO",
        "fg_made": "FGM",
        "fg_att": "FGA",
        "fg_pct": "FG%",
        "fg3_made": "3PM",
        "fg3_att": "3PA",
        "fg3_pct": "3P%",
        "ft_made": "FTM",
        "ft_att": "FTA",
        "ft_pct": "FT%"
    }
    
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    
    # Formatear porcentajes
    pct_cols = ["FG%", "3P%", "FT%"]
    for col in pct_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: f"{x:.1f}%" if pd.notna(x) else "-")
    
    # Ordenar por puntos
    if "PTS" in df.columns:
        df = df.sort_values("PTS", ascending=False)
    
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Opción de mostrar promedios
    if st.checkbox("Mostrar Promedios", key="show_avg"):
        avg_cols = [
            "player_name", "player_number", "games_played",
            "points_avg", "reb_total_avg", "assists_avg", 
            "steals_avg", "blocks_avg", "turnovers_avg"
        ]
        
        avg_available = [c for c in avg_cols if c in team_stats.columns]
        avg_df = team_stats[avg_available].copy()
        
        avg_rename = {
            "player_name": "Jugador",
            "player_number": "#",
            "games_played": "PJ",
            "points_avg": "PPG",
            "reb_total_avg": "RPG",
            "assists_avg": "APG",
            "steals_avg": "SPG",
            "blocks_avg": "BPG",
            "turnovers_avg": "TOPG"
        }
        
        avg_df = avg_df.rename(columns={k: v for k, v in avg_rename.items() if k in avg_df.columns})
        
        # Formatear decimales
        for col in ["PPG", "RPG", "APG", "SPG", "BPG", "TOPG"]:
            if col in avg_df.columns:
                avg_df[col] = avg_df[col].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "-")
        
        st.dataframe(avg_df, use_container_width=True, hide_index=True)


def render_leaders(team_id: int):
    """
    Renderiza los líderes del equipo por categoría.
    """
    st.subheader("🏆 Líderes del Equipo")
    
    team_stats = player_stats_repository.get_team_season_stats(team_id)
    
    if team_stats.empty:
        st.info("No hay estadísticas disponibles")
        return
    
    # Categorías de líderes
    categories = [
        ("points", "Puntos Totales", "PTS"),
        ("reb_total", "Rebotes Totales", "REB"),
        ("assists", "Asistencias Totales", "AST"),
        ("steals", "Robos Totales", "STL"),
        ("blocks", "Tapones Totales", "BLK"),
    ]
    
    avg_categories = [
        ("points_avg", "Puntos por Partido", "PPG"),
        ("reb_total_avg", "Rebotes por Partido", "RPG"),
        ("assists_avg", "Asistencias por Partido", "APG"),
    ]
    
    # Tabs para totales vs promedios
    tab1, tab2 = st.tabs(["📊 Totales", "📈 Promedios"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        for idx, (stat, label, abbr) in enumerate(categories):
            if stat in team_stats.columns:
                with col1 if idx % 2 == 0 else col2:
                    fig = create_leaders_chart(team_stats, stat, label)
                    st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        for idx, (stat, label, abbr) in enumerate(avg_categories):
            if stat in team_stats.columns:
                with col1 if idx % 2 == 0 else col2:
                    fig = create_leaders_chart(team_stats, stat, label)
                    st.plotly_chart(fig, use_container_width=True)


def render_trends(team_id: int, games: list[dict]):
    """
    Renderiza las tendencias a lo largo de la temporada.
    """
    st.subheader("📈 Tendencias de la Temporada")
    
    # Preparar datos de tendencia
    games_data = []
    
    for game in sorted(games, key=lambda x: x.get("game_date", "")):
        game_id = game["id"]
        totals = player_stats_repository.get_game_totals(game_id, team_id)
        
        if totals:
            games_data.append({
                "game_date": game.get("game_date"),
                "outcome": game.get("outcome"),
                "points": totals.get("points", 0),
                "reb_total": totals.get("reb_total", 0),
                "assists": totals.get("assists", 0),
                "fg_pct": totals.get("fg_pct", 0),
            })
    
    if not games_data:
        st.info("No hay datos suficientes para mostrar tendencias")
        return
    
    trend_df = pd.DataFrame(games_data)
    
    # Selector de estadística
    stat_options = {
        "Puntos": "points",
        "Rebotes": "reb_total",
        "Asistencias": "assists",
        "FG%": "fg_pct"
    }
    
    selected_stat_label = st.selectbox(
        "Selecciona estadística",
        options=list(stat_options.keys()),
        key="trend_stat"
    )
    
    selected_stat = stat_options[selected_stat_label]
    
    # Gráfico de tendencia
    fig = create_season_trend_chart(trend_df, selected_stat)
    st.plotly_chart(fig, use_container_width=True)
    
    # Estadísticas de tendencia
    col1, col2, col3, col4 = st.columns(4)
    
    values = trend_df[selected_stat]
    
    with col1:
        st.metric("Promedio", f"{values.mean():.1f}")
    
    with col2:
        st.metric("Máximo", f"{values.max():.1f}")
    
    with col3:
        st.metric("Mínimo", f"{values.min():.1f}")
    
    with col4:
        # Tendencia (últimos 3 vs primeros 3)
        if len(values) >= 6:
            first_avg = values.head(3).mean()
            last_avg = values.tail(3).mean()
            change = last_avg - first_avg
            
            st.metric(
                "Tendencia",
                f"{last_avg:.1f}",
                delta=f"{change:+.1f}",
                delta_color="normal"
            )
        else:
            st.metric("Tendencia", "N/A")


def render_player_analysis(team_id: int):
    """
    Renderiza el análisis detallado de un jugador.
    """
    st.subheader("👤 Análisis de Jugador")
    
    # Obtener jugadores del equipo
    players = players_repository.get_team_players(team_id)
    
    if not players:
        st.info("No hay jugadores registrados")
        return
    
    # Selector de jugador
    player_options = {p["name"]: p["id"] for p in players}
    
    selected_player_name = st.selectbox(
        "Selecciona un jugador",
        options=list(player_options.keys()),
        key="player_selector"
    )
    
    if not selected_player_name:
        return
    
    player_id = player_options[selected_player_name]
    
    # Obtener estadísticas del jugador
    player_stats = player_stats_repository.get_player_stats(player_id)
    
    if not player_stats:
        st.info(f"No hay estadísticas registradas para {selected_player_name}")
        return
    
    # Preparar DataFrame
    stats_df = pd.DataFrame(player_stats)
    
    # Extraer fecha del partido
    if "game" in stats_df.columns:
        stats_df["game_date"] = stats_df["game"].apply(
            lambda x: x.get("game_date") if x else None
        )
    
    # Resumen del jugador
    st.markdown(f"### 📊 {selected_player_name}")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Partidos", len(stats_df))
    
    with col2:
        ppg = stats_df["points"].mean() if "points" in stats_df else 0
        st.metric("PPG", f"{ppg:.1f}")
    
    with col3:
        rpg = stats_df["reb_total"].mean() if "reb_total" in stats_df else 0
        st.metric("RPG", f"{rpg:.1f}")
    
    with col4:
        apg = stats_df["assists"].mean() if "assists" in stats_df else 0
        st.metric("APG", f"{apg:.1f}")
    
    with col5:
        starts = stats_df["is_starter"].sum() if "is_starter" in stats_df else 0
        st.metric("Titularidades", starts)
    
    # Tendencia del jugador
    st.markdown("#### 📈 Evolución")
    
    stat_to_plot = st.selectbox(
        "Estadística",
        options=["points", "reb_total", "assists"],
        format_func=lambda x: {"points": "Puntos", "reb_total": "Rebotes", "assists": "Asistencias"}[x],
        key="player_trend_stat"
    )
    
    if stat_to_plot in stats_df.columns:
        fig = create_season_trend_chart(
            stats_df, 
            stat_to_plot, 
            player_name=selected_player_name
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Historial de partidos
    st.markdown("#### 📅 Historial de Partidos")
    
    history_cols = ["game_date", "points", "reb_total", "assists", "is_starter"]
    available_history = [c for c in history_cols if c in stats_df.columns]
    
    history_df = stats_df[available_history].copy()
    history_df = history_df.rename(columns={
        "game_date": "Fecha",
        "points": "PTS",
        "reb_total": "REB",
        "assists": "AST",
        "is_starter": "Titular"
    })
    
    st.dataframe(history_df, use_container_width=True, hide_index=True)
