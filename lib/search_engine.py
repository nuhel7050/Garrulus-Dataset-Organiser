"""
Advanced Search Engine for Drone Dataset Library

This module provides comprehensive search functionality for finding and filtering
drone datasets based on various criteria across all data types.
"""

import os
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Union
from pathlib import Path

from .data_types import DataType, FileType, SensorType, SearchResult, SearchCriteria


class SearchEngine:
    """Advanced search engine for drone datasets with cross-data-type support."""
    
    def __init__(self, db_path: str = "campaign_db.db"):
        """Initialize the search engine with a database path."""
        self.db_path = db_path
        self.db_connection = None
    
    def connect_db(self):
        """Connect to the database."""
        if self.db_connection is None:
            self.db_connection = sqlite3.connect(self.db_path)
            self.db_connection.row_factory = sqlite3.Row
    
    def close_db(self):
        """Close the database connection."""
        if self.db_connection:
            self.db_connection.close()
            self.db_connection = None
    
    def _parse_date(self, date_str: str) -> str:
        """Parse date string and convert to YYYY-MM-DD format."""
        if not date_str:
            return None
            
        # Try DD.MM.YYYY format first
        if '.' in date_str and len(date_str.split('.')) == 3:
            try:
                day, month, year = date_str.split('.')
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            except:
                pass
        
        # Try YYYY-MM-DD format
        if '-' in date_str and len(date_str.split('-')) == 3:
            return date_str
            
        return None
    
    def _parse_time(self, time_str: str) -> str:
        """Parse time string and convert to HH:MM:SS format."""
        if not time_str:
            return None
            
        # Try HH:MM format
        if ':' in time_str and len(time_str.split(':')) == 2:
            try:
                hour, minute = time_str.split(':')
                return f"{hour.zfill(2)}:{minute.zfill(2)}:00"
            except:
                pass
        
        # Try HH:MM:SS format
        if ':' in time_str and len(time_str.split(':')) == 3:
            return time_str
            
        return None
    
    def _build_image_query(self, criteria: SearchCriteria) -> tuple:
        """Build SQL query for image search."""
        sql = """
        SELECT 
            i.id, i.flight_id, i.file_path, i.file_name, i.file_type, i.file_size,
            i.camera_type, i.camera_make, i.camera_model, i.bands, i.metadata,
            i.date_taken, i.tags, i.description, i.date_added
        FROM images i
        LEFT JOIN flights f ON i.flight_id = f.id
        WHERE 1=1
        """
        params = []
        
        # Date filtering (use date_added since date_taken is "Unknown")
        if criteria.date_from:
            date_from = self._parse_date(criteria.date_from)
            if date_from:
                sql += " AND i.date_added >= ?"
                params.append(date_from)
        
        if criteria.date_to:
            date_to = self._parse_date(criteria.date_to)
            if date_to:
                sql += " AND i.date_added <= ?"
                params.append(date_to)
        
        # H20T orientation filtering
        if criteria.h20t_orientation:
            if criteria.h20t_orientation.lower() == 'horizontal':
                sql += " AND i.file_path LIKE '%W.JPG'"
            elif criteria.h20t_orientation.lower() == 'thermal':
                sql += " AND i.file_path LIKE '%T.JPG'"
        
        # Sensor filtering (for images, check file path patterns)
        if criteria.sensors:
            sensor_conditions = []
            for sensor in criteria.sensors:
                sensor_lower = sensor.lower()
                if 'h20t-wide' in sensor_lower or 'h20t_wide' in sensor_lower:
                    sensor_conditions.append("i.file_path LIKE '%W.JPG'")
                elif 'h20t-zoom' in sensor_lower or 'h20t_zoom' in sensor_lower:
                    sensor_conditions.append("i.file_path LIKE '%Z.JPG'")
                elif 'h20t-thermal' in sensor_lower or 'h20t_thermal' in sensor_lower:
                    sensor_conditions.append("i.file_path LIKE '%T.JPG'")
            
            if sensor_conditions:
                # AND logic: all sensors must be present
                if len(sensor_conditions) > 1:
                    sql += f" AND ({' AND '.join(sensor_conditions)})"
                else:
                    sql += f" AND {sensor_conditions[0]}"
        
        return sql, params
    
    def _build_rosbag_query(self, criteria: SearchCriteria) -> tuple:
        """Build SQL query for ROS bag search."""
        sql = """
        SELECT 
            r.id, r.flight_id, r.file_path, r.file_name, r.file_size,
            r.duration, r.message_count, r.topics, r.sensor_types, r.metadata,
            r.date_added, f.flight_type, c.name as campaign_name, c.id as campaign_id
        FROM rosbags r
        LEFT JOIN flights f ON r.flight_id = f.id
        LEFT JOIN campaigns c ON f.campaign_id = c.id
        WHERE 1=1
        """
        params = []
        
        # Date filtering
        if criteria.date_from:
            date_from = self._parse_date(criteria.date_from)
            if date_from:
                sql += " AND r.date_added >= ?"
                params.append(date_from)
        
        if criteria.date_to:
            date_to = self._parse_date(criteria.date_to)
            if date_to:
                sql += " AND r.date_added <= ?"
                params.append(date_to)
        
        # Sensor filtering
        if criteria.sensors:
            sensor_conditions = []
            for sensor in criteria.sensors:
                sensor_lower = sensor.lower()
                if 'imu' in sensor_lower:
                    sensor_conditions.append("r.sensor_types LIKE '%has_imu\": true%'")
                elif 'lidar' in sensor_lower:
                    sensor_conditions.append("(r.sensor_types LIKE '%has_laser_scan\": true%' OR r.sensor_types LIKE '%has_pointcloud\": true%')")
                elif 'multi spectral' in sensor_lower or 'multispectral' in sensor_lower:
                    sensor_conditions.append("r.file_path LIKE '%multispectral%'")
            
            if sensor_conditions:
                # AND logic: all sensors must be present
                if len(sensor_conditions) > 1:
                    sql += f" AND ({' AND '.join(sensor_conditions)})"
                else:
                    sql += f" AND {sensor_conditions[0]}"
        
        # Position filtering
        if criteria.lidar_position:
            if criteria.lidar_position.lower() == 'horizontal':
                sql += " AND r.file_path LIKE '%lidar-horizontal%'"
            elif criteria.lidar_position.lower() == 'vertical':
                sql += " AND r.file_path LIKE '%lidar-vertical%'"
        
        if criteria.multispectral_position:
            if criteria.multispectral_position.lower() == 'belly':
                sql += " AND r.file_path LIKE '%multispectral-belly%'"
            elif criteria.multispectral_position.lower() == 'horizontal':
                sql += " AND r.file_path LIKE '%multispectral-horizontal%'"
        
        return sql, params
    
    def _row_to_search_result(self, row: Dict[str, Any], data_type: str = None) -> SearchResult:
        """Convert database row to SearchResult object."""
        if not row:
            return None
        
        # Determine data type
        if data_type:
            result_data_type = DataType(data_type)
        elif 'data_type' in row:
            result_data_type = DataType(row['data_type'])
        else:
            # Infer from file path
            file_path = row.get('file_path', '')
            if file_path.endswith(('.jpg', '.jpeg', '.tiff', '.tif', '.png')):
                result_data_type = DataType.IMAGE
            elif file_path.endswith(('.mp4', '.avi', '.mov')):
                result_data_type = DataType.VIDEO
            elif file_path.endswith('.bag'):
                result_data_type = DataType.ROSBAG
            else:
                result_data_type = DataType.METADATA
        
        # Parse metadata if it's a JSON string
        metadata = row.get('metadata', {})
        if isinstance(metadata, str):
            try:
                metadata = json.loads(metadata)
            except:
                metadata = {}
        
        return SearchResult(
            file_path=row.get('file_path', ''),
            data_type=result_data_type,
            file_type=FileType(row.get('file_type', '').lower()) if row.get('file_type') else None,
            metadata=metadata,
            campaign_id=row.get('campaign_id'),
            flight_id=row.get('flight_id'),
            score=1.0,
            camera_make=row.get('camera_make'),
            camera_model=row.get('camera_model'),
            width=None,  # Could be extracted from metadata
            height=None,  # Could be extracted from metadata
            file_size=row.get('file_size'),
            date_taken=row.get('date_taken'),
            tags=row.get('tags'),
            description=row.get('description')
        )
    
    def search_images(self, date_from: str = None, date_to: str = None, 
                     sensors: List[str] = None, h20t_orientation: str = None) -> List[SearchResult]:
        """Search for images with specified criteria."""
        criteria = SearchCriteria(
            date_from=date_from,
            date_to=date_to,
            sensors=sensors,
            h20t_orientation=h20t_orientation
        )
        
        self.connect_db()
        try:
            sql, params = self._build_image_query(criteria)
            cursor = self.db_connection.execute(sql, params)
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                row_dict = dict(zip([desc[0] for desc in cursor.description], row))
                result = self._row_to_search_result(row_dict, 'image')
                if result:
                    results.append(result)
            
            return results
        finally:
            self.close_db()
    
    def search_rosbags(self, date_from: str = None, date_to: str = None,
                      time_from: str = None, time_to: str = None,
                      sensors: List[str] = None, lidar_position: str = None,
                      multispectral_position: str = None) -> List[SearchResult]:
        """Search for ROS bags with specified criteria."""
        criteria = SearchCriteria(
            date_from=date_from,
            date_to=date_to,
            time_from=time_from,
            time_to=time_to,
            sensors=sensors,
            lidar_position=lidar_position,
            multispectral_position=multispectral_position
        )
        
        self.connect_db()
        try:
            sql, params = self._build_rosbag_query(criteria)
            cursor = self.db_connection.execute(sql, params)
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                row_dict = dict(zip([desc[0] for desc in cursor.description], row))
                result = self._row_to_search_result(row_dict, 'rosbag')
                if result:
                    results.append(result)
            
            return results
        finally:
            self.close_db()
    
    def search_files(self, date_from: str = None, date_to: str = None,
                    h20t_orientation: str = None) -> List[SearchResult]:
        """Search across all data types with specified criteria."""
        # For cross-data-type search, we'll search images and rosbags separately
        # and combine results
        image_results = self.search_images(date_from, date_to, h20t_orientation=h20t_orientation)
        rosbag_results = self.search_rosbags(date_from, date_to)
        
        return image_results + rosbag_results


# Convenience functions
def search_images(date_from: str = None, date_to: str = None, 
                 sensors: List[str] = None, h20t_orientation: str = None) -> List[SearchResult]:
    """Quick search for images."""
    engine = SearchEngine()
    return engine.search_images(date_from, date_to, sensors, h20t_orientation)


def search_rosbags(date_from: str = None, date_to: str = None,
                  time_from: str = None, time_to: str = None,
                  sensors: List[str] = None, lidar_position: str = None,
                  multispectral_position: str = None) -> List[SearchResult]:
    """Quick search for ROS bags."""
    engine = SearchEngine()
    return engine.search_rosbags(date_from, date_to, time_from, time_to, 
                                sensors, lidar_position, multispectral_position)


def search_files(date_from: str = None, date_to: str = None,
                h20t_orientation: str = None) -> List[SearchResult]:
    """Quick cross-data-type search."""
    engine = SearchEngine()
    return engine.search_files(date_from, date_to, h20t_orientation)
