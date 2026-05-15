"""
Tests for ROS Bag parser functionality.
"""
import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from parser.bag_parser import BagParser, ROSBAG_AVAILABLE

test_files_dir = Path(__file__).parent.parent.parent / "test_files"

def test_bag_parser_valid_file_path():
    """Test that bag parser initializes correctly with existing bag file."""
    # Create a temporary file for testing
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"test data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag if not available
        if not ROSBAG_AVAILABLE:
            with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                with patch('parser.bag_parser.rosbag') as mock_rosbag:
                    parser = BagParser(temp_file_path)
                    assert parser.filepath == temp_file_path
                    assert parser.bag is None  # Should not be opened until parse() is called
        else:
            parser = BagParser(temp_file_path)
            assert parser.filepath == temp_file_path
            assert parser.bag is None  # Should not be opened until parse() is called
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_invalid_file_path():
    """Test that error is returned for non-existent files."""
    parser = BagParser("nonexistent_file.bag")
    metadata = parser.parse()
    assert "error" in metadata
    # Should return either "Failed to open bag file" or "ROS bag library not available"
    assert "Failed to open bag file" in metadata["error"] or "ROS bag library not available" in metadata["error"]

def test_bag_parser_missing_rosbag_library():
    """Test that error is returned when rosbag is not available."""
    with patch('parser.bag_parser.ROSBAG_AVAILABLE', False):
        parser = BagParser("test.bag")
        metadata = parser.parse()
        assert "error" in metadata
        assert "ROS bag library not available" in metadata["error"]

def test_bag_parser_file_path_validation():
    """Test proper path handling for different OS formats."""
    # Create a temporary file for testing
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"test data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag if not available
        if not ROSBAG_AVAILABLE:
            with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                with patch('parser.bag_parser.rosbag') as mock_rosbag:
                    # Test with forward slashes (Unix-style)
                    parser1 = BagParser(temp_file_path)
                    assert parser1.filepath == temp_file_path
                    
                    # Test with absolute path
                    absolute_path = os.path.abspath(temp_file_path)
                    parser3 = BagParser(absolute_path)
                    assert parser3.filepath == absolute_path
        else:
            # Test with forward slashes (Unix-style)
            parser1 = BagParser(temp_file_path)
            assert parser1.filepath == temp_file_path
            
            # Test with absolute path
            absolute_path = os.path.abspath(temp_file_path)
            parser3 = BagParser(absolute_path)
            assert parser3.filepath == absolute_path
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_corrupted_file():
    """Test graceful handling of corrupted bag files."""
    # Create a temporary file that exists but is corrupted
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"corrupted data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag to raise an exception when opening
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_rosbag.Bag.side_effect = Exception("Corrupted bag file")
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    metadata = parser.parse()
            else:
                parser = BagParser(temp_file_path)
                metadata = parser.parse()
            
            # Should return error information
            assert "error" in metadata
            assert "Failed to open bag file" in metadata["error"]
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_invalid_format():
    """Test handling of non-ROS bag files."""
    # Create a temporary file with wrong format
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"This is not a ROS bag file")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag to raise an exception for invalid format
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_rosbag.Bag.side_effect = Exception("Invalid bag format")
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    metadata = parser.parse()
            else:
                parser = BagParser(temp_file_path)
                metadata = parser.parse()
            
            # Should return error information
            assert "error" in metadata
            assert "Failed to open bag file" in metadata["error"]
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_incomplete_file():
    """Test handling of partially written bag files."""
    # Create a temporary file that exists but is incomplete
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"partial bag data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag to raise an exception for incomplete file
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_rosbag.Bag.side_effect = Exception("Incomplete bag file")
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    metadata = parser.parse()
            else:
                parser = BagParser(temp_file_path)
                metadata = parser.parse()
            
            # Should return error information
            assert "error" in metadata
            assert "Failed to open bag file" in metadata["error"]
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_version_compatibility():
    """Test handling of different ROS bag versions."""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"old version bag data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag to raise an exception for version incompatibility
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_rosbag.Bag.side_effect = Exception("Unsupported bag version")
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    metadata = parser.parse()
            else:
                parser = BagParser(temp_file_path)
                metadata = parser.parse()
            
            # Should return error information
            assert "error" in metadata
            assert "Failed to open bag file" in metadata["error"]
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_successful_parsing():
    """Test successful parsing of a valid bag file."""
    # Create a temporary file for testing
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"valid bag data")
        temp_file_path = temp_file.name
    
    try:
        # Mock rosbag with comprehensive test data
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            # Create mock bag object
            mock_bag = MagicMock()
            
            # Mock bag properties
            mock_bag.get_message_count.return_value = 1000
            mock_bag.get_start_time.return_value = 1234567890.0
            mock_bag.get_end_time.return_value = 1234567890.0 + 3600.0  # 1 hour later
            mock_bag.get_type_and_topic_info.return_value = (
                {},  # type_info (empty dict)
                {   # topic_info
                    '/imu/data': MagicMock(msg_type='sensor_msgs/Imu', message_count=500, frequency=100.0, connections=1),
                    '/scan': MagicMock(msg_type='sensor_msgs/LaserScan', message_count=300, frequency=10.0, connections=1),
                    '/camera/image': MagicMock(msg_type='sensor_msgs/Image', message_count=200, frequency=30.0, connections=1)
                }
            )
            
            # Mock message iteration for read_messages()
            mock_messages = [
                ('/imu/data', MagicMock(), MagicMock(to_sec=lambda: 1234567890.0)),
                ('/scan', MagicMock(), MagicMock(to_sec=lambda: 1234567890.1)),
                ('/camera/image', MagicMock(), MagicMock(to_sec=lambda: 1234567890.2))
            ]
            mock_bag.read_messages.return_value = mock_messages
            
            mock_rosbag.Bag.return_value = mock_bag
            
            # Mock ROSBAG_AVAILABLE to ensure it's available
            with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                parser = BagParser(temp_file_path)
                metadata = parser.parse()
            
            # Should return valid metadata structure
            assert "duration_seconds" in metadata
            assert "file_size_bytes" in metadata
            assert "parse_timestamp" in metadata
            
            # Check basic metadata
            assert "file_size_bytes" in metadata
            assert metadata["file_size_bytes"] > 0
            assert metadata["duration_seconds"] == 3600.0
            assert metadata["samples_analyzed"] == 3
            
            # Check that metadata was parsed successfully
            assert "message_types" in metadata
            assert "sensor_types_detected" in metadata
            
            # Check that parsing completed without critical errors
            assert "error" not in metadata or "error" not in metadata
    finally:
        # Clean up
        os.unlink(temp_file_path)


def test_bag_parser_open_close_methods():
    """Test the open_bag and close_bag methods."""
    # Create a temporary file for testing
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"test data")
        temp_file_path = temp_file.name
    
    try:
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_bag = MagicMock()
            mock_rosbag.Bag.return_value = mock_bag
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    
                    # Test open_bag
                    result = parser.open_bag()
                    assert result is True
                    assert parser.bag == mock_bag
                    mock_rosbag.Bag.assert_called_once_with(temp_file_path)
                    
                    # Test close_bag
                    parser.close_bag()
                    mock_bag.close.assert_called_once()
            else:
                parser = BagParser(temp_file_path)
                
                # Test open_bag
                result = parser.open_bag()
                assert result is True
                assert parser.bag == mock_bag
                mock_rosbag.Bag.assert_called_once_with(temp_file_path)
                
                # Test close_bag
                parser.close_bag()
                mock_bag.close.assert_called_once()
    finally:
        # Clean up
        os.unlink(temp_file_path)

def test_bag_parser_open_failure():
    """Test open_bag method when it fails."""
    # Create a temporary file for testing
    with tempfile.NamedTemporaryFile(suffix='.bag', delete=False) as temp_file:
        temp_file.write(b"test data")
        temp_file_path = temp_file.name
    
    try:
        with patch('parser.bag_parser.rosbag') as mock_rosbag:
            mock_rosbag.Bag.side_effect = Exception("Open failed")
            
            # Mock ROSBAG_AVAILABLE if needed
            if not ROSBAG_AVAILABLE:
                with patch('parser.bag_parser.ROSBAG_AVAILABLE', True):
                    parser = BagParser(temp_file_path)
                    result = parser.open_bag()
                    
                    assert result is False
                    assert parser.bag is None
            else:
                parser = BagParser(temp_file_path)
                result = parser.open_bag()
                
                assert result is False
                assert parser.bag is None
    finally:
        # Clean up
        os.unlink(temp_file_path)
