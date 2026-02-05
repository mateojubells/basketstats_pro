"""
BasketStats Pro - Componente de Gráficos
=========================================
Visualizaciones con Plotly para dashboards.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Optional


def create_points_distribution_pie(
    players_df: pd.DataFrame,
    title: str = "Distribución de Puntos"
) -> go.Figure:
    """
    Crea un gráfico de torta con la distribución de puntos del equipo.
    
    Args:
        players_df: DataFrame con columnas 'player_name' y 'points'
        title: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar jugadores con puntos
    df = players_df[players_df["points"] > 0].copy()
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Sin datos disponibles", x=0.5, y=0.5, showarrow=False)
        return fig
    
    fig = px.pie(
        df,
        values="points",
        names="player_name",
        title=title,
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition="inside",
        textinfo="percent+value",
        hovertemplate="<b>%{label}</b><br>Puntos: %{value}<br>%{percent}<extra></extra>"
    )
    
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        margin=dict(t=50, b=50, l=20, r=20)
    )
    
    return fig


def create_efficiency_bar_chart(
    players_df: pd.DataFrame,
    metric: str = "efficiency",
    title: str = "Eficiencia de Jugadores"
) -> go.Figure:
    """
    Crea un gráfico de barras horizontales de eficiencia.
    
    Args:
        players_df: DataFrame con estadísticas
        metric: Métrica a visualizar
        title: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    df = players_df.copy()
    
    if metric not in df.columns or df[metric].isna().all():
        # Calcular eficiencia si no existe
        df["efficiency"] = (
            df.get("points", 0) + 
            df.get("reb_total", 0) + 
            df.get("assists", 0) + 
            df.get("steals", 0) + 
            df.get("blocks", 0) -
            df.get("turnovers", 0)
        )
        metric = "efficiency"
    
    df = df.sort_values(metric, ascending=True)
    
    # Colores basados en valor
    colors = df[metric].apply(
        lambda x: "#4ECDC4" if x > 0 else "#FF6B6B"
    ).tolist()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=df["player_name"],
        x=df[metric],
        orientation="h",
        marker_color=colors,
        text=df[metric].round(1),
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Eficiencia: %{x:.1f}<extra></extra>"
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title=metric.replace("_", " ").title(),
        yaxis_title="",
        showlegend=False,
        margin=dict(l=120, r=40, t=50, b=40),
        height=max(300, len(df) * 35)
    )
    
    return fig


def create_shooting_comparison(
    team_totals: dict,
    opponent_totals: Optional[dict] = None,
    team_name: str = "Mi Equipo",
    opponent_name: str = "Rival"
) -> go.Figure:
    """
    Crea un gráfico comparativo de porcentajes de tiro.
    
    Args:
        team_totals: Totales del equipo
        opponent_totals: Totales del rival (opcional)
        team_name: Nombre del equipo
        opponent_name: Nombre del rival
    
    Returns:
        Figura de Plotly
    """
    categories = ["FG%", "3P%", "FT%"]
    
    team_values = [
        team_totals.get("fg_pct", 0),
        team_totals.get("fg3_pct", 0),
        team_totals.get("ft_pct", 0)
    ]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name=team_name,
        x=categories,
        y=team_values,
        marker_color="#4ECDC4",
        text=[f"{v:.1f}%" for v in team_values],
        textposition="outside"
    ))
    
    if opponent_totals:
        opponent_values = [
            opponent_totals.get("fg_pct", 0),
            opponent_totals.get("fg3_pct", 0),
            opponent_totals.get("ft_pct", 0)
        ]
        
        fig.add_trace(go.Bar(
            name=opponent_name,
            x=categories,
            y=opponent_values,
            marker_color="#FF6B6B",
            text=[f"{v:.1f}%" for v in opponent_values],
            textposition="outside"
        ))
    
    fig.update_layout(
        title="Comparativa de Tiro",
        barmode="group",
        yaxis_title="Porcentaje (%)",
        yaxis=dict(range=[0, 100]),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=80, b=40)
    )
    
    return fig


def create_stats_radar_chart(
    player_stats: dict,
    player_name: str,
    team_avg: Optional[dict] = None
) -> go.Figure:
    """
    Crea un gráfico radar con las estadísticas de un jugador.
    
    Args:
        player_stats: Estadísticas del jugador
        player_name: Nombre del jugador
        team_avg: Promedio del equipo (opcional)
    
    Returns:
        Figura de Plotly
    """
    categories = ["PTS", "REB", "AST", "STL", "BLK"]
    stat_keys = ["points", "reb_total", "assists", "steals", "blocks"]
    
    values = [player_stats.get(key, 0) or 0 for key in stat_keys]
    values.append(values[0])  # Cerrar el radar
    categories_closed = categories + [categories[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories_closed,
        fill="toself",
        name=player_name,
        line_color="#4ECDC4",
        fillcolor="rgba(78, 205, 196, 0.3)"
    ))
    
    if team_avg:
        avg_values = [team_avg.get(key, 0) or 0 for key in stat_keys]
        avg_values.append(avg_values[0])
        
        fig.add_trace(go.Scatterpolar(
            r=avg_values,
            theta=categories_closed,
            fill="toself",
            name="Promedio Equipo",
            line_color="#FF6B6B",
            fillcolor="rgba(255, 107, 107, 0.2)"
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, max(values) * 1.2])
        ),
        showlegend=True,
        title=f"Perfil de {player_name}",
        margin=dict(t=80, b=40)
    )
    
    return fig


def create_season_trend_chart(
    games_df: pd.DataFrame,
    stat: str = "points",
    player_name: Optional[str] = None
) -> go.Figure:
    """
    Crea un gráfico de tendencia a lo largo de la temporada.
    
    Args:
        games_df: DataFrame con estadísticas por partido
        stat: Estadística a visualizar
        player_name: Nombre del jugador (opcional)
    
    Returns:
        Figura de Plotly
    """
    df = games_df.copy()
    
    if df.empty or stat not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Sin datos disponibles", x=0.5, y=0.5, showarrow=False)
        return fig
    
    # Ordenar por fecha
    if "game_date" in df.columns:
        df = df.sort_values("game_date")
        x_axis = df["game_date"]
        x_title = "Fecha"
    else:
        x_axis = list(range(1, len(df) + 1))
        x_title = "Partido"
    
    fig = go.Figure()
    
    # Línea principal
    fig.add_trace(go.Scatter(
        x=x_axis,
        y=df[stat],
        mode="lines+markers",
        name=stat.replace("_", " ").title(),
        line=dict(color="#4ECDC4", width=2),
        marker=dict(size=8),
        hovertemplate="%{y}<extra></extra>"
    ))
    
    # Media móvil (3 partidos)
    if len(df) >= 3:
        moving_avg = df[stat].rolling(window=3, min_periods=1).mean()
        
        fig.add_trace(go.Scatter(
            x=x_axis,
            y=moving_avg,
            mode="lines",
            name="Media móvil (3)",
            line=dict(color="#FFE66D", width=2, dash="dash"),
            hovertemplate="Media: %{y:.1f}<extra></extra>"
        ))
    
    title = f"Evolución de {stat.replace('_', ' ').title()}"
    if player_name:
        title = f"{title} - {player_name}"
    
    fig.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title=stat.replace("_", " ").title(),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=80, b=40),
        hovermode="x unified"
    )
    
    return fig


def create_team_comparison_chart(
    team_stats: dict,
    opponent_stats: dict,
    team_name: str = "Mi Equipo",
    opponent_name: str = "Rival"
) -> go.Figure:
    """
    Crea un gráfico de comparación entre equipos.
    
    Args:
        team_stats: Estadísticas del equipo
        opponent_stats: Estadísticas del rival
        team_name: Nombre del equipo
        opponent_name: Nombre del rival
    
    Returns:
        Figura de Plotly
    """
    categories = ["Puntos", "Rebotes", "Asistencias", "Robos", "Tapones", "Pérdidas"]
    stat_keys = ["points", "reb_total", "assists", "steals", "blocks", "turnovers"]
    
    team_values = [team_stats.get(key, 0) or 0 for key in stat_keys]
    opponent_values = [opponent_stats.get(key, 0) or 0 for key in stat_keys]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name=team_name,
        x=categories,
        y=team_values,
        marker_color="#4ECDC4",
        text=team_values,
        textposition="outside"
    ))
    
    fig.add_trace(go.Bar(
        name=opponent_name,
        x=categories,
        y=opponent_values,
        marker_color="#FF6B6B",
        text=opponent_values,
        textposition="outside"
    ))
    
    fig.update_layout(
        title="Comparativa de Estadísticas",
        barmode="group",
        yaxis_title="Total",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=80, b=40)
    )
    
    return fig


def create_leaders_chart(
    leaders_df: pd.DataFrame,
    stat: str,
    title: str = "Líderes del Equipo"
) -> go.Figure:
    """
    Crea un gráfico de líderes en una estadística.
    
    Args:
        leaders_df: DataFrame con líderes
        stat: Estadística
        title: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    if leaders_df.empty or stat not in leaders_df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Sin datos disponibles", x=0.5, y=0.5, showarrow=False)
        return fig
    
    df = leaders_df.sort_values(stat, ascending=True).tail(10)
    
    # Gradiente de colores
    n = len(df)
    colors = [f"rgba(78, 205, 196, {0.4 + 0.6 * i / n})" for i in range(n)]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=df["player_name"],
        x=df[stat],
        orientation="h",
        marker_color=colors,
        text=df[stat].round(1),
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>%{x:.1f}<extra></extra>"
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title=stat.replace("_", " ").title(),
        yaxis_title="",
        showlegend=False,
        margin=dict(l=120, r=60, t=50, b=40),
        height=max(300, len(df) * 40)
    )
    
    return fig
