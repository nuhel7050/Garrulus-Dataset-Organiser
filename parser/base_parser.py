"""Abstract base class for all metadata parsers.

Defines the ``BaseParser`` interface that all format-specific parsers
(JPEG, TIFF, MP4, ROS Bag) must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict

class BaseParser(ABC):
    """Abstract base class for all metadata parsers."""
    
    def __init__(self, filepath: str):
        """Initialize parser with the file path."""
        self.filepath = filepath

    def __repr__(self):
        """String representation of the parser."""
        return f"{self.__class__.__name__}(filepath='{self.filepath}')"

    @abstractmethod
    def parse(self) -> Dict[str, str]:
        """Extract metadata from the file - must be implemented by subclasses."""
        pass
