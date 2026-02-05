"""
BasketStats Pro - Página de Carga de Datos
===========================================
Ingesta de archivos PDF y CSV con extracción inteligente.
"""

import streamlit as st
from datetime import date
from config.settings import settings
from database import teams_repository
from extraction import pdf_extractor, csv_extractor, llm_processor


def render_upload_page():
    """
    Renderiza la página de carga de datos.
    """
    st.title("📤 Cargar Estadísticas")
    st.markdown("Sube archivos PDF o CSV con las hojas de estadísticas de tus partidos")
    
    # Aviso importante sobre selección de equipo
    st.warning(
        "⚠️ **Nota importante:** Cuando cargues los datos, deberás indicar cuál es tu equipo "
        "en la zona de revisión, ya que el modelo no siempre detecta si eres local o visitante. "
        "Esto es completamente normal para PDFs de terceros."
    )
    
    user_id = st.session_state.get("user_id") or settings.app.default_user_id
    
    # Verificar que hay un equipo seleccionado
    current_team_id = st.session_state.get("current_team_id")
    current_team_name = st.session_state.get("current_team_name")
    
    if not current_team_id:
        st.warning("⚠️ Por favor, selecciona un equipo en la barra lateral primero")
        
        # Mostrar equipos disponibles
        my_teams = teams_repository.get_my_teams(user_id)
        
        if my_teams:
            st.info("Equipos disponibles:")
            for team in my_teams:
                if st.button(f"🏀 {team['name']}", key=f"select_{team['id']}"):
                    st.session_state.current_team_id = team["id"]
                    st.session_state.current_team_name = team["name"]
                    st.rerun()
        else:
            st.info("👆 Primero crea un equipo en 'Mis Equipos'")
        return
    
    st.info(f"📍 Cargando datos para: **{current_team_name}**")
    
    # Tabs para diferentes métodos de carga
    tab1, tab2 = st.tabs(["📄 Desde PDF", "📊 Desde CSV/Excel"])
    
    with tab1:
        render_pdf_upload(user_id, current_team_id)
    
    with tab2:
        render_csv_upload(user_id, current_team_id)


def render_pdf_upload(user_id: int, team_id: int):
    """
    Renderiza la sección de carga de PDFs.
    """
    st.subheader("Cargar desde PDF")
    
    st.markdown("""
    **Formatos soportados:**
    - PDF con tablas de estadísticas de partido
    - PDFs multipágina (varios partidos en un documento)
    - Múltiples archivos PDF a la vez
    
    **Tips:**
    - Los nombres con `*` se marcarán como titulares
    - Se extraerán datos de ambos equipos si están disponibles
    """)
    
    # Uploader
    uploaded_files = st.file_uploader(
        "Arrastra tus archivos PDF aquí",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader"
    )
    
    if not uploaded_files:
        return
    
    st.success(f"📁 {len(uploaded_files)} archivo(s) cargado(s)")
    
    # Opciones adicionales
    with st.expander("⚙️ Opciones de extracción", expanded=False):
        game_date = st.date_input(
            "Fecha del partido (si no está en el PDF)",
            value=date.today(),
            key="pdf_game_date"
        )
        
        extract_opponent = st.checkbox(
            "Intentar extraer datos del rival",
            value=True,
            help="El sistema buscará estadísticas del equipo rival si están disponibles"
        )
    
    # Botón de procesamiento
    if st.button("🚀 Procesar PDFs", type="primary", use_container_width=True):
        process_pdf_files(
            uploaded_files, 
            user_id, 
            team_id, 
            game_date if game_date else date.today(),
            extract_opponent
        )


def process_pdf_files(
    files, 
    user_id: int, 
    team_id: int, 
    default_date: date,
    extract_opponent: bool
):
    """
    Procesa los archivos PDF cargados.
    """
    all_extracted_data = []
    
    with st.spinner("📑 Extrayendo contenido de los PDFs..."):
        progress = st.progress(0)
        
        for idx, file in enumerate(files):
            try:
                # Extraer texto del PDF
                content = pdf_extractor.extract_from_bytes(file.read())
                
                st.write(f"✅ **{file.name}**: {pdf_extractor.get_page_count()} páginas, "
                        f"{pdf_extractor.get_table_count()} tablas encontradas")
                
                all_extracted_data.append({
                    "file_name": file.name,
                    "content": content,
                    "pages": pdf_extractor.get_page_count(),
                    "tables": pdf_extractor.get_table_count()
                })
                
            except Exception as e:
                st.error(f"❌ Error procesando {file.name}: {e}")
            
            progress.progress((idx + 1) / len(files))
    
    if not all_extracted_data:
        st.error("No se pudo extraer contenido de ningún archivo")
        return
    
    # Combinar todo el contenido
    combined_content = "\n\n".join([
        f"=== ARCHIVO: {d['file_name']} ===\n{d['content']}"
        for d in all_extracted_data
    ])
    
    # Procesar con LLM
    with st.spinner("🤖 Analizando contenido con IA..."):
        try:
            extracted = llm_processor.extract_stats_from_text(combined_content)
            
            # Validar extracción
            is_valid, errors = llm_processor.validate_extraction(extracted)
            
            if not is_valid:
                st.error("Error en la extracción:")
                for error in errors:
                    st.warning(f"• {error}")
                
                # Mostrar contenido raw para debug
                with st.expander("🐛 Contenido extraído (debug)", expanded=False):
                    st.text(combined_content[:5000])
                return
            
            # Guardar datos extraídos en session_state para la Staging Area
            games_data = extracted.get("games", [])
            
            if not games_data:
                st.warning("No se encontraron partidos en los documentos")
                return
            
            st.success(f"✅ Se extrajeron {len(games_data)} partido(s)")
            
            # Preparar datos para staging
            staging_data = prepare_staging_data(
                games_data, 
                user_id, 
                team_id, 
                default_date
            )
            
            st.session_state.staging_data = staging_data
            st.session_state.current_page = "staging"
            st.rerun()
            
        except Exception as e:
            st.error(f"Error procesando con IA: {e}")
            
            with st.expander("🐛 Contenido extraído (debug)", expanded=False):
                st.text(combined_content[:5000])


def render_csv_upload(user_id: int, team_id: int):
    """
    Renderiza la sección de carga de CSV/Excel.
    """
    st.subheader("Cargar desde CSV/Excel")
    
    st.markdown("""
    **Formatos soportados:**
    - CSV (separado por comas, punto y coma, o tabulador)
    - Excel (.xlsx, .xls)
    
    **Columnas reconocidas automáticamente:**
    - Nombre/Player, Dorsal/Number
    - MIN, PTS, REB, AST, STL, BLK, TO, PF
    - FGM/FGA, 3PM/3PA, FTM/FTA
    """)
    
    # Uploader
    uploaded_files = st.file_uploader(
        "Arrastra tus archivos CSV/Excel aquí",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
        key="csv_uploader"
    )
    
    if not uploaded_files:
        return
    
    st.success(f"📁 {len(uploaded_files)} archivo(s) cargado(s)")
    
    # Opciones
    game_date = st.date_input(
        "Fecha del partido",
        value=date.today(),
        key="csv_game_date"
    )
    
    # Botón de procesamiento
    if st.button("🚀 Procesar Archivos", type="primary", key="process_csv", use_container_width=True):
        process_csv_files(files=uploaded_files, user_id=user_id, team_id=team_id, default_date=game_date)


def process_csv_files(files, user_id: int, team_id: int, default_date: date):
    """
    Procesa los archivos CSV/Excel cargados.
    """
    all_data = []
    
    with st.spinner("📊 Procesando archivos..."):
        for file in files:
            try:
                df = csv_extractor.extract_from_bytes(
                    file.read(), 
                    file.name
                )
                
                st.write(f"✅ **{file.name}**: {len(df)} filas, {len(df.columns)} columnas")
                
                # Detectar columnas
                detected = csv_extractor.detect_stat_columns()
                st.caption(f"Columnas detectadas: {list(detected.values())}")
                
                all_data.append({
                    "file_name": file.name,
                    "dataframe": df,
                    "columns": list(df.columns),
                    "detected": detected
                })
                
            except Exception as e:
                st.error(f"❌ Error procesando {file.name}: {e}")
    
    if not all_data:
        st.error("No se pudo procesar ningún archivo")
        return
    
    # Procesar con LLM para estructurar
    combined_text = ""
    for data in all_data:
        combined_text += f"\n=== ARCHIVO: {data['file_name']} ===\n"
        combined_text += f"COLUMNAS: {', '.join(data['columns'])}\n"
        combined_text += data['dataframe'].to_string(index=False)
        combined_text += "\n\n"
    
    with st.spinner("🤖 Estructurando datos con IA..."):
        try:
            extracted = llm_processor.extract_stats_from_text(combined_text)
            
            games_data = extracted.get("games", [])
            
            if not games_data:
                st.warning("No se pudieron estructurar los datos")
                return
            
            st.success(f"✅ Datos estructurados correctamente")
            
            # Preparar para staging
            staging_data = prepare_staging_data(
                games_data, 
                user_id, 
                team_id, 
                default_date
            )
            
            st.session_state.staging_data = staging_data
            st.session_state.current_page = "staging"
            st.rerun()
            
        except Exception as e:
            st.error(f"Error procesando datos: {e}")


def prepare_staging_data(
    games_data: list[dict], 
    user_id: int, 
    team_id: int,
    default_date: date
) -> dict:
    """
    Prepara los datos extraídos para la Staging Area.
    """
    from utils import parse_date
    
    prepared_games = []
    
    for game in games_data:
        # Parsear fecha
        game_date = parse_date(game.get("game_date"))
        if not game_date:
            game_date = default_date
        
        # Preparar jugadores del equipo
        players = []
        for player in game.get("players", []):
            players.append({
                "raw_name": player.get("name", "Desconocido"),
                "number": player.get("number"),
                "is_starter": player.get("is_starter", False),
                "stats": {k: v for k, v in player.items() 
                         if k not in ["name", "number", "is_starter"]},
                "action": "create_new",
                "matched_player_id": None,
                "matched_player_name": None
            })
        
        # Preparar jugadores del rival
        opponent_players = []
        for player in game.get("opponent_players", []):
            opponent_players.append({
                "raw_name": player.get("name", "Desconocido"),
                "number": player.get("number"),
                "is_starter": player.get("is_starter", False),
                "stats": {k: v for k, v in player.items() 
                         if k not in ["name", "number", "is_starter"]},
                "action": "create_new",
                "matched_player_id": None,
                "matched_player_name": None
            })
        
        prepared_games.append({
            "team_name": game.get("team_name", "Mi Equipo"),
            "opponent_name": game.get("opponent_name"),
            "game_date": game_date,
            "team_score": game.get("team_score"),
            "opponent_score": game.get("opponent_score"),
            "players": players,
            "opponent_players": opponent_players,
            "is_my_team_confirmed": False,
            "my_team_id": team_id
        })
    
    return {
        "user_id": user_id,
        "default_team_id": team_id,
        "games": prepared_games
    }
