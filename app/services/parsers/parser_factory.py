import os
from typing import Optional

from app.services.parsers.base_parser import BaseParser
from app.services.parsers.pdf_parser import PDFParser
from app.services.parsers.docx_parser import DocxParser
from app.services.parsers.xlsx_parser import XlsxParser
from app.services.parsers.text_parser import TextParser


def get_parser_for_file(file_name: str) -> Optional[BaseParser]:
    """
    Returns the appropriate parser instance based on the file extension.
    """
    ext = os.path.splitext(file_name.lower())[1]

    if ext == ".pdf":
        return PDFParser()
    elif ext == ".docx":
        return DocxParser()
    elif ext in (".xlsx", ".xls", ".csv"):
        return XlsxParser()
    elif ext in (".txt", ".md", ".log"):
        return TextParser()
    else:
        return None
