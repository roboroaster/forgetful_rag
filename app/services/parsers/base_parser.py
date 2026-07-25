from abc import ABC, abstractmethod


class BaseParser(ABC):
    """Abstract base class for document parsers."""

    @abstractmethod
    def parse(self, file_path: str) -> str:
        """
        Extract text from the given file path.
        
        Args:
            file_path: The absolute or relative path to the file to be parsed.
            
        Returns:
            The extracted text content.
        """
        pass
