# 🏀 BasketStats Pro v2.0

**Plataforma SaaS Completa de Análisis de Estadísticas de Baloncesto**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.53.1+-red)](https://streamlit.io/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-green)](https://supabase.com/)

Aplicación web moderna para gestionar, analizar y visualizar estadísticas de equipos de baloncesto con extracción inteligente desde PDFs/CSVs usando IA, autenticación segura y soporte multi-equipo.

## ✨ Características Principales

### 🔐 Autenticación & Multi-Tenancy
- ✅ Autenticación segura con Supabase Auth
- ✅ Soporte multi-equipo por usuario
- ✅ Selector global de equipo en sidebar
- ✅ Gestión de perfiles de usuario

### 📊 Ingesta Inteligente de Datos
- ✅ **Extracción de PDFs**: Detecta y extrae box scores automáticamente
- ✅ **Soporte CSV/Excel**: Identificación automática de columnas
- ✅ **PDFs Multipágina**: Procesa múltiples partidos en un documento
- ✅ **LLM Integration**: Ollama Local (Llama 3.2) para interpretación de datos complejos
- ✅ **Validación en Tiempo Real**: Detecta errores antes de guardar

### 🎯 Staging Area Inteligente
- ✅ Editor visual interactivo de datos
- ✅ **Smart Fuzzy Matching**: Coincidencia automática de nombres con RapidFuzz
- ✅ Asignación manual de equipos con interfaz clara
- ✅ Detección automática de duplicados
- ✅ Indicador de confianza de matching
- ✅ Validación de integridad relacional

### 📈 Análisis Comprehensivo
- ✅ **Vista de Partido**: Box score detallado, comparativas, gráficos Plotly
- ✅ **Vista de Temporada**: Líderes, tendencias, promedios acumulados
- ✅ **Vista de Jugador**: Estadísticas individuales, evolución temporal
- ✅ **Comparativas**: Rendimiento relativo entre equipos

## 🛠️ Stack Tecnológico

| Componente | Tecnología |
|------------|------------|
| **Frontend** | Streamlit 1.53.1 |
| **Backend/DB** | Supabase (PostgreSQL) |
| **Autenticación** | Supabase Auth (gotrue) |
| **AI/LLM** | Ollama Local (Llama 3.2) |
| **PDF Processing** | pdfplumber |
| **Data Processing** | Pandas, NumPy |
| **Fuzzy Matching** | RapidFuzz |
| **Visualización** | Plotly |
| **Runtime** | Python 3.11+ |

## 📁 Estructura del Proyecto

```
basketstats-pro/
├── app.py                      # Punto de entrada Streamlit
├── requirements.txt            # Dependencias Python
├── README.md                   # Documentación
├── .env.example               # Plantilla de configuración
├── .gitignore                 # Archivos ignorados en Git
│
├── auth/                      # Sistema de autenticación
│   ├── service.py             # Servicio Supabase Auth
│   └── session.py             # Manejo de sesiones Streamlit
│
├── config/                    # Configuración global
│   └── settings.py            # Variables y constantes
│
├── database/                  # Capa de persistencia
│   ├── models.py              # Esquema PostgreSQL
│   └── repository/
│       ├── base.py            # Clase base (CRUD)
│       ├── player_stats.py    # Estadísticas de jugadores
│       ├── games.py           # Gestión de partidos
│       ├── players.py         # Gestión de jugadores
│       ├── teams.py           # Gestión de equipos
│       └── users.py           # Gestión de usuarios
│
├── extraction/                # Pipeline de extracción
│   ├── pdf_extractor.py       # Extracción de PDFs
│   ├── csv_handler.py         # Procesamiento de CSVs
│   ├── llm_processor.py       # Procesamiento con Ollama (Llama 3.2)
│   ├── prompts.py             # Prompts optimizados para LLM
│   └── preprocessor.py        # Normalización de datos
│
├── matching/                  # Algoritmos de matching
│   ├── fuzzy_matcher.py       # Fuzzy matching con RapidFuzz
│   └── name_normalizer.py     # Normalización de nombres
│
├── utils/                     # Utilidades
│   ├── helpers.py             # Funciones auxiliares
│   ├── validators.py          # Validación de datos
│   ├── formatters.py          # Formateo de salida
│   └── constants.py           # Constantes globales
│
└── ui/                        # Interfaz de usuario
    ├── components/
    │   ├── sidebar.py         # Navegación principal
    │   ├── header.py          # Encabezado de páginas
    │   ├── charts.py          # Gráficos reutilizables
    │   └── forms.py           # Componentes de formulario
    │
    └── pages/
        ├── home.py            # Dashboard principal
        ├── upload.py          # Carga de archivos
        ├── staging.py         # Validación de datos
        ├── games.py           # Vista de partidos
        ├── game_view.py       # Detalle de partido
        ├── players.py         # Vista de jugadores
        ├── player_stats.py    # Estadísticas de jugador
        ├── season.py          # Vista de temporada
        └── settings.py        # Configuración de usuario
```

## 🚀 Instalación Rápida

### Requisitos Previos
- Python 3.11 o superior
- Git
- Cuenta en [Supabase](https://supabase.com) (gratis)
- [Ollama](https://ollama.ai) instalado localmente con el modelo `llama3.1`

### Pasos de Instalación

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/basketstats-pro.git
cd basketstats-pro

# 2. Crear y activar entorno virtual
python -m venv venv
.\venv\Scripts\activate          # Windows
# source venv/bin/activate        # macOS/Linux

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales (ver sección siguiente)

# 5. Ejecutar aplicación
streamlit run app.py
```

La aplicación estará disponible en: **http://localhost:8501**

## ⚙️ Configuración

### 1. Configurar Supabase

1. Crea un proyecto en [supabase.com](https://supabase.com)
2. En tu proyecto, ve a Settings → API
3. Copia `Project URL` y `anon public key`

### 2. Configurar Ollama (LLM Local)

1. Instala [Ollama](https://ollama.ai) siguiendo las instrucciones para tu SO
2. Descarga el modelo Llama 3.2:
   ```bash
   ollama pull llama3.2
   ```
3. Verifica que Ollama esté corriendo en `http://localhost:11434`

### 3. Actualizar .env

```bash
# Copia de .env.example
cp .env.example .env
```

Edita `.env`:
```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIs...

# Ollama (LLM Local)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TEMPERATURE=0

# Aplicación
DEFAULT_USER_ID=00000000-0000-0000-0000-000000000001
DEBUG_MODE=false
```

### 3. Schema de Base de Datos

Supabase creará automáticamente las tablas necesarias. Las principales son:

- **users** - Usuarios del sistema
- **teams** - Equipos de baloncesto
- **games** - Partidos jugados
- **players** - Jugadores registrados
- **player_stats** - Estadísticas individuales por partido
- **team_game_stats** - Estadísticas agregadas por partido

## 📖 Guía de Uso

### Flujo Principal

1. **Registrarse/Ingresar**
   - Click en "Ingresar" o "Registrarse"
   - Autenticación con Supabase Auth

2. **Seleccionar Equipo**
   - Elige tu equipo en el selector global (sidebar)
   - Si es el primero, ve a Configuración → Crear Equipo

3. **Cargar Datos**
   - Ve a "Subir Estadísticas"
   - Selecciona PDF o CSV con box score
   - Sistema extrae automáticamente

4. **Validar en Staging**
   - Revisa datos extraídos
   - Confirma matching de jugadores
   - Edita valores si es necesario
   - Guarda en BD

5. **Analizar**
   - Consulta Partidos, Jugadores, Temporada
   - Exporta reportes
   - Genera insights

## 🎯 Algoritmos de Matching

El sistema usa **RapidFuzz** para coincidir nombres de jugadores:

### Estrategias (orden de prioridad)
1. **Coincidencia Exacta**: Nombres idénticos → 100% confianza
2. **Coincidencia por Dorsal**: Número idéntico → 95% confianza
3. **Fuzzy Matching Avanzado**:
   - Token Set Ratio (40% peso)
   - Token Sort Ratio (35% peso)
   - Partial Ratio (25% peso)

### Umbrales
- **<75%**: No se sugiere coincidencia
- **75-90%**: Se muestra como opción
- **>90%**: Se sugiere automáticamente

## 📊 Extracción de Datos

### PDFs Soportados
- Box scores de partidos en formato tabla
- Múltiples partidos por documento
- Diferentes layouts y formatos

### CSVs Soportados
- Headers de nombres de columnas
- Valores separados por comas/tabulaciones
- Formatos Excel (.xlsx, .xls)

### Campos Extraídos
```json
{
  "name": "string",
  "number": "int",
  "is_starter": "boolean",
  "minutes": "HH:MM",
  "points": "int",
  "fg_made": "int",
  "fg_att": "int",
  "t3_made": "int",
  "t3_att": "int",
  "ft_made": "int",
  "ft_att": "int",
  "rebounds_offensive": "int",
  "rebounds_defensive": "int",
  "rebounds_total": "int",
  "assists": "int",
  "steals": "int",
  "blocks": "int",
  "turnovers": "int",
  "fouls": "int",
  "plus_minus": "int"
}
```

## 🔒 Seguridad

- ✅ Autenticación con Supabase Auth
- ✅ Row Level Security (RLS) en PostgreSQL
- ✅ Variables de entorno para credenciales sensibles
- ✅ `.gitignore` para excluir `.env`
- ✅ No se almacenan archivos PDF crudos

## 🤝 Contribuyendo

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar funcionalidad X'`)
4. Push (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

MIT License - Ver [LICENSE](LICENSE) para detalles completos.

## 📧 Soporte

- **GitHub Issues**: Para reportar bugs
- **Discusiones**: Para preguntas generales
- **Email**: Tu email aquí

## 🙏 Agradecimientos

- [Streamlit](https://streamlit.io/) - Framework UI reactivo
- [Supabase](https://supabase.com/) - Backend escalable
- [Google Gemini](https://deepmind.google/technologies/gemini/) - LLM
- [RapidFuzz](https://github.com/maxbachemann/RapidFuzz) - Fuzzy matching
- [pdfplumber](https://github.com/jsvine/pdfplumber) - Extracción de PDFs
- [Plotly](https://plotly.com/) - Visualizaciones

---

**Desarrollado con ❤️ para entrenadores y analistas de baloncesto**

Última actualización: Febrero 2026 | Versión: 2.0
