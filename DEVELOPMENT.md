# Guía de Desarrollo Local

## Setup Inicial

### 1. Clonar el Repositorio
```bash
git clone https://github.com/tu-usuario/basketstats-pro.git
cd basketstats-pro
```

### 2. Crear Entorno Virtual
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt

# Desarrollo
pip install pytest pytest-cov black flake8 mypy isort
```

### 4. Configurar Supabase Local (Opcional)

Para desarrollo local sin conexión a internet:

```bash
# Instalar Supabase CLI
# https://github.com/supabase/cli#installation

supabase init
supabase start
```

Esto levanta:
- PostgreSQL en localhost:54321
- PostgREST en localhost:54322
- realtime en localhost:54323

### 5. Configurar Variables de Entorno

```bash
cp .env.example .env.development.local
```

Edita `.env.development.local`:
```env
# Desarrollo Local
SUPABASE_URL=http://localhost:54321
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... # Token de desarrollo

# Testing
GOOGLE_API_KEY=test-key-development
DEBUG_MODE=true
```

### 6. Ejecutar la Aplicación

```bash
streamlit run app.py
```

Abrirá en: **http://localhost:8501**

## Estructura de Desarrollo

### Ramas Principales

```
main              # Producción (tagged releases)
├── develop       # Integración (pre-release)
├── feature/*     # Nuevas funcionalidades
├── fix/*         # Bug fixes
└── improve/*     # Mejoras
```

### Workflow de Ramas

```bash
# Crear rama de feature
git checkout -b feature/nombre-descriptivo

# Hacer cambios
git add .
git commit -m "feat: descripción del cambio"

# Enviar rama
git push origin feature/nombre-descriptivo

# En GitHub: Crear Pull Request
# Después de merge: eliminar rama
git branch -d feature/nombre-descriptivo
```

## Testing

### Ejecutar Tests Localmente

```bash
# Todos los tests
pytest

# Modo verbose
pytest -v

# Con cobertura
pytest --cov=. --cov-report=html

# Tests específicos
pytest tests/extraction/ -k "test_pdf"

# Última línea ejecutada en test
pytest --lf

# Ejecutar solo fallos
pytest --ff
```

### Escribir Tests

```python
# tests/test_matching.py
import pytest
from matching.fuzzy_matcher import FuzzyMatcher

@pytest.fixture
def matcher():
    """Fixture para el matcher"""
    return FuzzyMatcher()

def test_exact_match(matcher):
    """Test coincidencia exacta"""
    resultado = matcher.match("JUAN PÉREZ", "JUAN PÉREZ")
    assert resultado.confidence == 100

def test_fuzzy_match(matcher):
    """Test coincidencia fuzzy"""
    resultado = matcher.match("JUAN PEREZ", "JUAN PÉREZ")
    assert resultado.confidence > 90

@pytest.mark.parametrize("entrada,esperado", [
    ("juan", "JUAN"),
    ("PEDRO", "PEDRO"),
])
def test_normalizacion(matcher, entrada, esperado):
    """Test parametrizado"""
    assert matcher.normalize(entrada) == esperado
```

## Coding Standards

### Python Style Guide (PEP 8)

```python
# ✅ Correcto
def extraer_estadisticas(archivo_pdf: str) -> dict:
    """Extrae estadísticas del PDF."""
    return {"jugadores": []}

# ❌ Incorrecto
def extraer_estadisticas(archivo_pdf):
    return {"jugadores": []}
```

### Imports

```python
# ✅ Orden correcto: stdlib, third-party, local
import os
import sys
from typing import List, Dict

import pandas as pd
import streamlit as st

from database.models import Player
from utils.helpers import validate_data
```

Ordena con `isort`:
```bash
isort .
```

### Type Hints

```python
from typing import Optional, List, Dict, Tuple

def procesar_jugadores(
    nombres: List[str],
    stats: Dict[str, int],
    validar: bool = True
) -> Optional[List[Dict]]:
    """Procesa lista de jugadores."""
    if not validar:
        return None
    
    return [
        {"nombre": n, "stats": stats}
        for n in nombres
    ]
```

### Docstrings (Google Style)

```python
def calcular_porcentaje(hechos: int, intentos: int) -> float:
    """
    Calcula el porcentaje de tiros acertados.
    
    Args:
        hechos: Número de tiros hechos
        intentos: Total de intentos
        
    Returns:
        Porcentaje como float (0-100)
        
    Raises:
        ValueError: Si intentos es 0
        TypeError: Si los parámetros no son int
        
    Example:
        >>> calcular_porcentaje(4, 10)
        40.0
    """
    if not isinstance(hechos, int) or not isinstance(intentos, int):
        raise TypeError("Ambos parámetros deben ser int")
    
    if intentos == 0:
        raise ValueError("Intentos no puede ser 0")
    
    return (hechos / intentos) * 100
```

### Formatter Automático

```bash
# Formatear todo con Black
black . --line-length=100

# Ordenar imports
isort .

# Lint
flake8 . --max-line-length=100
```

## Debug

### Streamlit Debug

```python
import streamlit as st

# Ver estado de sesión
st.write(st.session_state)

# Breakpoint (solo modo development)
breakpoint()  # En terminal ejecutar: interact

# Logs
print("DEBUG:", variable)
```

### Print Debugging en Streamlit

```python
import streamlit as st
from utils.helpers import logger

# Log con nivel
logger.debug("Mensaje de debug")
logger.info("Información")
logger.warning("Advertencia")
logger.error("Error")

# O usar st.write para ver en la interfaz
st.write("Debug:", variable)
```

### Database Debug

```python
from database.repository.players import PlayerRepository

repo = PlayerRepository()

# Ver query
print(repo.get_all())

# Con logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Flujo de Desarrollo Típico

### 1. Crear Feature Branch
```bash
git checkout develop
git pull origin develop
git checkout -b feature/smart-matching
```

### 2. Hacer Cambios
```bash
# Editar archivos
# Testear localmente
pytest tests/matching/

# Format código
black . --line-length=100
isort .

# Linting
flake8 .
mypy .
```

### 3. Commit & Push
```bash
git add .
git commit -m "feat: implementar fuzzy matching mejorado"
git push origin feature/smart-matching
```

### 4. Pull Request
- Ve a GitHub
- Click "Compare & pull request"
- Llena el template
- Espera review

### 5. Hacer Cambios Solicitados
```bash
# Hacer cambios
git add .
git commit -m "refactor: abordar feedback del review"
git push origin feature/smart-matching
# El PR se actualiza automáticamente
```

### 6. Merge
Una vez aprobado, se mergea a develop/main.

## Troubleshooting

### Streamlit no recarga
```bash
# Limpiar cache
rm -rf .streamlit/cache
streamlit run app.py
```

### Error de imports
```bash
# Reinstalar en dev mode
pip install -e .
```

### Git conflicts
```bash
# Resolver manualmente
git status
# Editar archivos
git add .
git commit -m "merge: resolver conflictos"
```

### Supabase local no levanta
```bash
supabase stop
supabase start --debug
```

## Performance

### Profiling
```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Tu código aquí
resultado = extraer_pdf("archivo.pdf")

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)
```

### Memory Usage
```python
import tracemalloc

tracemalloc.start()

# Tu código

current, peak = tracemalloc.get_traced_memory()
print(f"Current: {current / 1024 / 1024:.2f}MB")
print(f"Peak: {peak / 1024 / 1024:.2f}MB")
```

## Documentación

### Generar Docs
```bash
# Con Sphinx (si lo instalas)
pip install sphinx sphinx-rtd-theme
sphinx-quickstart docs
cd docs
make html
```

## Pre-commit Hooks

### Configurar Automático
```bash
pip install pre-commit
pre-commit install

# Ejecutar manualmente
pre-commit run --all-files
```

Archivo `.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3.11
  
  - repo: https://github.com/PyCQA/isort
    rev: 5.12.0
    hooks:
      - id: isort
  
  - repo: https://github.com/PyCQA/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
```

## Recursos Útiles

- [Streamlit Docs](https://docs.streamlit.io/develop/)
- [Supabase Docs](https://supabase.com/docs)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [PEP 8](https://pep8.org/)
- [Pytest](https://docs.pytest.org/)

---

¡Happy coding! 🚀
