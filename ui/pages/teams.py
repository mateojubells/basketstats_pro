"""
BasketStats Pro - Página de Equipos
====================================
Gestión de equipos y jugadores.
"""

import streamlit as st
from config.settings import settings
from database import teams_repository, players_repository


def render_teams_page():
    """
    Renderiza la página de gestión de equipos.
    """
    st.title("🏀 Mis Equipos")
    st.markdown("Gestiona tus equipos y jugadores")
    
    user_id = st.session_state.get("user_id") or settings.app.default_user_id
    
    # Tabs para diferentes secciones
    tab1, tab2, tab3 = st.tabs(["📋 Mis Equipos", "➕ Nuevo Equipo", "👥 Jugadores"])
    
    with tab1:
        render_teams_list(user_id)
    
    with tab2:
        render_create_team_form(user_id)
    
    with tab3:
        render_players_management(user_id)


def render_teams_list(user_id: int):
    """
    Renderiza la lista de equipos del usuario.
    """
    st.subheader("Lista de Equipos")
    
    try:
        # Mis equipos
        my_teams = teams_repository.get_my_teams(user_id)
        
        if my_teams:
            st.markdown("### 🏆 Mis Equipos")
            
            for team in my_teams:
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"**🏀 {team['name']}**")
                        # Contar jugadores
                        players = players_repository.get_team_players(team["id"])
                        st.caption(f"{len(players)} jugadores registrados")
                    
                    with col2:
                        if st.button("👁️ Ver", key=f"view_team_{team['id']}"):
                            st.session_state.viewing_team_id = team["id"]
                            st.session_state.current_team_id = team["id"]
                            st.session_state.current_team_name = team["name"]
                    
                    with col3:
                        if st.button("🗑️", key=f"del_team_{team['id']}"):
                            if st.session_state.get(f"confirm_del_{team['id']}"):
                                teams_repository.delete(team["id"])
                                st.success(f"Equipo '{team['name']}' eliminado")
                                st.rerun()
                            else:
                                st.session_state[f"confirm_del_{team['id']}"] = True
                                st.warning("Haz clic de nuevo para confirmar")
                
                st.divider()
        else:
            st.info("👆 Aún no tienes equipos. Crea uno en la pestaña 'Nuevo Equipo'")
        
        # Equipos rivales
        opponent_teams = teams_repository.get_opponent_teams(user_id)
        
        if opponent_teams:
            with st.expander(f"🆚 Equipos Rivales ({len(opponent_teams)})", expanded=False):
                for team in opponent_teams:
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"• {team['name']}")
                    
                    with col2:
                        if st.button("🗑️", key=f"del_opp_{team['id']}"):
                            teams_repository.delete(team["id"])
                            st.rerun()
    
    except Exception as e:
        st.error(f"Error cargando equipos: {e}")


def render_create_team_form(user_id: int):
    """
    Renderiza el formulario para crear un nuevo equipo.
    """
    st.subheader("Crear Nuevo Equipo")
    
    with st.form("create_team_form"):
        team_name = st.text_input(
            "Nombre del Equipo",
            placeholder="Ej: Lakers U18"
        )
        
        is_my_team = st.checkbox(
            "Es mi equipo (marcar para seguimiento)",
            value=True,
            help="Marca esta opción si es tu equipo principal para análisis"
        )
        
        submitted = st.form_submit_button("Crear Equipo", use_container_width=True)
        
        if submitted:
            if not team_name:
                st.error("El nombre del equipo es obligatorio")
            else:
                try:
                    # Verificar si ya existe
                    existing = teams_repository.find_by_name(user_id, team_name)
                    
                    if existing:
                        st.warning(f"Ya existe un equipo con el nombre '{team_name}'")
                    else:
                        new_team = teams_repository.create_team(
                            user_id=user_id,
                            name=team_name,
                            is_my_team=is_my_team
                        )
                        st.success(f"✅ Equipo '{team_name}' creado correctamente")
                        
                        # Establecer como equipo actual si es "mi equipo"
                        if is_my_team:
                            st.session_state.current_team_id = new_team["id"]
                            st.session_state.current_team_name = team_name
                        
                        st.rerun()
                
                except Exception as e:
                    st.error(f"Error creando equipo: {e}")


def render_players_management(user_id: int):
    """
    Renderiza la gestión de jugadores.
    """
    st.subheader("Gestión de Jugadores")
    
    # Selector de equipo
    my_teams = teams_repository.get_my_teams(user_id)
    
    if not my_teams:
        st.warning("Primero debes crear un equipo")
        return
    
    team_options = {team["name"]: team["id"] for team in my_teams}
    
    selected_team_name = st.selectbox(
        "Selecciona el equipo",
        options=list(team_options.keys()),
        key="players_team_selector"
    )
    
    if not selected_team_name:
        return
    
    team_id = team_options[selected_team_name]
    
    # Lista de jugadores
    st.markdown(f"### 👥 Jugadores de {selected_team_name}")
    
    try:
        players = players_repository.get_team_players(team_id)
        
        if players:
            # Mostrar en tabla editable
            import pandas as pd
            
            players_df = pd.DataFrame([
                {
                    "ID": p["id"],
                    "Dorsal": p.get("number", ""),
                    "Nombre": p["name"]
                }
                for p in players
            ])
            
            edited_df = st.data_editor(
                players_df,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", disabled=True),
                    "Dorsal": st.column_config.NumberColumn("Dorsal", min_value=0, max_value=99),
                    "Nombre": st.column_config.TextColumn("Nombre")
                },
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                key="players_editor"
            )
            
            # Detectar cambios
            if st.button("💾 Guardar Cambios", key="save_players"):
                for idx, row in edited_df.iterrows():
                    player_id = row["ID"]
                    players_repository.update(player_id, {
                        "number": row["Dorsal"] if pd.notna(row["Dorsal"]) else None,
                        "name": row["Nombre"]
                    })
                st.success("Jugadores actualizados")
                st.rerun()
        else:
            st.info("No hay jugadores en este equipo")
    
    except Exception as e:
        st.error(f"Error cargando jugadores: {e}")
    
    # Agregar nuevo jugador
    st.markdown("### ➕ Agregar Jugador")
    
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col1:
        new_number = st.number_input(
            "Dorsal",
            min_value=0,
            max_value=99,
            value=0,
            key="new_player_number"
        )
    
    with col2:
        new_name = st.text_input(
            "Nombre del Jugador",
            placeholder="Ej: Juan Pérez",
            key="new_player_name"
        )
    
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Agregar", key="add_player_btn"):
            if new_name:
                try:
                    players_repository.create_player(
                        team_id=team_id,
                        name=new_name,
                        number=new_number if new_number > 0 else None
                    )
                    st.success(f"Jugador '{new_name}' agregado")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("El nombre es obligatorio")
    
    # Importar jugadores en lote
    with st.expander("📋 Importar varios jugadores", expanded=False):
        st.markdown("""
        Ingresa los jugadores uno por línea en formato:
        `Número, Nombre` o solo `Nombre`
        """)
        
        players_text = st.text_area(
            "Lista de jugadores",
            placeholder="23, Michael Jordan\n33, Scottie Pippen\nDennis Rodman",
            height=150,
            key="bulk_players"
        )
        
        if st.button("Importar", key="import_players_btn"):
            if players_text:
                lines = players_text.strip().split("\n")
                imported = 0
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    if "," in line:
                        parts = line.split(",", 1)
                        try:
                            number = int(parts[0].strip())
                            name = parts[1].strip()
                        except ValueError:
                            name = line
                            number = None
                    else:
                        name = line
                        number = None
                    
                    try:
                        players_repository.create_player(team_id, name, number)
                        imported += 1
                    except Exception:
                        pass
                
                st.success(f"Se importaron {imported} jugadores")
                st.rerun()
