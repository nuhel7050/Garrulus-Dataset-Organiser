import os
import pytest
from parser.mp4_parser import MP4Parser

test_files_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../test_files'))

def test_mp4_parser_valid_file():
    """Test parsing a valid MP4 file and check if metadata is extracted correctly."""
    filepath = os.path.join(test_files_dir, "file_example_MP4_480_1_5MG.mp4")
    parser = MP4Parser(filepath)
    metadata = parser.parse()

    assert isinstance(metadata, dict)
    assert "Filename" in metadata
    assert "Duration" in metadata
    assert "Size" in metadata
    assert "Format" in metadata
    assert "VideoCodec" in metadata
    assert "Width" in metadata
    assert "Height" in metadata
    assert "FrameRate" in metadata
    assert "AudioCodec" in metadata
    assert "AudioChannels" in metadata
    assert metadata["Parser"] == "MP4Parser"
    assert metadata["Duration"] == "30.526667"
    assert metadata["Size"] == "1570024"
    assert metadata["VideoCodec"] == "h264"
    assert metadata["AudioCodec"] == "aac"

def test_mp4_parser_invalid_file():
    """Test parsing an invalid MP4 file that doesn't exist."""
    filepath = os.path.join(test_files_dir, "invalid_video.mp4")
    parser = MP4Parser(filepath)
    metadata = parser.parse()
    assert "error" in metadata
    assert metadata["parse_status"] == "failed"

def test_mp4_parser_minimal_metadata():
    """Test for an MP4 file with minimal metadata."""
    filepath = os.path.join(test_files_dir, "sample_no_metadata.mp4")
    parser = MP4Parser(filepath)
    metadata = parser.parse()

    assert isinstance(metadata, dict)
    assert "Parser" in metadata
    assert metadata["Parser"] == "MP4Parser"
    assert "Duration" in metadata
    assert "VideoCodec" in metadata
    assert "AudioCodec" in metadata

def test_mp4_parser_corrupted_file():
    """Test parsing a corrupted MP4 file and ensure it fails gracefully."""
    filepath = os.path.join(test_files_dir, "corrupted_sample.mp4")
    parser = MP4Parser(filepath)
    metadata = parser.parse()

    assert "error" in metadata
    assert metadata["parse_status"] == "failed"