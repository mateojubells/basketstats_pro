"""
BasketStats Pro - Extractor de PDFs
====================================
Extracción de texto y tablas de documentos PDF.
"""

import io
import time  # Agregado para medir tiempos
from typing import Union
import pdfplumber


class PDFExtractor:
    """
    Extractor de contenido de archivos PDF.
    Usa pdfplumber para mejor extracción de tablas.
    """
    
    def __init__(self):
        self.pages_content: list[str] = []
        self.tables: list[list[list]] = []
    
    def extract_from_file(self, file_path: str) -> str:
        """
        Extrae contenido de un archivo PDF.
        
        Args:
            file_path: Ruta al archivo PDF
        
        Returns:
            Texto extraído completo
        """
        with pdfplumber.open(file_path) as pdf:
            return self._process_pdf(pdf)
    
    def extract_from_bytes(self, pdf_bytes: bytes) -> str:
        """
        Extrae contenido de bytes de PDF (para uploads de Streamlit).
        
        Args:
            pdf_bytes: Bytes del archivo PDF
        
        Returns:
            Texto extraído completo
        """
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            return self._process_pdf(pdf)
    
    def _process_pdf(self, pdf) -> str:
        """
        Procesa un PDF abierto y extrae su contenido.
        
        Args:
            pdf: Objeto PDF de pdfplumber
        
        Returns:
            Texto combinado de todas las páginas
        """
        self.pages_content = []
        self.tables = []
        all_content = []
        
        for page_num, page in enumerate(pdf.pages, 1):
            start_time = time.time()  # Inicio del tiempo por página
            page_content = f"\n=== PÁGINA {page_num} ===\n"

            # Intentar extraer tablas primero
            tables = page.extract_tables()

            if tables:
                for table_idx, table in enumerate(tables):
                    self.tables.append(table)
                    page_content += f"\n[TABLA {table_idx + 1}]\n"
                    page_content += self._format_table(table)
            else:
                # Si no hay tablas, extraer texto plano
                text = page.extract_text()
                if text:
                    page_content += text

            self.pages_content.append(page_content)
            all_content.append(page_content)

            # Log de tiempo por página
            print(f"Procesada página {page_num} en {time.time() - start_time:.2f} segundos")

        result = "\n".join(all_content)
        print("\n\u2705 Procesamiento completo. Generando JSON...")
        return result
    
    def _format_table(self, table: list[list]) -> str:
        """
        Formatea una tabla extraída a texto legible.
        
        Args:
            table: Lista de filas (cada fila es lista de celdas)
        
        Returns:
            Tabla formateada como texto
        """
        if not table:
            return ""
        
        # Limpiar valores None
        cleaned_table = []
        for row in table:
            if row:
                cleaned_row = [str(cell) if cell else "" for cell in row]
                cleaned_table.append(cleaned_row)
        
        if not cleaned_table:
            return ""
        
        # Calcular ancho de columnas
        col_widths = []
        for col_idx in range(len(cleaned_table[0])):
            max_width = 0
            for row in cleaned_table:
                if col_idx < len(row):
                    max_width = max(max_width, len(row[col_idx]))
            col_widths.append(max(max_width, 3))
        
        # Formatear filas
        formatted_rows = []
        for row in cleaned_table:
            formatted_cells = []
            for col_idx, cell in enumerate(row):
                if col_idx < len(col_widths):
                    formatted_cells.append(cell.ljust(col_widths[col_idx]))
            formatted_rows.append(" | ".join(formatted_cells))
        
        # Agregar separador después del header
        if len(formatted_rows) > 1:
            separator = "-+-".join("-" * w for w in col_widths)
            formatted_rows.insert(1, separator)
        
        return "\n".join(formatted_rows) + "\n"
    
    def get_page_count(self) -> int:
        """Retorna el número de páginas procesadas."""
        return len(self.pages_content)
    
    def get_table_count(self) -> int:
        """Retorna el número de tablas encontradas."""
        return len(self.tables)
    
    def extract_multiple_files(
        self, 
        files: list[Union[str, bytes]]
    ) -> list[dict]:
        """
        Extrae contenido de múltiples archivos PDF.
        
        Args:
            files: Lista de rutas o bytes de PDFs
        
        Returns:
            Lista de diccionarios con contenido por archivo
        """
        results = []
        
        for idx, file in enumerate(files):
            try:
                if isinstance(file, str):
                    content = self.extract_from_file(file)
                else:
                    content = self.extract_from_bytes(file)
                
                results.append({
                    "index": idx,
                    "content": content,
                    "pages": self.get_page_count(),
                    "tables": self.get_table_count(),
                    "error": None
                })
            except Exception as e:
                results.append({
                    "index": idx,
                    "content": "",
                    "pages": 0,
                    "tables": 0,
                    "error": str(e)
                })
        
        return results


# Instancia global
pdf_extractor = PDFExtractor()
