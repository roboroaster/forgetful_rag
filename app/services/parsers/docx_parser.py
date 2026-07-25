import docx

from app.services.parsers.base_parser import BaseParser


class DocxParser(BaseParser):
    """Parser for DOCX files using python-docx."""

    def parse(self, file_path: str) -> str:
        doc = docx.Document(file_path)
        text_parts = [paragraph.text for paragraph in doc.paragraphs]
        return "\n".join(text_parts)
