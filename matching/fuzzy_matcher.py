"""
BasketStats Pro - Fuzzy Matcher
================================
Algoritmos de coincidencia de texto para identificación de jugadores.
Usa RapidFuzz para alto rendimiento.
"""

from typing import Optional
from dataclasses import dataclass
from rapidfuzz import fuzz, process


@dataclass
class MatchResult:
    """Resultado de una coincidencia."""
    matched_id: Optional[int]
    matched_name: Optional[str]
    confidence: float
    match_type: str  # "exact", "fuzzy", "number", "none"


class FuzzyMatcher:
    """
    Sistema de coincidencia inteligente de nombres de jugadores.
    Combina múltiples estrategias de matching.
    """
    
    # Umbral mínimo de confianza para considerar una coincidencia
    DEFAULT_THRESHOLD = 75.0
    
    # Umbral alto para coincidencia automática
    HIGH_CONFIDENCE_THRESHOLD = 90.0
    
    def __init__(self, threshold: float = DEFAULT_THRESHOLD):
        """
        Inicializa el matcher.
        
        Args:
            threshold: Umbral mínimo de confianza (0-100)
        """
        self.threshold = threshold
    
    def normalize_name(self, name: str) -> str:
        """
        Normaliza un nombre para mejor comparación.
        
        Args:
            name: Nombre original
        
        Returns:
            Nombre normalizado
        """
        if not name:
            return ""
        
        # Convertir a minúsculas
        normalized = name.lower().strip()
        
        # Eliminar caracteres especiales comunes
        normalized = normalized.replace("*", "").replace(".", "").replace(",", "")
        
        # Eliminar números al inicio (dorsales)
        words = normalized.split()
        if words and words[0].isdigit():
            words = words[1:]
        
        # Eliminar tildes comunes
        replacements = {
            "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
            "ü": "u", "ñ": "n"
        }
        for old, new in replacements.items():
            normalized = normalized.replace(old, new)
        
        return " ".join(words)
    
    def exact_match(
        self, 
        name: str, 
        candidates: list[dict]
    ) -> Optional[MatchResult]:
        """
        Busca coincidencia exacta (ignorando mayúsculas).
        
        Args:
            name: Nombre a buscar
            candidates: Lista de candidatos {"id": int, "name": str}
        
        Returns:
            MatchResult si hay coincidencia exacta
        """
        normalized_name = self.normalize_name(name)
        
        for candidate in candidates:
            if self.normalize_name(candidate["name"]) == normalized_name:
                return MatchResult(
                    matched_id=candidate["id"],
                    matched_name=candidate["name"],
                    confidence=100.0,
                    match_type="exact"
                )
        
        return None
    
    def number_match(
        self, 
        number: Optional[int], 
        candidates: list[dict]
    ) -> Optional[MatchResult]:
        """
        Busca coincidencia por número de dorsal.
        
        Args:
            number: Número del jugador
            candidates: Lista de candidatos {"id": int, "name": str, "number": int}
        
        Returns:
            MatchResult si hay coincidencia por número
        """
        if number is None:
            return None
        
        for candidate in candidates:
            if candidate.get("number") == number:
                return MatchResult(
                    matched_id=candidate["id"],
                    matched_name=candidate["name"],
                    confidence=95.0,  # Alta confianza pero no 100%
                    match_type="number"
                )
        
        return None
    
    def fuzzy_match(
        self, 
        name: str, 
        candidates: list[dict],
        limit: int = 3
    ) -> list[MatchResult]:
        """
        Busca coincidencias difusas usando múltiples algoritmos.
        
        Args:
            name: Nombre a buscar
            candidates: Lista de candidatos
            limit: Número máximo de sugerencias
        
        Returns:
            Lista de posibles coincidencias ordenadas por confianza
        """
        if not candidates or not name:
            return []
        
        normalized_name = self.normalize_name(name)
        
        # Crear mapeo de nombres normalizados a candidatos
        candidate_names = {
            self.normalize_name(c["name"]): c 
            for c in candidates
        }
        
        if not candidate_names:
            return []
        
        # Usar múltiples scorers y combinar resultados
        results = []
        
        # Token Set Ratio - bueno para nombres en diferente orden
        token_set_matches = process.extract(
            normalized_name,
            list(candidate_names.keys()),
            scorer=fuzz.token_set_ratio,
            limit=limit
        )
        
        # Token Sort Ratio - bueno para abreviaciones
        token_sort_matches = process.extract(
            normalized_name,
            list(candidate_names.keys()),
            scorer=fuzz.token_sort_ratio,
            limit=limit
        )
        
        # Partial Ratio - bueno para nombres parciales
        partial_matches = process.extract(
            normalized_name,
            list(candidate_names.keys()),
            scorer=fuzz.partial_ratio,
            limit=limit
        )
        
        # Combinar resultados con pesos
        combined_scores = {}
        
        for match_name, score, _ in token_set_matches:
            combined_scores[match_name] = combined_scores.get(match_name, 0) + score * 0.4
        
        for match_name, score, _ in token_sort_matches:
            combined_scores[match_name] = combined_scores.get(match_name, 0) + score * 0.35
        
        for match_name, score, _ in partial_matches:
            combined_scores[match_name] = combined_scores.get(match_name, 0) + score * 0.25
        
        # Ordenar por score combinado
        sorted_matches = sorted(
            combined_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        # Convertir a MatchResult
        for match_name, score in sorted_matches[:limit]:
            if score >= self.threshold:
                candidate = candidate_names[match_name]
                results.append(MatchResult(
                    matched_id=candidate["id"],
                    matched_name=candidate["name"],
                    confidence=min(score, 100.0),
                    match_type="fuzzy"
                ))
        
        return results
    
    def find_best_match(
        self, 
        name: str, 
        number: Optional[int],
        candidates: list[dict]
    ) -> MatchResult:
        """
        Encuentra la mejor coincidencia combinando todas las estrategias.
        
        Args:
            name: Nombre a buscar
            number: Número del jugador (opcional)
            candidates: Lista de candidatos
        
        Returns:
            Mejor coincidencia encontrada o None
        """
        # 1. Intentar coincidencia exacta
        exact = self.exact_match(name, candidates)
        if exact:
            return exact
        
        # 2. Si tenemos número, intentar por número
        if number:
            number_match = self.number_match(number, candidates)
            if number_match:
                # Verificar que el nombre también tenga algo de similitud
                fuzzy_check = self.fuzzy_match(name, candidates, limit=1)
                if fuzzy_check and fuzzy_check[0].matched_id == number_match.matched_id:
                    # El número y nombre coinciden, alta confianza
                    number_match.confidence = 98.0
                    return number_match
                else:
                    # Solo coincide el número, confianza media
                    number_match.confidence = 80.0
                    return number_match
        
        # 3. Coincidencia difusa
        fuzzy_matches = self.fuzzy_match(name, candidates, limit=1)
        if fuzzy_matches:
            return fuzzy_matches[0]
        
        # 4. Sin coincidencia
        return MatchResult(
            matched_id=None,
            matched_name=None,
            confidence=0.0,
            match_type="none"
        )
    
    def get_suggestions(
        self, 
        name: str, 
        candidates: list[dict],
        limit: int = 5
    ) -> list[MatchResult]:
        """
        Obtiene sugerencias de coincidencia para mostrar en UI.
        
        Args:
            name: Nombre a buscar
            candidates: Lista de candidatos
            limit: Número máximo de sugerencias
        
        Returns:
            Lista de sugerencias ordenadas por confianza
        """
        # Primero verificar coincidencia exacta
        exact = self.exact_match(name, candidates)
        if exact:
            return [exact]
        
        # Obtener sugerencias fuzzy
        suggestions = self.fuzzy_match(name, candidates, limit=limit)
        
        return suggestions
    
    def is_high_confidence(self, result: MatchResult) -> bool:
        """
        Verifica si una coincidencia es de alta confianza.
        
        Args:
            result: Resultado de coincidencia
        
        Returns:
            True si la confianza es alta
        """
        return result.confidence >= self.HIGH_CONFIDENCE_THRESHOLD
    
    def batch_match(
        self, 
        names: list[dict], 
        candidates: list[dict]
    ) -> list[dict]:
        """
        Procesa múltiples nombres en lote.
        
        Args:
            names: Lista de {"name": str, "number": int}
            candidates: Lista de candidatos
        
        Returns:
            Lista con resultados de matching
        """
        results = []
        
        for item in names:
            name = item.get("name", "")
            number = item.get("number")
            
            best_match = self.find_best_match(name, number, candidates)
            suggestions = self.get_suggestions(name, candidates, limit=3)
            
            results.append({
                "original_name": name,
                "original_number": number,
                "best_match": best_match,
                "suggestions": suggestions,
                "auto_matched": self.is_high_confidence(best_match)
            })
        
        return results


# Instancia global
fuzzy_matcher = FuzzyMatcher()
