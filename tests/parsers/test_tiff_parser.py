"""
Tests for TIFF parser functionality.
"""
import pytest
from pathlib import Path
from parser.tiff_parser import TIFFParser

test_files_dir = Path(__file__).parent.parent.parent / "test_files"

def test_tiff_parser_basic_fields():
    """Test that TIFF parser extracts basic fields correctly."""
    parser = TIFFParser(test_files_dir / "sample.tiff")
    metadata = parser.parse()
    
    # Check for basic fields
    assert "Format" in metadata
    assert "Mode" in metadata
    assert "Size" in metadata
    assert "Parser" in metadata
    assert metadata["Parser"] == "TIFFParser"

def test_tiff_parser_with_invalid_file():
    """Test TIFF parser with invalid file path."""
    parser = TIFFParser("nonexistent_file.tiff")
    metadata = parser.parse()
    
    # Should return error information
    assert "error" in metadata
    assert "parse_status" in metadata
    assert metadata["parse_status"] == "failed"
    assert "Parser" in metadata
    assert metadata["Parser"] == "TIFFParser"

def test_tiff_parser_with_professional_tiff():
    """Test TIFF parser with professional TIFF file."""
    parser = TIFFParser(test_files_dir / "IMG_241017_081047_0000_GRE.TIF")
    metadata = parser.parse()
    
    # Check for professional TIFF fields
    assert "Format" in metadata
    assert "Mode" in metadata
    assert "Size" in metadata
    assert "Make" in metadata
    assert "Model" in metadata
    assert "DateTime" in metadata
    assert "ImageDescription" in metadata
    assert "Parser" in metadata
    assert metadata["Parser"] == "TIFFParser"

def test_tiff_parser_metadata_structure():
    """Test that TIFF parser returns correct metadata structure."""
    parser = TIFFParser(test_files_dir / "sample.tiff")
    metadata = parser.parse()
    
    # Check data types
    assert isinstance(metadata["Format"], str)
    assert isinstance(metadata["Mode"], str)
    assert isinstance(metadata["Size"], str)
    assert isinstance(metadata["Parser"], str)
