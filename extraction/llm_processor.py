"""
BasketStats Pro - Procesador LLM
================================
Procesamiento de texto usando LangChain con Google Gemini.
"""

import json
from typing import Optional
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI

from config.settings import settings
from .prompts import (
    EXTRACTION_SYSTEM_PROMPT,
    EXTRACTION_USER_PROMPT,
    EXTRACTION_CSV_PROMPT
)


def get_llm() -> BaseChatModel:
    """
    Obtiene el modelo LLM (Google Gemini).
    Con JSON mode para respuestas estructuradas.
    
    Returns:
        Instancia de ChatGoogleGenerativeAI
    """
    return ChatGoogleGenerativeAI(
        google_api_key=settings.llm.google_api_key,
        model=settings.llm.google_model,
        temperature=0,
        max_tokens=40000,  # Aumentado para respuestas más completas
        response_mime_type="application/json"  # Fuerza respuesta JSON
    )


class LLMProcessor:
    """
    Procesador de texto usando LLM para extracción de estadísticas.
    """
    
    def __init__(self):
        self._llm: Optional[BaseChatModel] = None
    
    @property
    def llm(self) -> BaseChatModel:
        """Lazy loading del LLM."""
        if self._llm is None:
            self._llm = get_llm()
        return self._llm
    
    def extract_stats_from_text(self, text: str) -> dict:
        """
        Extrae estadísticas de texto usando LLM.
        
        Args:
            text: Texto extraído del PDF o fuente
        
        Returns:
            Diccionario con los datos extraídos
        """
        messages = [
            SystemMessage(content=EXTRACTION_SYSTEM_PROMPT),
            HumanMessage(content=EXTRACTION_USER_PROMPT.format(content=text))
        ]
        
        response = self.llm.invoke(messages)
        
        # DEBUGGING: Imprimir respuesta cruda
        print("\n" + "="*80)
        print("📨 RESPUESTA CRUDA DEL MODELO ():")
        print(response.content)
        print("="*80 + "\n")
        
        # Parsear la respuesta JSON
        return self._parse_json_response(response.content)
    
    def extract_stats_from_csv(
        self, 
        columns: list[str], 
        data: str
    ) -> dict:
        """
        Extrae estadísticas de datos CSV usando LLM.
        
        Args:
            columns: Lista de nombres de columnas
            data: Datos en formato texto
        
        Returns:
            Diccionario con los datos extraídos
        """
        messages = [
            SystemMessage(content=EXTRACTION_SYSTEM_PROMPT),
            HumanMessage(content=EXTRACTION_CSV_PROMPT.format(
                columns=", ".join(columns),
                data=data
            ))
        ]
        
        response = self.llm.invoke(messages)
        
        return self._parse_json_response(response.content)
    
    def _parse_json_response(self, content: str) -> dict:
        """
        Parser JSON ultra-robusto que reconstruye JSON incompleto.
        Diseñado para Gemini Flash con respuestas potencialmente truncadas.
        
        Args:
            content: Contenido de la respuesta (puede estar incompleto)
        
        Returns:
            Diccionario parseado o estructura con datos parciales
        """
        import re
        
        original_content = content
        content = content.strip()
        
        print("\n" + "="*80)
        print("📨 RESPUESTA DEL MODELO (primeros 500 chars):")
        print(content[:500])
        print("="*80 + "\n")
        
        # Remover markdown
        if content.startswith("```"):
            content = re.sub(r'^```\w*\n?', '', content)
        if content.endswith("```"):
            content = re.sub(r'\n?```$', '', content)
        
        content = content.strip()
        
        # Encontrar limites del JSON
        start = content.find("{")
        end = content.rfind("}")
        
        if start == -1:
            print("❌ No se encontró '{' - retornando vacío")
            return {"games": [], "_error": "No JSON found"}
        
        # IMPORTANTE: Si no hay cierre }, el JSON está incompleto
        if end == -1:
            print(f"⚠️  JSON INCOMPLETO: No hay '}}' al final")
            print(f"Intentando reconstruir desde índice {start}...")
            
            # Extraer desde { hasta el final
            json_str = content[start:]
            
            # Estrategia: Ir cerrando iterativamente
            # Contar cuántos [ abiertos hay
            open_brackets = json_str.count('[') - json_str.count(']')
            open_braces = json_str.count('{') - json_str.count('}')
            
            print(f"  Corchetes abiertos: {open_brackets}")
            print(f"  Llaves abiertas: {open_braces}")
            
            # Reconstruir JSON
            reconstructed = json_str
            
            # Cerrar los corchetes abiertos
            for _ in range(open_brackets):
                reconstructed += "]"
            
            # Cerrar las llaves abiertas
            for _ in range(open_braces):
                reconstructed += "}"
            
            print(f"  Reconstruido con {open_brackets} ] y {open_braces} }}")
            
            # Intentar parsear
            try:
                result = json.loads(reconstructed)
                print("✅ JSON reconstruido y parseado exitosamente")
                print(f"  Juegos extraídos: {len(result.get('games', []))}")
                return result
            except json.JSONDecodeError as e:
                print(f"  Reconstrucción falló: {e}")
                # Estrategia fallback: retornar lo que se pudo parsear
                print("  Intentando parsear elemento por elemento...")
        else:
            # JSON tiene cierre, intentar directo
            json_str = content[start:end + 1]
            
            try:
                result = json.loads(json_str)
                print(f"✅ JSON parseado correctamente")
                print(f"  Juegos extraídos: {len(result.get('games', []))}")
                return result
            except json.JSONDecodeError as e:
                print(f"⚠️  JSON tiene cierre pero falla: {e}")
                # Intentar truncar agresivamente desde el final
                for i in range(len(json_str) - 1, max(len(json_str) - 300, 0), -1):
                    truncated = json_str[:i] + "}"
                    try:
                        result = json.loads(truncated)
                        print(f"✅ JSON truncado a {i} caracteres y parseado")
                        return result
                    except json.JSONDecodeError:
                        continue
        
        # Si NADA funciona, retornar estructura vacía
        print("⚠️  No se pudo reconstruir JSON")
        print(f"Contenido completo:\n{original_content}\n")
        return {
            "games": [],
            "_error": "JSON incomplete and unable to reconstruct"
        }
    
    def validate_extraction(self, data: dict) -> tuple[bool, list[str]]:
        """
        Valida los datos extraídos.
        
        Args:
            data: Diccionario con datos extraídos
        
        Returns:
            Tupla (es_válido, lista_de_errores)
        """
        errors = []
        
        if "games" not in data:
            errors.append("No se encontró el campo 'games'")
            return False, errors
        
        if not isinstance(data["games"], list):
            errors.append("'games' debe ser una lista")
            return False, errors
        
        for i, game in enumerate(data["games"]):
            if "team_name" not in game:
                errors.append(f"Partido {i+1}: falta 'team_name'")
            
            if "players" not in game or not game["players"]:
                errors.append(f"Partido {i+1}: no se encontraron jugadores")
            else:
                for j, player in enumerate(game["players"]):
                    if "name" not in player:
                        errors.append(f"Partido {i+1}, Jugador {j+1}: falta 'name'")
        
        return len(errors) == 0, errors


# Instancia global
llm_processor = LLMProcessor()
