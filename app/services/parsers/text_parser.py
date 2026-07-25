from app.services.parsers.base_parser import BaseParser


class TextParser(BaseParser):
    """Parser for plain text files (txt, md, log, etc.)."""

    def parse(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
