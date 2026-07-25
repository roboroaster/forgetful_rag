import fitz  # PyMuPDF

from app.services.parsers.base_parser import BaseParser


class PDFParser(BaseParser):
    """Parser for PDF files using PyMuPDF."""

    def parse(self, file_path: str) -> str:
        text_parts = []
        with fitz.open(file_path) as doc:
            for page in doc:
                text_parts.append(page.get_text())
        return "\n".join(text_parts)
