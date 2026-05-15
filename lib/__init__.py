"""
Garrulus Dataset Search Engine - A focused library for searching drone data types.

This library provides simple Python functions to search and filter drone datasets
by specific data types, file formats, and metadata criteria.
"""

from .search_engine import SearchEngine, search_images, search_rosbags, search_files
from .data_types import DataType, FileType, SensorType, SearchCriteria, SearchResult

# Main search functionality
__all__ = [
    'SearchEngine',
    'search_images',
    'search_rosbags',
    'search_files',
    'DataType', 
    'FileType',
    'SensorType',
    'SearchCriteria',
    'SearchResult'
]

# Version info
__version__ = "1.0.0"
__author__ = "Garrulus Dataset Organiser Team"
