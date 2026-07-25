import pandas as pd

from app.services.parsers.base_parser import BaseParser


class XlsxParser(BaseParser):
    """Parser for XLSX and CSV files using pandas."""

    def parse(self, file_path: str) -> str:
        # Determine if it's CSV or Excel based on extension
        if file_path.lower().endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Convert to a text representation (e.g., CSV format as string)
        return df.to_csv(index=False)
