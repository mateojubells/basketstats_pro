"""
BasketStats Pro - Componente Data Editor
=========================================
Editor de datos para la Staging Area.
"""

import streamlit as st
import pandas as pd
from typing import Optional
from database import players_repository
from matching import fuzzy_matcher, MatchResult


def render_player_matching_editor(
    extracted_players: list[dict],
    team_id: int,
    key_prefix: str = "player"
) -> list[dict]:
    """
    Renderiza el editor de matching de jugadores.
    
    Args:
        extracted_players: Lista de jugadores extraídos
        team_id: ID del equipo para buscar jugadores
        key_prefix: Prefijo para claves de Streamlit
    
    Returns:
        Lista actualizada de jugadores con matching
    """
    # Obtener jugadores existentes del equipo
    existing_players = players_repository.get_team_players(team_id)
    
    # Preparar candidatos para matching
    candidates = [
        {"id": p["id"], "name": p["name"], "number": p.get("number")}
        for p in existing_players
    ]
    
    updated_players = []
    
    for idx, player_data in enumerate(extracted_players):
        raw_name = player_data.get("raw_name", player_data.get("name", ""))
        number = player_data.get("number")
        
        # Realizar matching
        best_match = fuzzy_matcher.find_best_match(raw_name, number, candidates)
        suggestions = fuzzy_matcher.get_suggestions(raw_name, candidates, limit=5)
        
        with st.container():
            col1, col2, col3 = st.columns([2, 3, 1])
            
            with col1:
                st.markdown(f"**📝 PDF:** {raw_name}")
                if number:
                    st.caption(f"Dorsal: #{number}")
                
                # Indicador de confianza
                if best_match.confidence >= 90:
                    st.success(f"✅ Match: {best_match.confidence:.0f}%")
                elif best_match.confidence >= 75:
                    st.warning(f"⚠️ Match: {best_match.confidence:.0f}%")
                else:
                    st.error("❌ Sin match")
            
            with col2:
                # Opciones de matching
                options = ["➕ Crear nuevo jugador"]
                option_map = {"➕ Crear nuevo jugador": ("create_new", None, None)}
                
                # Agregar sugerencias
                for suggestion in suggestions:
                    opt_label = f"🔗 {suggestion.matched_name} ({suggestion.confidence:.0f}%)"
                    options.insert(0, opt_label)
                    option_map[opt_label] = ("match", suggestion.matched_id, suggestion.matched_name)
                
                # Pre-seleccionar la mejor opción
                default_idx = 0
                if best_match.matched_id and best_match.confidence >= 75:
                    # Buscar el índice de la mejor sugerencia
                    for i, opt in enumerate(options):
                        if option_map[opt][1] == best_match.matched_id:
                            default_idx = i
                            break
                else:
                    default_idx = len(options) - 1  # Crear nuevo
                
                selected = st.selectbox(
                    "Asociar con:",
                    options=options,
                    index=default_idx,
                    key=f"{key_prefix}_match_{idx}",
                    label_visibility="collapsed"
                )
                
                action, matched_id, matched_name = option_map[selected]
            
            with col3:
                is_starter = st.checkbox(
                    "Titular",
                    value=player_data.get("is_starter", False),
                    key=f"{key_prefix}_starter_{idx}"
                )
        
        # Actualizar datos del jugador
        updated_player = player_data.copy()
        updated_player["action"] = action
        updated_player["matched_player_id"] = matched_id
        updated_player["matched_player_name"] = matched_name
        updated_player["is_starter"] = is_starter
        
        updated_players.append(updated_player)
        
        st.divider()
    
    return updated_players


def render_stats_editor(
    players_data: list[dict],
    key_prefix: str = "stats"
) -> pd.DataFrame:
    """
    Renderiza el editor de estadísticas en formato tabla.
    
    Args:
        players_data: Lista de jugadores con estadísticas
        key_prefix: Prefijo para claves de Streamlit
    
    Returns:
        DataFrame con estadísticas editadas
    """
    # Preparar datos para el editor
    rows = []
    
    for player in players_data:
        row = {
            "Jugador": player.get("raw_name", player.get("name", "")),
            "#": player.get("number", ""),
            "Titular": player.get("is_starter", False),
        }
        
        # Agregar estadísticas
        stats = player.get("stats", {})
        row.update({
            "MIN": stats.get("minutes"),
            "PTS": stats.get("points"),
            "REB": stats.get("reb_total"),
            "AST": stats.get("assists"),
            "STL": stats.get("steals"),
            "BLK": stats.get("blocks"),
            "TO": stats.get("turnovers"),
            "PF": stats.get("fouls"),
            "FGM": stats.get("fg_made"),
            "FGA": stats.get("fg_att"),
            "3PM": stats.get("fg3_made"),
            "3PA": stats.get("fg3_att"),
            "FTM": stats.get("ft_made"),
            "FTA": stats.get("ft_att"),
            "+/-": stats.get("plus_minus"),
        })
        
        rows.append(row)
    
    df = pd.DataFrame(rows)
    
    # Configurar columnas editables
    column_config = {
        "Jugador": st.column_config.TextColumn("Jugador", disabled=True),
        "#": st.column_config.NumberColumn("Dorsal", min_value=0, max_value=99),
        "Titular": st.column_config.CheckboxColumn("Titular"),
        "MIN": st.column_config.NumberColumn("MIN", min_value=0, max_value=60),
        "PTS": st.column_config.NumberColumn("PTS", min_value=0),
        "REB": st.column_config.NumberColumn("REB", min_value=0),
        "AST": st.column_config.NumberColumn("AST", min_value=0),
        "STL": st.column_config.NumberColumn("STL", min_value=0),
        "BLK": st.column_config.NumberColumn("BLK", min_value=0),
        "TO": st.column_config.NumberColumn("TO", min_value=0),
        "PF": st.column_config.NumberColumn("PF", min_value=0, max_value=6),
        "FGM": st.column_config.NumberColumn("FGM", min_value=0),
        "FGA": st.column_config.NumberColumn("FGA", min_value=0),
        "3PM": st.column_config.NumberColumn("3PM", min_value=0),
        "3PA": st.column_config.NumberColumn("3PA", min_value=0),
        "FTM": st.column_config.NumberColumn("FTM", min_value=0),
        "FTA": st.column_config.NumberColumn("FTA", min_value=0),
        "+/-": st.column_config.NumberColumn("+/-"),
    }
    
    edited_df = st.data_editor(
        df,
        column_config=column_config,
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        height=400,
        key=f"{key_prefix}_editor"
    )
    
    return edited_df


def dataframe_to_player_stats(
    df: pd.DataFrame,
    players_matching: list[dict]
) -> list[dict]:
    """
    Convierte el DataFrame editado a lista de estadísticas de jugador.
    
    Args:
        df: DataFrame editado
        players_matching: Lista con información de matching
    
    Returns:
        Lista de diccionarios con estadísticas procesadas
    """
    results = []
    
    for idx, row in df.iterrows():
        if idx < len(players_matching):
            player_match = players_matching[idx]
        else:
            continue
        
        stats = {
            "minutes": row.get("MIN"),
            "points": row.get("PTS"),
            "reb_total": row.get("REB"),
            "assists": row.get("AST"),
            "steals": row.get("STL"),
            "blocks": row.get("BLK"),
            "turnovers": row.get("TO"),
            "fouls": row.get("PF"),
            "fg_made": row.get("FGM"),
            "fg_att": row.get("FGA"),
            "fg3_made": row.get("3PM"),
            "fg3_att": row.get("3PA"),
            "ft_made": row.get("FTM"),
            "ft_att": row.get("FTA"),
            "plus_minus": row.get("+/-"),
        }
        
        # Calcular porcentajes
        if stats.get("fg_att") and stats["fg_att"] > 0:
            stats["fg_pct"] = (stats["fg_made"] or 0) / stats["fg_att"] * 100
        if stats.get("fg3_att") and stats["fg3_att"] > 0:
            stats["fg3_pct"] = (stats["fg3_made"] or 0) / stats["fg3_att"] * 100
        if stats.get("ft_att") and stats["ft_att"] > 0:
            stats["ft_pct"] = (stats["ft_made"] or 0) / stats["ft_att"] * 100
        
        # Limpiar None/NaN
        stats = {k: (None if pd.isna(v) else v) for k, v in stats.items()}
        
        results.append({
            "raw_name": player_match.get("raw_name", row.get("Jugador")),
            "number": row.get("#"),
            "is_starter": row.get("Titular", False),
            "action": player_match.get("action", "create_new"),
            "matched_player_id": player_match.get("matched_player_id"),
            "matched_player_name": player_match.get("matched_player_name"),
            "stats": stats
        })
    
    return results
