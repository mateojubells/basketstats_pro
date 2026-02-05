"""
BasketStats Pro - Staging Area (Zona de Revisión)
=================================================
Pantalla crítica para validación y matching de datos antes de guardar.
"""

import streamlit as st
import pandas as pd
from datetime import date
from config.settings import settings
from database import (
    teams_repository, 
    players_repository, 
    games_repository, 
    player_stats_repository
)
from matching import fuzzy_matcher
from utils import clean_stats_dict, determine_outcome, format_result


def render_staging_page():
    """
    Renderiza la Staging Area para validación de datos.
    """
    st.title("✅ Zona de Revisión")
    st.markdown("Revisa y valida los datos extraídos antes de guardarlos")
    
    # Info inicial
    st.info(
        "📌 **Importante:** El modelo de IA no siempre distingue si tu equipo es el local o visitante. "
        "Por eso deberás seleccionar manualmente **cuál es tu equipo** en cada partido."
    )
    
    # Verificar que hay datos en staging
    staging_data = st.session_state.get("staging_data")
    
    if not staging_data:
        st.warning("No hay datos para revisar. Por favor, carga archivos primero.")
        if st.button("📤 Ir a Cargar Datos"):
            st.session_state.current_page = "upload"
            st.rerun()
        return
    
    games = staging_data.get("games", [])
    
    if not games:
        st.warning("No se encontraron partidos en los datos cargados")
        return
    
    st.info(f"📊 Se encontraron **{len(games)} partido(s)** para revisar")
    
    # Procesar cada partido
    for game_idx, game in enumerate(games):
        render_game_staging(game_idx, game, staging_data)
    
    st.divider()
    
    # Botones de acción final
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("❌ Cancelar", use_container_width=True, key="btn_cancel"):
            del st.session_state.staging_data
            st.session_state.current_page = "upload"
            st.rerun()
    
    with col2:
        if st.button("💾 Guardar Todo", type="primary", use_container_width=True, key="btn_save"):
            save_all_staged_data(staging_data)
    
    with col3:
        if st.button("🔄 Reprocesar", use_container_width=True, key="btn_reprocess"):
            st.session_state.current_page = "upload"
            st.rerun()


def render_game_staging(game_idx: int, game: dict, staging_data: dict):
    """
    Renderiza la sección de staging para un partido específico.
    """
    user_id = staging_data.get("user_id") or settings.app.default_user_id
    
    with st.expander(
        f"🏀 Partido {game_idx + 1}: {game.get('team_name', 'Equipo')} vs "
        f"{game.get('opponent_name', 'Rival')} - {game.get('game_date', 'Sin fecha')}",
        expanded=True
    ):
        # Información del partido
        st.subheader("📅 Información del Partido")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            game_date = st.date_input(
                "Fecha",
                value=game.get("game_date", date.today()),
                key=f"game_date_{game_idx}"
            )
            game["game_date"] = game_date
        
        with col2:
            team_score = st.number_input(
                "Puntos Mi Equipo",
                min_value=0,
                value=game.get("team_score") or 0,
                key=f"team_score_{game_idx}"
            )
            game["team_score"] = team_score if team_score > 0 else None
        
        with col3:
            opponent_score = st.number_input(
                "Puntos Rival",
                min_value=0,
                value=game.get("opponent_score") or 0,
                key=f"opp_score_{game_idx}"
            )
            game["opponent_score"] = opponent_score if opponent_score > 0 else None
        
        with col4:
            if team_score and opponent_score:
                outcome = determine_outcome(team_score, opponent_score)
                result = format_result(team_score, opponent_score)
                emoji = "✅" if outcome == "W" else "❌"
                st.metric("Resultado", f"{emoji} {result}")
        
        st.divider()
        
        # Selector de equipos
        st.subheader("🔄 Asignación de Equipos")
        
        render_team_assignment(game_idx, game, user_id)
        
        st.divider()
        
        # Estadísticas de Mi Equipo
        st.subheader(f"👥 Jugadores de Mi Equipo")
        
        my_team_id = game.get("my_team_id")
        
        if my_team_id:
            updated_players = render_player_section(
                game_idx, 
                game.get("players", []), 
                my_team_id,
                "team"
            )
            game["players"] = updated_players
        else:
            st.warning("Selecciona tu equipo arriba para hacer matching de jugadores")
        
        # Estadísticas del Rival (si hay)
        if game.get("opponent_players"):
            st.divider()
            st.subheader(f"🆚 Jugadores del Rival")
            
            opponent_team_id = game.get("opponent_team_id")
            
            if opponent_team_id:
                updated_opp = render_player_section(
                    game_idx,
                    game.get("opponent_players", []),
                    opponent_team_id,
                    "opponent"
                )
                game["opponent_players"] = updated_opp
            else:
                st.info("Crea o selecciona el equipo rival para hacer matching")


def render_team_assignment(game_idx: int, game: dict, user_id: str):
    """
    Renderiza el selector de asignación de equipos.
    Permite seleccionar cuál es MI equipo (local o visitante).
    """
    st.markdown("### 👥 ¿Cuál es tu equipo?")
    st.caption("Selecciona cuál de los dos equipos es el tuyo. Los datos se reorganizarán automáticamente.")
    
    # Obtener equipos disponibles
    my_teams = teams_repository.get_my_teams(user_id)
    all_teams = teams_repository.get_user_teams(user_id)
    
    my_team_options = {t["name"]: t["id"] for t in my_teams}
    all_team_options = {t["name"]: t["id"] for t in all_teams}
    
    # Mostrar los dos equipos encontrados en el PDF
    team_a_name = game.get("team_name", "Equipo A")
    team_b_name = game.get("opponent_name", "Equipo B")
    
    st.info(f"📄 Se encontraron dos equipos en el PDF:\n1. **{team_a_name}**\n2. **{team_b_name}**")
    
    # Selector principal: ¿cuál es MI equipo?
    which_team = st.radio(
        "Selecciona cuál es tu equipo:",
        options=[team_a_name, team_b_name],
        key=f"which_team_{game_idx}",
        help="Selecciona si tu equipo es el que aparece como 'Equipo A' o 'Equipo B' en el PDF"
    )
    
    st.divider()
    
    # Intercambiar datos si el usuario selecciona el segundo equipo
    if which_team == team_b_name:
        # Intercambiar nombres de equipos y puntajes
        game["team_name"], game["opponent_name"] = game["opponent_name"], game["team_name"]
        game["players"], game["opponent_players"] = game["opponent_players"], game["players"]
        if game.get("team_score") is not None and game.get("opponent_score") is not None:
            game["team_score"], game["opponent_score"] = game["opponent_score"], game["team_score"]
    
    # Ahora rendericemos los selectores de equipos
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🏀 MI EQUIPO**")
        
        # Selector de mi equipo
        if my_team_options:
            selected_my_team = st.selectbox(
                "Seleccionar mi equipo",
                options=list(my_team_options.keys()),
                key=f"my_team_select_{game_idx}",
                label_visibility="collapsed",
                help="Selecciona de tus equipos registrados"
            )
            game["my_team_id"] = my_team_options[selected_my_team]
            st.success(f"✓ {selected_my_team}")
        else:
            st.warning("⚠️ No hay equipos registrados. Ve a 'Mis Equipos' para crear uno.")
    
    with col2:
        st.markdown("**🆚 EQUIPO RIVAL**")
        
        # Opciones para rival: existente o crear nuevo
        rival_action = st.radio(
            "¿Qué hacer con el rival?",
            ["Seleccionar existente", "Crear nuevo"],
            key=f"rival_action_{game_idx}",
            horizontal=True,
            label_visibility="collapsed"
        )
        
        if rival_action == "Seleccionar existente":
            opponent_teams = [t for t in all_teams if not t.get("is_my_team")]
            if opponent_teams:
                opp_options = {t["name"]: t["id"] for t in opponent_teams}
                selected_opponent = st.selectbox(
                    "Seleccionar rival",
                    options=list(opp_options.keys()),
                    key=f"opp_team_select_{game_idx}",
                    label_visibility="collapsed"
                )
                game["opponent_team_id"] = opp_options[selected_opponent]
                st.success(f"✓ {selected_opponent}")
            else:
                st.info("No hay rivales registrados")
                rival_action = "Crear nuevo"
        
        if rival_action == "Crear nuevo":
            new_rival_name = st.text_input(
                "Nombre del rival",
                value=game.get("opponent_name", ""),
                key=f"new_rival_{game_idx}",
                label_visibility="collapsed",
                placeholder="Ej: Barcelona, Real Madrid..."
            )
            if new_rival_name:
                game["new_rival_name"] = new_rival_name
                game["opponent_team_id"] = None
                st.success(f"✓ Se creará: {new_rival_name}")
            else:
                st.warning("Ingresa un nombre para el rival")
                game["opponent_team_id"] = None


def render_player_section(
    game_idx: int, 
    players: list[dict], 
    team_id: int,
    section: str
) -> list[dict]:
    """
    Renderiza la sección de jugadores con matching y editor.
    """
    # Obtener jugadores del equipo
    existing_players = players_repository.get_team_players(team_id)
    
    candidates = [
        {"id": p["id"], "name": p["name"], "number": p.get("number")}
        for p in existing_players
    ]
    
    # Preparar datos para el editor
    rows = []
    matching_info = []
    
    for player in players:
        # Hacer matching
        raw_name = player.get("raw_name", "")
        number = player.get("number")
        
        best_match = fuzzy_matcher.find_best_match(raw_name, number, candidates)
        suggestions = fuzzy_matcher.get_suggestions(raw_name, candidates, limit=5)
        
        rows.append({
            "Acción": "✅ Match" if best_match.confidence >= 75 else "➕ Nuevo",
            "PDF_Nombre": raw_name,
            "DB_Match": best_match.matched_name or "(Crear nuevo)",
            "Confianza": f"{best_match.confidence:.0f}%",
            "Titular": player.get("is_starter", False),
            "MIN": player.get("stats", {}).get("minutes"),
            "PTS": player.get("stats", {}).get("points"),
            "REB": player.get("stats", {}).get("reb_total"),
            "AST": player.get("stats", {}).get("assists"),
            "STL": player.get("stats", {}).get("steals"),
            "BLK": player.get("stats", {}).get("blocks"),
            "TO": player.get("stats", {}).get("turnovers"),
            "PF": player.get("stats", {}).get("fouls"),
        })
        
        matching_info.append({
            "best_match": best_match,
            "suggestions": suggestions,
            "original": player
        })
    
    df = pd.DataFrame(rows)
    
    # Editor de datos
    edited_df = st.data_editor(
        df,
        column_config={
            "Acción": st.column_config.TextColumn("Acción", disabled=True),
            "PDF_Nombre": st.column_config.TextColumn("Nombre PDF", disabled=True),
            "DB_Match": st.column_config.TextColumn("Match DB", disabled=True),
            "Confianza": st.column_config.TextColumn("Conf.", disabled=True),
            "Titular": st.column_config.CheckboxColumn("Tit."),
            "MIN": st.column_config.NumberColumn("MIN", min_value=0, max_value=60),
            "PTS": st.column_config.NumberColumn("PTS", min_value=0),
            "REB": st.column_config.NumberColumn("REB", min_value=0),
            "AST": st.column_config.NumberColumn("AST", min_value=0),
            "STL": st.column_config.NumberColumn("STL", min_value=0),
            "BLK": st.column_config.NumberColumn("BLK", min_value=0),
            "TO": st.column_config.NumberColumn("TO", min_value=0),
            "PF": st.column_config.NumberColumn("PF", min_value=0, max_value=6),
        },
        use_container_width=True,
        hide_index=True,
        key=f"stats_editor_{game_idx}_{section}",
        height=400
    )
    
    # Selector de matching manual
    with st.expander("🔗 Ajustar Matching de Jugadores", expanded=False):
        updated_players = []
        
        for idx, (info, row) in enumerate(zip(matching_info, edited_df.itertuples())):
            col1, col2 = st.columns([2, 3])
            
            with col1:
                st.text(f"📝 {info['original'].get('raw_name', '')}")
            
            with col2:
                # Opciones de matching
                options = ["➕ Crear nuevo jugador"]
                option_values = [("create_new", None, None)]
                
                for sug in info["suggestions"]:
                    opt = f"🔗 {sug.matched_name} ({sug.confidence:.0f}%)"
                    options.insert(-1, opt)
                    option_values.insert(-1, ("match", sug.matched_id, sug.matched_name))
                
                # Pre-seleccionar
                default_idx = 0
                if info["best_match"].confidence >= 75:
                    for i, (action, mid, _) in enumerate(option_values):
                        if mid == info["best_match"].matched_id:
                            default_idx = i
                            break
                else:
                    default_idx = len(options) - 1
                
                selected = st.selectbox(
                    "Match",
                    options=options,
                    index=default_idx,
                    key=f"match_{game_idx}_{section}_{idx}",
                    label_visibility="collapsed"
                )
                
                selected_idx = options.index(selected)
                action, matched_id, matched_name = option_values[selected_idx]
            
            # Actualizar jugador
            updated_player = info["original"].copy()
            updated_player["action"] = action
            updated_player["matched_player_id"] = matched_id
            updated_player["matched_player_name"] = matched_name
            updated_player["is_starter"] = row.Titular
            
            # Preservar todos los stats originales del LLM, actualizar solo los editables
            original_stats = info["original"].copy()  # Todos los campos del LLM
            
            # Actualizar solo los campos que el usuario puede editar
            if pd.notna(row.MIN):
                original_stats["minutes"] = row.MIN
            if pd.notna(row.PTS):
                original_stats["points"] = row.PTS
            if pd.notna(row.REB):
                original_stats["reb_total"] = row.REB
            if pd.notna(row.AST):
                original_stats["assists"] = row.AST
            if pd.notna(row.STL):
                original_stats["steals"] = row.STL
            if pd.notna(row.BLK):
                original_stats["blocks"] = row.BLK
            if pd.notna(row.TO):
                original_stats["turnovers"] = row.TO
            if pd.notna(row.PF):
                original_stats["fouls"] = row.PF
            
            # Asignar todos los stats (no anidados)
            updated_player.update(original_stats)
            
            updated_players.append(updated_player)
        
        return updated_players
    
    # Si no se abre el expander, retornar con datos actualizados del editor
    updated_players = []
    for idx, (info, row) in enumerate(zip(matching_info, edited_df.itertuples())):
        updated_player = info["original"].copy()
        
        # Usar el best match por defecto
        if info["best_match"].confidence >= 75:
            updated_player["action"] = "match"
            updated_player["matched_player_id"] = info["best_match"].matched_id
            updated_player["matched_player_name"] = info["best_match"].matched_name
        else:
            updated_player["action"] = "create_new"
            updated_player["matched_player_id"] = None
            updated_player["matched_player_name"] = None
        
        updated_player["is_starter"] = row.Titular
        
        # Preservar todos los stats originales, actualizar solo los editables
        if pd.notna(row.MIN):
            updated_player["minutes"] = row.MIN
        if pd.notna(row.PTS):
            updated_player["points"] = row.PTS
        if pd.notna(row.REB):
            updated_player["reb_total"] = row.REB
        if pd.notna(row.AST):
            updated_player["assists"] = row.AST
        if pd.notna(row.STL):
            updated_player["steals"] = row.STL
        if pd.notna(row.BLK):
            updated_player["blocks"] = row.BLK
        if pd.notna(row.TO):
            updated_player["turnovers"] = row.TO
        if pd.notna(row.PF):
            updated_player["fouls"] = row.PF
        
        updated_players.append(updated_player)
    
    return updated_players


def save_all_staged_data(staging_data: dict):
    """
    Guarda todos los datos de la staging area en la base de datos.
    """
    user_id = staging_data.get("user_id")
    games = staging_data.get("games", [])
    
    saved_count = 0
    errors = []
    
    progress = st.progress(0)
    status = st.empty()
    
    for idx, game in enumerate(games):
        status.text(f"Guardando partido {idx + 1} de {len(games)}...")
        
        try:
            # 1. Crear/obtener equipo rival si es necesario
            opponent_team_id = game.get("opponent_team_id")
            
            if not opponent_team_id and game.get("new_rival_name"):
                # Usar get_or_create para evitar duplicados
                new_team, was_created = teams_repository.get_or_create(
                    user_id=user_id,
                    name=game["new_rival_name"],
                    is_my_team=False
                )
                opponent_team_id = new_team["id"]
            
            # 2. Verificar si el partido ya existe
            my_team_id = game.get("my_team_id")
            game_date = game.get("game_date")
            
            existing_game = games_repository.find_duplicate(
                team_id=my_team_id,
                opponent_team_id=opponent_team_id,
                game_date=game_date
            )
            
            if existing_game:
                st.warning(
                    f"⚠️ Ya existe un partido el {game_date} contra ese rival. "
                    f"Se omitirá para no duplicar."
                )
                continue
            
            # 3. Crear el partido
            team_score = game.get("team_score")
            opp_score = game.get("opponent_score")
            
            result_score = None
            outcome = None
            
            if team_score and opp_score:
                result_score = format_result(team_score, opp_score)
                outcome = determine_outcome(team_score, opp_score)
            
            new_game = games_repository.create_game(
                user_id=user_id,
                team_id=my_team_id,
                game_date=game_date,
                opponent_team_id=opponent_team_id,
                result_score=result_score,
                outcome=outcome
            )
            
            game_id = new_game["id"]
            
            # 4. Guardar estadísticas de mi equipo
            for player in game.get("players", []):
                save_player_stats(player, game_id, my_team_id)
            
            # 5. Guardar estadísticas del rival
            if opponent_team_id and game.get("opponent_players"):
                for player in game.get("opponent_players", []):
                    save_player_stats(player, game_id, opponent_team_id)
            
            saved_count += 1
            
        except Exception as e:
            errors.append(f"Partido {idx + 1}: {str(e)}")
        
        progress.progress((idx + 1) / len(games))
    
    # Mostrar resultados
    progress.empty()
    status.empty()
    
    if saved_count > 0:
        st.success(f"✅ Se guardaron {saved_count} partido(s) correctamente")
    
    if errors:
        st.error("Se produjeron algunos errores:")
        for error in errors:
            st.warning(f"• {error}")
    
    # Limpiar staging y redirigir
    if saved_count > 0:
        del st.session_state.staging_data
        
        if st.button("📊 Ver Partidos", type="primary"):
            st.session_state.current_page = "game_view"
            st.rerun()


def save_player_stats(player: dict, game_id: int, team_id: int):
    """
    Guarda las estadísticas de un jugador.
    """
    # Obtener o crear jugador
    if player.get("action") == "match" and player.get("matched_player_id"):
        player_id = player["matched_player_id"]
    else:
        # Crear nuevo jugador
        new_player = players_repository.create_player(
            team_id=team_id,
            name=player.get("raw_name", "Desconocido"),
            number=player.get("number")
        )
        player_id = new_player["id"]
    
    # Verificar si ya existen stats para este jugador en este partido
    existing = player_stats_repository.check_existing_stats(game_id, player_id)
    
    if existing:
        return  # No duplicar
    
    # Limpiar stats
    stats = clean_stats_dict(player.get("stats", {}))
    
    # Guardar
    player_stats_repository.create_player_stats(
        game_id=game_id,
        player_id=player_id,
        stats=stats,
        is_starter=player.get("is_starter", False)
    )
