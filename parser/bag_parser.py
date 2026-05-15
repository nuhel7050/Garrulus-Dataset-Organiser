#!/usr/bin/env python3
"""
ROS Bag Parser for extracting metadata from ROS 1 bag files.
Handles multiple bag files and extracts comprehensive metadata.
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, List
from collections import defaultdict, Counter

# Try to import ROS 1 packages, but handle gracefully if not available
try:
    import rosbag
    ROSBAG_AVAILABLE = True
except ImportError:
    rosbag = None
    ROSBAG_AVAILABLE = False

try:
    import rospy
    ROSPY_AVAILABLE = True
except ImportError:
    rospy = None
    ROSPY_AVAILABLE = False

from .base_parser import BaseParser


class BagParser(BaseParser):
    """Parser for ROS 1 bag files with comprehensive metadata extraction."""
    
    def __init__(self, filepath: str):
        super().__init__(filepath)
        self.bag = None
        self.bag_info = {}
        
    def open_bag(self) -> bool:
        """Open the ROS bag file for reading."""
        if not ROSBAG_AVAILABLE:
            return False
            
        try:
            self.bag = rosbag.Bag(self.filepath)
            return True
        except Exception as e:
            print(f"Error opening bag file {self.filepath}: {e}")
            return False
            
    def close_bag(self):
        """Close the ROS bag file."""
        if self.bag:
            try:
                self.bag.close()
            except:
                pass
            self.bag = None

    def parse(self) -> Dict[str, Any]:
        """Extract comprehensive metadata from the ROS bag file."""
        if not ROSBAG_AVAILABLE:
            return {
                'error': 'ROS bag library not available',
                'file_path': self.filepath,
                'file_size': os.path.getsize(self.filepath) if os.path.exists(self.filepath) else 0
            }
            
        if not self.open_bag():
            return {
                'error': 'Failed to open bag file',
                'file_path': self.filepath,
                'file_size': os.path.getsize(self.filepath) if os.path.exists(self.filepath) else 0
            }
            
        try:
            # Extract all metadata
            metadata = {}
            metadata.update(self._extract_basic_metadata())
            metadata.update(self._extract_topic_metadata())
            metadata.update(self._extract_message_statistics())
            metadata.update(self._extract_sensor_metadata())
            
            # Add parse timestamp
            from datetime import datetime
            metadata['parse_timestamp'] = datetime.now().isoformat()
            
            return metadata
            
        except Exception as e:
            return {
                'error': f'Error parsing bag file: {str(e)}',
                'file_path': self.filepath,
                'file_size': os.path.getsize(self.filepath) if os.path.exists(self.filepath) else 0
            }
        finally:
            self.close_bag()

    def _extract_basic_metadata(self) -> Dict[str, Any]:
        """Extract basic bag file metadata like duration, size, and timestamps."""
        try:
            start_time = self.bag.get_start_time()
            end_time = self.bag.get_end_time()
            duration = end_time - start_time if start_time and end_time else 0.0
            
            # Convert ROS time to datetime
            start_dt = datetime.fromtimestamp(start_time) if start_time else None
            end_dt = datetime.fromtimestamp(end_time) if end_time else None
            
            return {
                'start_time': start_dt.isoformat() if start_dt else None,
                'end_time': end_dt.isoformat() if end_dt else None,
                'duration_seconds': round(duration, 2),
                'start_time_ros': start_time,
                'end_time_ros': end_time,
                'file_size_bytes': os.path.getsize(self.filepath),
                'file_size_mb': round(os.path.getsize(self.filepath) / (1024 * 1024), 2)
            }
        except Exception as e:
            return {'basic_metadata_error': str(e)}

    def _extract_topic_metadata(self) -> Dict[str, Any]:
        """Extract topic information including message types and counts."""
        try:
            topic_info = self.bag.get_type_and_topic_info()
            topics = topic_info.topics
            
            topic_data = {}
            total_messages = 0
            
            for topic_name, topic_stats in topics.items():
                msg_type = topic_stats.msg_type
                message_count = topic_stats.message_count
                total_messages += message_count
                
                # Calculate frequency safely - avoid accessing connections if not available
                frequency_hz = 0
                try:
                    if hasattr(topic_stats, 'connections'):
                        connections = topic_stats.connections
                        if connections and hasattr(connections, '__len__') and len(connections) > 0:
                            connection = connections[0]
                            if hasattr(connection, 'duration') and connection.duration > 0:
                                frequency_hz = round(message_count / connection.duration, 2)
                except Exception:
                    # If we can't calculate frequency, just continue
                    pass
                
                topic_data[topic_name] = {
                    'message_type': msg_type,
                    'message_count': message_count,
                    'frequency_hz': frequency_hz
                }
            
            return {
                'topics': topic_data,
                'total_topics': len(topics),
                'total_messages': total_messages,
                'topic_types': list(set([topic_stats.msg_type for topic_stats in topics.values()]))
            }
        except Exception as e:
            return {'topic_metadata_error': str(e)}

    def _extract_message_statistics(self) -> Dict[str, Any]:
        """Extract message statistics and detect sensor types from message content."""
        try:
            # Sample messages to get statistics
            message_stats = defaultdict(int)
            sensor_types = set()
            
            # Process first 1000 messages for statistics
            message_count = 0
            max_messages = 1000
            
            for topic, msg, t in self.bag.read_messages():
                if message_count >= max_messages:
                    break
                    
                message_stats[type(msg).__name__] += 1
                
                # Detect sensor types
                msg_type = type(msg).__name__
                if any(sensor in msg_type.lower() for sensor in ['imu', 'laser', 'pointcloud', 'image', 'camera', 'gps', 'odom']):
                    sensor_types.add(msg_type)
                    
                message_count += 1
            
            return {
                'message_types': dict(message_stats),
                'sensor_types_detected': list(sensor_types),
                'samples_analyzed': message_count
            }
        except Exception as e:
            return {'message_statistics_error': str(e)}

    def _extract_sensor_metadata(self) -> Dict[str, Any]:
        """Extract sensor-specific metadata and detection flags."""
        try:
            sensor_info = {
                'has_imu': False,
                'has_laser_scan': False,
                'has_pointcloud': False,
                'has_camera': False,
                'has_gps': False,
                'has_odometry': False
            }
            
            # Check topic names for sensor types
            topic_info = self.bag.get_type_and_topic_info()
            topics = topic_info.topics
            
            for topic_name in topics.keys():
                topic_lower = topic_name.lower()
                
                if any(sensor in topic_lower for sensor in ['imu', 'accel', 'gyro']):
                    sensor_info['has_imu'] = True
                if any(sensor in topic_lower for sensor in ['laser', 'scan', 'lidar']):
                    sensor_info['has_laser_scan'] = True
                if any(sensor in topic_lower for sensor in ['pointcloud', 'points']):
                    sensor_info['has_pointcloud'] = True
                if any(sensor in topic_lower for sensor in ['camera', 'image', 'video']):
                    sensor_info['has_camera'] = True
                if any(sensor in topic_lower for sensor in ['gps', 'navsat', 'fix']):
                    sensor_info['has_gps'] = True
                if any(sensor in topic_lower for sensor in ['odom', 'odometry']):
                    sensor_info['has_odometry'] = True
            
            return {
                'sensor_detection': sensor_info,
                'sensor_count': sum(sensor_info.values())
            }
        except Exception as e:
            return {'sensor_metadata_error': str(e)}

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all extracted metadata."""
        metadata = self.parse()
        
        if 'error' in metadata:
            return metadata
            
        summary = {
            'file_path': self.filepath,
            'file_name': os.path.basename(self.filepath),
            'duration': f"{metadata.get('duration_seconds', 0)} seconds",
            'topics': metadata.get('total_topics', 0),
            'messages': metadata.get('total_messages', 0),
            'sensors': metadata.get('sensor_detection', {}).get('sensor_count', 0),
            'file_size': f"{metadata.get('file_size_mb', 0)} MB"
        }
        
        return summary


def parse_multiple_bags(bag_files: List[str]) -> Dict[str, Any]:
    """Parse multiple bag files and return aggregated metadata."""
    results = {}
    
    for bag_file in bag_files:
        if os.path.exists(bag_file) and bag_file.endswith('.bag'):
            try:
                parser = BagParser(bag_file)
                results[bag_file] = parser.parse()
            except Exception as e:
                results[bag_file] = {'error': str(e)}
        else:
            results[bag_file] = {'error': 'File not found or not a .bag file'}
    
    return results


if __name__ == "__main__":
    # Test the parser
    if len(sys.argv) > 1:
        bag_file = sys.argv[1]
        parser = BagParser(bag_file)
        metadata = parser.parse()
        print(json.dumps(metadata, indent=2, default=str))
    else:
        print("Usage: python bag_parser.py <bag_file>")
