"""
This file contains tests for the CLI main module.
It tests the following:
- Parsing a valid JPEG file
- Handling invalid files
- Handling unsupported file extensions
- Handling corrupted files
"""

import os
import subprocess
import sys
import pytest
from pathlib import Path

# Get paths relative to project root
PROJECT_ROOT = Path(__file__).parent.parent.parent
test_files_dir = PROJECT_ROOT / "test_files"
main_script = PROJECT_ROOT / "cli" / "main.py"

def test_cli_with_valid_jpeg(clean_test_db):
    """Test adding a valid JPEG file to the database."""
    filepath = test_files_dir / "sample_with_exif.jpg"
    if not filepath.exists():
        pytest.skip("sample_with_exif.jpg not found")


    result = subprocess.run(
        [sys.executable, str(main_script), "add", str(filepath)],
        capture_output=True,
        text=True
    )
    
    # Should succeed with return code 0
    assert result.returncode == 0
    # Should contain success message
    assert "✓ Added" in result.stdout
    assert "Metadata parsed and stored" in result.stdout

def test_cli_with_invalid_file(clean_test_db):
    """Test handling of non-existent file."""
    result = subprocess.run(
        [sys.executable, str(main_script), "add", "nonexistent.jpg"],
        capture_output=True,
        text=True
    )
    
    # Should fail with return code 1
    assert result.returncode == 1
    # Error message should be in stderr
    assert "Path does not exist" in result.stderr

def test_cli_with_unsupported_extension(clean_test_db):
    """Test handling of unsupported file extension."""
    filepath = test_files_dir / "sample_with_exif.txt"
    if not filepath.exists():
        pytest.skip("sample_with_exif.txt not found")

    result = subprocess.run(
        [sys.executable, str(main_script), "add", str(filepath)],
        capture_output=True,
        text=True
    )
    
    # Should succeed
    assert result.returncode == 0
    assert "✓ Added" in result.stdout

def test_cli_with_corrupted_file(clean_test_db):
    """Test handling of corrupted JPEG file."""
    filepath = test_files_dir / "sample_corrupted.jpg"
    if not filepath.exists():
        pytest.skip("sample_corrupted.jpg not found")

    result = subprocess.run(
        [sys.executable, str(main_script), "add", str(filepath)],
        capture_output=True,
        text=True
    )
    
    # Should succeed
    assert result.returncode == 0
    assert "✓ Added" in result.stdout

def test_cli_parse_valid_jpeg():
    """Test parsing metadata from a valid JPEG file."""
    filepath = test_files_dir / "sample_with_exif.jpg"
    if not filepath.exists():
        pytest.skip("sample_with_exif.jpg not found")

    result = subprocess.run(
        [sys.executable, str(main_script), "parse", str(filepath)],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 0
    # Should contain expected metadata fields
    assert "Image Make" in result.stdout
    assert "EXIF ColorSpace" in result.stdout
    assert "Parser" in result.stdout

def test_cli_parse_invalid_file():
    """Test parsing a non-existent file."""
    result = subprocess.run(
        [sys.executable, str(main_script), "parse", "nonexistent.jpg"],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 1
    assert "File not found" in result.stderr

def test_cli_parse_unsupported_extension():
    """Test parsing a file with unsupported extension."""
    filepath = test_files_dir / "sample_with_exif.txt"
    if not filepath.exists():
        pytest.skip("sample_with_exif.txt not found")

    result = subprocess.run(
        [sys.executable, str(main_script), "parse", str(filepath)],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 3
    assert "Unsupported file extension" in result.stderr
