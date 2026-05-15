"""
Tests for JPEG parser functionality.
"""
import pytest
from pathlib import Path
from parser.jpeg_parser import JPEGParser

test_files_dir = Path(__file__).parent.parent.parent / "test_files"

def test_jpeg_parser_extracts_exif_fields():
    """Test that JPEG parser extracts EXIF fields correctly."""
    parser = JPEGParser(test_files_dir / "sample_with_exif.jpg")
    metadata = parser.parse()
    
    # Check for original field names
    assert "Image Make" in metadata
    assert "Image Model" in metadata
    assert "DateTime" in metadata
    assert "Image Orientation" in metadata
    assert "EXIF ColorSpace" in metadata
    assert "Parser" in metadata
    assert metadata["Parser"] == "JPEGParser"

def test_jpeg_parser_with_corrupted_file():
    """Test JPEG parser with corrupted file."""
    parser = JPEGParser(test_files_dir / "sample_corrupted.jpg")
    metadata = parser.parse()
    
    # Should return error info
    assert "info" in metadata
    assert "no exif" in metadata["info"].lower()
    assert "Parser" in metadata
    assert metadata["Parser"] == "JPEGParser"

def test_jpeg_parser_with_no_exif():
    """Test JPEG parser with file that has no EXIF data."""
    parser = JPEGParser(test_files_dir / "sample_without_exif.jpg")
    metadata = parser.parse()
    
    # Should indicate no EXIF found
    assert "info" in metadata
    assert "no exif" in metadata["info"].lower()
    assert "Parser" in metadata
    assert metadata["Parser"] == "JPEGParser"

def test_jpeg_parser_with_invalid_file():
    """Test JPEG parser with invalid file path."""
    parser = JPEGParser("nonexistent_file.jpg")
    metadata = parser.parse()
    
    # Should return error information
    assert "error" in metadata
    assert "parse_status" in metadata
    assert metadata["parse_status"] == "failed"
    assert "Parser" in metadata
    assert metadata["Parser"] == "JPEGParser"

def test_jpeg_parser_metadata_structure():
    """Test that JPEG parser returns correct metadata structure."""
    parser = JPEGParser(test_files_dir / "sample_with_exif.jpg")
    metadata = parser.parse()
    
    # Check data types
    assert isinstance(metadata["Image Make"], str)
    assert isinstance(metadata["Image Model"], str)
    assert isinstance(metadata["DateTime"], str)
    assert isinstance(metadata["Image Orientation"], str)
    assert isinstance(metadata["EXIF ColorSpace"], str)
    assert isinstance(metadata["Parser"], str)
