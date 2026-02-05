"""
BasketStats Pro - Extractor de CSVs
====================================
Procesamiento de archivos CSV con estadísticas.
"""

import io
from typing import Optional
import pandas as pd


class CSVExtractor:
    """
    Extractor de datos de archivos CSV/Excel.
    """
    
    def __init__(self):
        self.dataframe: Optional[pd.DataFrame] = None
        self.columns: list[str] = []
    
    def extract_from_file(self, file_path: str) -> pd.DataFrame:
        """
        Extrae datos de un archivo CSV o Excel.
        
        Args:
            file_path: Ruta al archivo
        
        Returns:
            DataFrame con los datos
        """
        if file_path.endswith(".xlsx") or file_path.endswith(".xls"):
            self.dataframe = pd.read_excel(file_path)
        else:
            # Intentar detectar el delimitador
            self.dataframe = pd.read_csv(file_path, sep=None, engine="python")
        
        self.columns = list(self.dataframe.columns)
        return self.dataframe
    
    def extract_from_bytes(
        self, 
        file_bytes: bytes, 
        file_name: str = ""
    ) -> pd.DataFrame:
        """
        Extrae datos de bytes (upload de Streamlit).
        
        Args:
            file_bytes: Bytes del archivo
            file_name: Nombre del archivo para detectar tipo
        
        Returns:
            DataFrame con los datos
        """
        buffer = io.BytesIO(file_bytes)
        
        if file_name.endswith(".xlsx") or file_name.endswith(".xls"):
            self.dataframe = pd.read_excel(buffer)
        else:
            buffer = io.StringIO(file_bytes.decode("utf-8"))
            self.dataframe = pd.read_csv(buffer, sep=None, engine="python")
        
        self.columns = list(self.dataframe.columns)
        return self.dataframe
    
    def to_text_for_llm(self, max_rows: int = 100) -> str:
        """
        Convierte el DataFrame a texto para procesamiento por LLM.
        
        Args:
            max_rows: Máximo de filas a incluir
        
        Returns:
            Representación en texto del DataFrame
        """
        if self.dataframe is None or self.dataframe.empty:
            return ""
        
        df = self.dataframe.head(max_rows)
        return df.to_string(index=False)
    
    def detect_stat_columns(self) -> dict[str, str]:
        """
        Detecta qué columnas corresponden a qué estadísticas.
        
        Returns:
            Mapeo de columna original a columna estándar
        """
        if not self.columns:
            return {}
        
        # Mapeo de nombres comunes a nombres estándar
        mappings = {
            # Nombre del jugador
            ("name", "nombre", "player", "jugador"): "name",
            ("number", "num", "no", "dorsal", "#"): "number",
            
            # Estadísticas básicas
            ("min", "minutes", "minutos", "mn"): "minutes",
            ("pts", "points", "puntos", "p"): "points",
            
            # Rebotes
            ("or", "ro", "oreb", "reb_off"): "reb_off",
            ("dr", "rd", "dreb", "reb_def"): "reb_def",
            ("reb", "rt", "tot", "rebotes", "reb_total"): "reb_total",
            
            # Otras estadísticas
            ("ast", "as", "a", "asistencias", "assists"): "assists",
            ("stl", "st", "s", "robos", "steals"): "steals",
            ("blk", "bl", "b", "tapones", "blocks"): "blocks",
            ("to", "pb", "per", "perdidas", "turnovers"): "turnovers",
            ("pf", "f", "fc", "faltas", "fouls"): "fouls",
            
            # Tiros de campo
            ("fgm", "tcm", "tc", "fg_made"): "fg_made",
            ("fga", "tci", "tc_int", "fg_att"): "fg_att",
            
            # Triples
            ("3pm", "t3m", "3p", "fg3_made"): "fg3_made",
            ("3pa", "t3i", "3p_int", "fg3_att"): "fg3_att",
            
            # Tiros libres
            ("ftm", "tlm", "tl", "ft_made"): "ft_made",
            ("fta", "tli", "tl_int", "ft_att"): "ft_att",
            
            # Otros
            ("+/-", "plusminus", "plus_minus"): "plus_minus",
            ("eff", "val", "efficiency", "eficiencia"): "efficiency"
        }
        
        detected = {}
        
        for col in self.columns:
            col_lower = col.lower().strip()
            
            for keys, standard_name in mappings.items():
                if col_lower in keys or any(k in col_lower for k in keys):
                    detected[col] = standard_name
                    break
        
        return detected
    
    def standardize_dataframe(self) -> pd.DataFrame:
        """
        Estandariza los nombres de columnas del DataFrame.
        
        Returns:
            DataFrame con columnas estandarizadas
        """
        if self.dataframe is None:
            return pd.DataFrame()
        
        mapping = self.detect_stat_columns()
        
        df = self.dataframe.copy()
        df = df.rename(columns=mapping)
        
        return df
    
    def extract_multiple_files(
        self, 
        files: list[tuple[bytes, str]]
    ) -> list[dict]:
        """
        Extrae datos de múltiples archivos.
        
        Args:
            files: Lista de tuplas (bytes, nombre_archivo)
        
        Returns:
            Lista de resultados por archivo
        """
        results = []
        
        for idx, (file_bytes, file_name) in enumerate(files):
            try:
                df = self.extract_from_bytes(file_bytes, file_name)
                
                results.append({
                    "index": idx,
                    "file_name": file_name,
                    "dataframe": df,
                    "columns": list(df.columns),
                    "rows": len(df),
                    "error": None
                })
            except Exception as e:
                results.append({
                    "index": idx,
                    "file_name": file_name,
                    "dataframe": None,
                    "columns": [],
                    "rows": 0,
                    "error": str(e)
                })
        
        return results


# Instancia global
csv_extractor = CSVExtractor()
