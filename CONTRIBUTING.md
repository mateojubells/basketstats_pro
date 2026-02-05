# Guía de Contribución

¡Gracias por tu interés en contribuir a BasketStats Pro! Este documento explica cómo puedes ayudar a mejorar el proyecto.

## Cómo Empezar

### 1. Fork el Repositorio
```bash
# En GitHub, haz click en "Fork"
git clone https://github.com/tu-usuario/basketstats-pro.git
cd basketstats-pro
```

### 2. Crea una Rama
```bash
# Para una nueva funcionalidad
git checkout -b feature/nombre-funcionalidad

# Para un bugfix
git checkout -b fix/nombre-bug

# Para una mejora
git checkout -b improve/nombre-mejora
```

### 3. Configuración Local
```bash
# Crear entorno virtual
python -m venv venv
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Instalar herramientas de desarrollo
pip install pytest black flake8 mypy
```

## Estándares de Código

### Estilo Python
- Seguimos [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Usa **Black** para formateo automático:
  ```bash
  black . --line-length=100
  ```
- Usa **flake8** para linting:
  ```bash
  flake8 . --max-line-length=100 --ignore=E203,W503
  ```

### Type Hints
- Todos los archivos nuevos deben incluir type hints
- Usa **mypy** para validación:
  ```bash
  mypy . --ignore-missing-imports
  ```

### Docstrings
```python
def mi_funcion(parametro: str) -> bool:
    """
    Descripción breve de qué hace la función.
    
    Args:
        parametro: Descripción del parámetro
        
    Returns:
        Descripción del valor de retorno
        
    Raises:
        ValueError: Cuándo se lanza esta excepción
        
    Example:
        >>> resultado = mi_funcion("test")
        >>> print(resultado)
        True
    """
    pass
```

## Estructura de Commits

### Mensaje de Commit
```
tipo: descripción breve (máximo 50 caracteres)

Descripción más detallada explicando qué cambió y por qué.
Máximo 72 caracteres por línea.

Fixes #123
Related #456
```

### Tipos de Commit
- `feat:` Nueva funcionalidad
- `fix:` Arreglo de bug
- `docs:` Cambios en documentación
- `style:` Cambios de formato (no afectan lógica)
- `refactor:` Refactorización de código
- `perf:` Mejoras de rendimiento
- `test:` Agregación o modificación de tests
- `chore:` Cambios en dependencias o configuración

### Ejemplos
```
feat: agregar smart fuzzy matching para jugadores

implement RapidFuzz-based player matching with confidence scoring
and three-tier strategy (exact, dorsal, fuzzy).

Fixes #42
```

## Tests

### Ejecutar Tests
```bash
# Todos los tests
pytest

# Tests específicos
pytest tests/extraction/ -v

# Con cobertura
pytest --cov=. tests/
```

### Escribir Tests
```python
import pytest
from my_module import mi_funcion

def test_mi_funcion_exito():
    """Test caso de éxito"""
    resultado = mi_funcion("input")
    assert resultado == "output"

def test_mi_funcion_error():
    """Test manejo de errores"""
    with pytest.raises(ValueError):
        mi_funcion(None)
```

## Proceso de Pull Request

### 1. Push tu Rama
```bash
git push origin feature/nombre-funcionalidad
```

### 2. Crear Pull Request
- Ve a GitHub y haz click en "Compare & pull request"
- Completa el template de PR
- Describe qué cambios hiciste y por qué

### 3. Template de PR
```markdown
## Descripción
Breve descripción de los cambios.

## Tipo de Cambio
- [ ] Bug fix
- [ ] Nueva funcionalidad
- [ ] Breaking change
- [ ] Mejora de documentación

## Checklist
- [ ] Mi código sigue el estilo del proyecto
- [ ] He actualizado la documentación
- [ ] He añadido tests
- [ ] Los tests pasan localmente
- [ ] No hay nuevos warnings

## Testing
Describe cómo testear los cambios.

## Archivos Relacionados
- closes #123
- related #456
```

### 4. Revisión del Código
- Responde con profesionalismo los comentarios
- Realiza cambios solicitados en commits separados:
  ```bash
  git commit -m "refactor: abordar feedback del review"
  ```
- Sube los cambios:
  ```bash
  git push origin feature/nombre-funcionalidad
  ```

### 5. Merge
Una vez aprobado, tu PR será merged a la rama `main`.

## Reportar Bugs

### Template de Issue
```markdown
## Descripción
Descripción clara del bug.

## Pasos para Reproducir
1. Paso 1
2. Paso 2
3. Comportamiento observado

## Comportamiento Esperado
Qué debería haber pasado.

## Environment
- OS: Windows/Linux/Mac
- Python: 3.11
- Streamlit: 1.53.1

## Logs/Errores
Incluir cualquier mensaje de error o traceback.
```

## Solicitar Características

### Template de Feature
```markdown
## Descripción
Descripción clara de la funcionalidad solicitada.

## Caso de Uso
Por qué es importante esta característica.

## Solución Propuesta
Cómo podrías imaginar que funcione.

## Alternativas Consideradas
Otras formas de resolver esto.
```

## Estructura de Ramas

```
main (rama principal, siempre deployable)
├── feature/nueva-extraccion
├── fix/bug-matching
└── improve/performance

develop (rama de integración)
```

## Variables de Entorno para Desarrollo

Crea un `.env.development` local:
```env
SUPABASE_URL=http://localhost:54321
SUPABASE_KEY=test-key
GOOGLE_API_KEY=test-key
DEBUG_MODE=true
```

## Instalación de Pre-commit Hooks (Opcional)

```bash
pip install pre-commit
pre-commit install

# Ejecutar manualmente
pre-commit run --all-files
```

## Recursos Útiles

- [Documentación de Streamlit](https://docs.streamlit.io/)
- [Documentación de Supabase](https://supabase.com/docs)
- [Google Gemini API](https://ai.google.dev/)
- [RapidFuzz Docs](https://rapidfuzz.github.io/)

## Contacto

- Abre un Issue para preguntas
- Usa Discussions para debates
- Email: proyecto@example.com

## Código de Conducta

Esperamos un comportamiento profesional y respetuoso. Cualquier acoso o discriminación resultará en exclusión del proyecto.

---

¡Gracias por contribuir a BasketStats Pro! 🏀
