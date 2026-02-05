"""
BasketStats Pro - UI Package
"""

from .components import (
    render_sidebar,
    get_current_page,
    set_current_page,
    render_player_matching_editor,
    render_stats_editor,
    dataframe_to_player_stats,
    create_points_distribution_pie,
    create_efficiency_bar_chart,
    create_shooting_comparison,
    create_stats_radar_chart,
    create_season_trend_chart,
    create_team_comparison_chart,
    create_leaders_chart
)

from .pages import (
    render_home_page,
    render_teams_page,
    render_upload_page,
    render_staging_page,
    render_game_view_page,
    render_season_view_page
)

__all__ = [
    # Components
    "render_sidebar",
    "get_current_page",
    "set_current_page",
    "render_player_matching_editor",
    "render_stats_editor",
    "dataframe_to_player_stats",
    # Charts
    "create_points_distribution_pie",
    "create_efficiency_bar_chart",
    "create_shooting_comparison",
    "create_stats_radar_chart",
    "create_season_trend_chart",
    "create_team_comparison_chart",
    "create_leaders_chart",
    # Pages
    "render_home_page",
    "render_teams_page",
    "render_upload_page",
    "render_staging_page",
    "render_game_view_page",
    "render_season_view_page"
]
