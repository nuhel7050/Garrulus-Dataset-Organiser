#!/usr/bin/env python3
"""
CLI Campaign Database System with hierarchical organization:
- Campaigns contain multiple flights
- Flights contain images, ROS bags, and metadata
- Support for different camera types (dji-h20t, parrot-sequoia)
- YAML metadata integration
"""

import argparse
import sqlite3
import os
import sys
import json
import yaml
from datetime import datetime
import logging
from typing import Dict, Any, Tuple, List
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Import parsers for metadata extraction
from parser.jpeg_parser import JPEGParser
from parser.tiff_parser import TIFFParser
from parser.mp4_parser import MP4Parser
from parser.bag_parser import BagParser


class CampaignDB:
    """Main database class that handles all campaign, flight, and file operations."""
    
    def __init__(self, db_path="campaign_db.db"):
        """Initialize the database connection and set up tables."""
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with tables matching the exact YAML structures."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Campaigns table - root level
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS campaigns (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    location TEXT,
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Flights table - stores common flight information
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS flights (
                    id TEXT PRIMARY KEY,
                    campaign_id TEXT NOT NULL,
                    flight_type TEXT NOT NULL,  -- 'muas', 'mavic2', 'seeding_uas'
                    flight_number TEXT NOT NULL,
                    pilot TEXT NOT NULL,
                    date TEXT NOT NULL,
                    location TEXT NOT NULL,
                    takeoff_time TEXT NOT NULL,
                    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (campaign_id) REFERENCES campaigns (id)
                )
            ''')
            
            # MUAS specific flight data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS muas_flight_data (
                    flight_id TEXT PRIMARY KEY,
                    mission_planner_mission_or_manual TEXT,
                    mission_planner TEXT,
                    laptop_with_mission_plan TEXT,
                    flight_altitude INTEGER,
                    forward_overlap INTEGER,
                    side_overlap INTEGER,
                    flight_velocity REAL,
                    stop_and_go BOOLEAN,
                    flight_turn_type TEXT,
                    flight_path_type TEXT,
                    camera BOOLEAN,
                    sd_video BOOLEAN,
                    sd_images BOOLEAN,
                    h20t_wide_sd_video BOOLEAN,
                    h20t_wide_sd_images BOOLEAN,
                    h20t_wide_ros BOOLEAN,
                    h20t_thermal_sd_video BOOLEAN,
                    h20t_thermal_sd_images BOOLEAN,
                    h20t_thermal_ros BOOLEAN,
                    h20t_zoom_sd_video BOOLEAN,
                    h20t_zoom_sd_images BOOLEAN,
                    h20t_zoom_ros BOOLEAN,
                    orientation_mode TEXT,
                    sequoia_rgb_sd BOOLEAN,
                    sequoia_rgb_ros BOOLEAN,
                    sequoia_multispec_sd BOOLEAN,
                    sequoia_multispec_ros BOOLEAN,
                    sequoia_cal_before BOOLEAN,
                    sequoia_cal_after BOOLEAN,
                    sequoia_position TEXT,
                    lidar_present BOOLEAN,
                    lidar_orientation TEXT,
                    imu_present BOOLEAN,
                    imu_calibrated BOOLEAN,
                    weather TEXT,
                    other_data_collected TEXT,
                    notes TEXT,
                    FOREIGN KEY (flight_id) REFERENCES flights (id)
                )
            ''')
            
            # Mavic2 specific flight data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mavic2_flight_data (
                    flight_id TEXT PRIMARY KEY,
                    mission_planner_mission_or_manual TEXT,
                    mission_planner TEXT,
                    laptop_with_mission_plan TEXT,
                    flight_altitude INTEGER,
                    forward_overlap INTEGER,
                    side_overlap INTEGER,
                    stop_and_go BOOLEAN,
                    flight_velocity REAL,
                    flight_path_type TEXT,
                    camera_wide_sd_video BOOLEAN,
                    camera_wide_sd_images BOOLEAN,
                    orientation TEXT,
                    weather TEXT,
                    other_data_collected TEXT,
                    notes TEXT,
                    FOREIGN KEY (flight_id) REFERENCES flights (id)
                )
            ''')
            
            # Seeding UAS specific flight data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS seeding_uas_flight_data (
                    flight_id TEXT PRIMARY KEY,
                    mission_planner_mission_or_manual TEXT,
                    mission_planner TEXT,
                    laptop_with_mission_plan TEXT,
                    flight_altitude INTEGER,
                    forward_overlap INTEGER,
                    side_overlap INTEGER,
                    stop_and_go BOOLEAN,
                    flight_velocity REAL,
                    mission_type TEXT,
                    flight_altitude_sensor TEXT,
                    flight_mode_during_data_collection TEXT,
                    basler_parameter_file TEXT,
                    matrix_vision_parameter_file TEXT,
                    imu_present BOOLEAN,
                    range_finder_present BOOLEAN,
                    weather TEXT,
                    number_of_seed_capsules_propelled INTEGER,
                    other_data_collected TEXT,
                    notes TEXT,
                    FOREIGN KEY (flight_id) REFERENCES flights (id)
                )
            ''')
            
            # Images table - stores all images from all flight types
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    flight_id TEXT NOT NULL,
                    file_path TEXT UNIQUE NOT NULL,
                    file_name TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    camera_type TEXT,
                    camera_make TEXT,
                    camera_model TEXT,
                    bands TEXT,
                    metadata TEXT,
                    date_taken TEXT,
                    tags TEXT,
                    description TEXT,
                    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (flight_id) REFERENCES flights (id)
                )
            ''')
            
            # ROS bags table - stores all ROS bags from all flight types
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS rosbags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    flight_id TEXT NOT NULL,
                    file_path TEXT UNIQUE NOT NULL,
                    file_name TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    duration REAL,
                    message_count INTEGER,
                    topics TEXT,
                    sensor_types TEXT,
                    metadata TEXT,
                    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (flight_id) REFERENCES flights (id)
                )
            ''')
            
            conn.commit()
    
    def add_campaign(self, campaign_name: str, description: str = None, location: str = None) -> Tuple[bool, str]:
        """Create a new campaign with the given details."""
        try:
            campaign_id = f"CAMP-{datetime.now().strftime('%Y%m%d')}-{campaign_name.replace('_', '-')}"
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO campaigns (id, name, description, location)
                    VALUES (?, ?, ?, ?)
                ''', (campaign_id, campaign_name, description, location))
                conn.commit()
                
                return True, campaign_id
        except Exception as e:
            return False, str(e)
    
    def add_flight(self, flight_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Add a new flight and store its type-specific metadata (MUAS, Mavic2, or Seeding UAS)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Insert basic flight information
                cursor.execute('''
                    INSERT INTO flights (id, campaign_id, flight_type, flight_number, pilot, date, location, takeoff_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    flight_data['id'],
                    flight_data['campaign_id'],
                    flight_data['flight_type'],
                    flight_data['flight_number'],
                    flight_data['pilot'],
                    flight_data['date'],
                    flight_data['location'],
                    flight_data['takeoff_time']
                ))
                
                # Insert type-specific data based on flight type
                if flight_data['flight_type'] == 'muas':
                    self._insert_muas_data(cursor, flight_data)
                elif flight_data['flight_type'] == 'mavic2':
                    self._insert_mavic2_data(cursor, flight_data)
                elif flight_data['flight_type'] == 'seeding_uas':
                    self._insert_seeding_uas_data(cursor, flight_data)
                
                conn.commit()
                return True, flight_data['id']
                
        except Exception as e:
            return False, str(e)
    
    def _insert_muas_data(self, cursor, flight_data: Dict[str, Any]):
        """Store MUAS-specific flight data in the muas_flight_data table."""
        mission = flight_data.get('mission', {})
        plan = flight_data.get('plan', {})
        data_captured = flight_data.get('data_captured', {})
        environment = flight_data.get('environment', {})
        
        cursor.execute('''
            INSERT INTO muas_flight_data (
                flight_id, mission_planner_mission_or_manual, mission_planner, laptop_with_mission_plan,
                flight_altitude, forward_overlap, side_overlap, flight_velocity, stop_and_go,
                flight_turn_type, flight_path_type, camera, sd_video, sd_images,
                h20t_wide_sd_video, h20t_wide_sd_images, h20t_wide_ros,
                h20t_thermal_sd_video, h20t_thermal_sd_images, h20t_thermal_ros,
                h20t_zoom_sd_video, h20t_zoom_sd_images, h20t_zoom_ros, orientation_mode,
                sequoia_rgb_sd, sequoia_rgb_ros, sequoia_multispec_sd, sequoia_multispec_ros,
                sequoia_cal_before, sequoia_cal_after, sequoia_position,
                lidar_present, lidar_orientation, imu_present, imu_calibrated,
                weather, other_data_collected, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            flight_data['id'],
            mission.get('mission_planner_mission_or_manual'),
            mission.get('mission_planner'),
            mission.get('laptop_with_mission_plan'),
            plan.get('flight_altitude'),
            plan.get('forward_overlap'),
            plan.get('side_overlap'),
            plan.get('flight_velocity'),
            plan.get('stop_and_go'),
            plan.get('flight_turn_type'),
            plan.get('flight_path_type'),
            data_captured.get('camera'),
            data_captured.get('sd_video'),
            data_captured.get('sd_images'),
            data_captured.get('h20t_wide_sd_video'),
            data_captured.get('h20t_wide_sd_images'),
            data_captured.get('h20t_wide_ros'),
            data_captured.get('h20t_thermal_sd_video'),
            data_captured.get('h20t_thermal_sd_images'),
            data_captured.get('h20t_thermal_ros'),
            data_captured.get('h20t_zoom_sd_video'),
            data_captured.get('h20t_zoom_sd_images'),
            data_captured.get('h20t_zoom_ros'),
            data_captured.get('orientation_mode'),
            data_captured.get('sequoia_rgb_sd'),
            data_captured.get('sequoia_rgb_ros'),
            data_captured.get('sequoia_multispec_sd'),
            data_captured.get('sequoia_multispec_ros'),
            data_captured.get('sequoia_cal_before'),
            data_captured.get('sequoia_cal_after'),
            data_captured.get('sequoia_position'),
            data_captured.get('lidar_present'),
            data_captured.get('lidar_orientation'),
            data_captured.get('imu_present'),
            data_captured.get('imu_calibrated'),
            environment.get('weather'),
            environment.get('other_data_collected'),
            flight_data.get('notes')
        ))

    def _insert_mavic2_data(self, cursor, flight_data: Dict[str, Any]):
        """Store Mavic2-specific flight data in the mavic2_flight_data table."""
        mission = flight_data.get('mission', {})
        plan = flight_data.get('plan', {})
        data_captured = flight_data.get('data_captured', {})
        environment = flight_data.get('environment', {})
        
        cursor.execute('''
            INSERT INTO mavic2_flight_data (
                flight_id, mission_planner_mission_or_manual, mission_planner, laptop_with_mission_plan,
                flight_altitude, forward_overlap, side_overlap, stop_and_go, flight_velocity,
                flight_path_type, camera_wide_sd_video, camera_wide_sd_images, orientation,
                weather, other_data_collected, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            flight_data['id'],
            mission.get('mission_planner_mission_or_manual'),
            mission.get('mission_planner'),
            mission.get('laptop_with_mission_plan'),
            plan.get('flight_altitude'),
            plan.get('forward_overlap'),
            plan.get('side_overlap'),
            plan.get('stop_and_go'),
            plan.get('flight_velocity'),
            plan.get('flight_path_type'),
            data_captured.get('camera_wide_sd_video'),
            data_captured.get('camera_wide_sd_images'),
            data_captured.get('orientation'),
            environment.get('weather'),
            environment.get('other_data_collected'),
            environment.get('notes')
        ))

    def _insert_seeding_uas_data(self, cursor, flight_data: Dict[str, Any]):
        """Store Seeding UAS-specific flight data in the seeding_uas_flight_data table."""
        mission = flight_data.get('mission', {})
        plan = flight_data.get('plan', {})
        data_captured = flight_data.get('data_captured', {})
        environment = flight_data.get('environment', {})
        
        cursor.execute('''
            INSERT INTO seeding_uas_flight_data (
                flight_id, mission_planner_mission_or_manual, mission_planner, laptop_with_mission_plan,
                flight_altitude, forward_overlap, side_overlap, stop_and_go, flight_velocity,
                mission_type, flight_altitude_sensor, flight_mode_during_data_collection,
                basler_parameter_file, matrix_vision_parameter_file, imu_present, range_finder_present,
                weather, number_of_seed_capsules_propelled, other_data_collected, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            flight_data['id'],
            mission.get('mission_planner_mission_or_manual'),
            mission.get('mission_planner'),
            mission.get('laptop_with_mission_plan'),
            plan.get('flight_altitude'),
            plan.get('forward_overlap'),
            plan.get('side_overlap'),
            plan.get('stop_and_go'),
            plan.get('flight_velocity'),
            plan.get('mission_type'),
            plan.get('flight_altitude_sensor'),
            plan.get('flight_mode_during_data_collection'),
            data_captured.get('basler_parameter_file'),
            data_captured.get('matrix_vision_parameter_file'),
            data_captured.get('imu_present'),
            data_captured.get('range_finder_present'),
            environment.get('weather'),
            environment.get('number_of_seed_capsules_propelled'),
            environment.get('other_data_collected'),
            environment.get('notes')
        ))

    def add_image(self, flight_id: str, file_path: str, tags: str = None, description: str = None) -> Tuple[bool, str]:
        """Add an image to the database with extracted metadata and optional manual tags/description."""
        try:
            if not os.path.exists(file_path):
                return False, f"File not found: {file_path}"
            
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            file_type = os.path.splitext(file_name)[1].upper().lstrip('.')

            # Extract camera info from folder structure
            camera_type = "Unknown"
            camera_make = "Unknown"
            camera_model = "Unknown"
            bands = "Unknown"

            if "dji-h20t" in file_path:
                camera_type = "RGB Camera"
                camera_make = "DJI"
                camera_model = "H20T"
                bands = "RGB"
            elif "parrot-sequoia" in file_path:
                camera_type = "Multispectral Camera"
                camera_make = "Parrot"
                camera_model = "Sequoia"
                bands = "GRE,RED,REG,NIR"

            # Extract metadata using appropriate parser
            metadata = "{}"
            date_taken = "Unknown"
            extracted_tags = ""
            extracted_description = ""

            try:
                if file_type in ['JPG', 'JPEG']:
                    parser = JPEGParser(file_path)
                    exif_data = parser.parse()
                    if exif_data and 'error' not in exif_data:
                        metadata = json.dumps(exif_data)
                        # Extract date taken from EXIF
                        if 'DateTime' in exif_data:
                            date_taken = exif_data['DateTime']
                        elif 'EXIF DateTimeOriginal' in exif_data:
                            date_taken = exif_data['EXIF DateTimeOriginal']
                        elif 'Image DateTime' in exif_data:
                            date_taken = exif_data['Image DateTime']
                        
                        # Extract camera info from EXIF if available
                        if 'Image Make' in exif_data:
                            camera_make = exif_data['Image Make']
                        if 'Image Model' in exif_data:
                            camera_model = exif_data['Image Model']
                        
                        # Extract GPS coordinates if available
                        gps_tags = []
                        for key, value in exif_data.items():
                            if 'GPS' in key:
                                gps_tags.append(f"{key}: {value}")
                        if gps_tags:
                            extracted_tags = "GPS: " + "; ".join(gps_tags)
                        
                        # Check if we have raw EXIF data
                        if 'RawEXIF' in exif_data:
                            raw_exif = exif_data['RawEXIF']
                            # Extract additional camera info from raw EXIF
                            if 'Image Make' in raw_exif:
                                camera_make = raw_exif['Image Make']
                            if 'Image Model' in raw_exif:
                                camera_model = raw_exif['Image Model']
                            # Extract GPS from raw EXIF
                            for key, value in raw_exif.items():
                                if 'GPS' in key:
                                    gps_tags.append(f"{key}: {value}")
                            if gps_tags:
                                extracted_tags = "GPS: " + "; ".join(gps_tags)

                elif file_type in ['TIFF', 'TIF']:
                    parser = TIFFParser(file_path)
                    tiff_data = parser.parse()
                    if tiff_data and 'error' not in tiff_data:
                        metadata = json.dumps(tiff_data)
                        # Extract date taken from TIFF tags
                        if 'DateTime' in tiff_data:
                            date_taken = tiff_data['DateTime']
                        
                        # Extract camera info from TIFF tags if available
                        if 'Make' in tiff_data:
                            camera_make = tiff_data['Make']
                        if 'Model' in tiff_data:
                            camera_model = tiff_data['Model']

                elif file_type in ['MP4']:
                    parser = MP4Parser(file_path)
                    mp4_data = parser.parse()
                    if mp4_data and 'error' not in mp4_data:
                        metadata = json.dumps(mp4_data)
                        # Extract duration for video files
                        if 'Duration' in mp4_data:
                            duration = mp4_data['Duration']
                            description = f"Video duration: {duration}s"
                        
                        # Extract video info
                        if 'VideoCodec' in mp4_data:
                            video_info = f"{mp4_data['VideoCodec']}"
                            if 'Width' in mp4_data and 'Height' in mp4_data:
                                video_info += f" {mp4_data['Width']}x{mp4_data['Height']}"
                            if 'FrameRate' in mp4_data:
                                video_info += f" @ {mp4_data['FrameRate']}fps"
                            description = f"Video: {video_info}"
                        
                        # Extract audio info
                        if 'AudioCodec' in mp4_data:
                            audio_info = f"{mp4_data['AudioCodec']}"
                            if 'AudioChannels' in mp4_data:
                                audio_info += f" ({mp4_data['AudioChannels']}ch)"
                            if description:
                                description += f", Audio: {audio_info}"
                            else:
                                description = f"Audio: {audio_info}"

            except Exception as e:
                logging.warning(f"Could not extract metadata from {file_name}: {e}")
                metadata = json.dumps({"error": str(e)})
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Combine extracted tags with manual tags
                final_tags = extracted_tags
                if tags:
                    if final_tags:
                        final_tags = f"{final_tags}; {tags}"
                    else:
                        final_tags = tags
                
                # Use manual description if provided, otherwise use extracted
                final_description = description if description else extracted_description
                
                cursor.execute('''
                    INSERT INTO images (flight_id, file_path, file_name, file_type, file_size,
                        camera_type, camera_make, camera_model, bands, metadata,
                                     date_taken, tags, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (flight_id, file_path, file_name, file_type, file_size,
                     camera_type, camera_make, camera_model, bands, metadata,
                     date_taken, final_tags, final_description))
                conn.commit()

                return True, file_name
        except Exception as e:
            logging.error(f"Error adding image: {e}")
            return False, str(e)
    
    def add_rosbag(self, flight_id: str, file_path: str) -> Tuple[bool, str]:
        """Add a ROS bag to the database with extracted metadata."""
        try:
            if not os.path.exists(file_path):
                return False, f"File not found: {file_path}"
        
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            
            # Extract metadata using ROS 1 bag parser
            duration = 0.0
            message_count = 0
            topics = "{}"
            sensor_types = "{}"
            metadata = "{}"

            try:
                from parser.bag_parser import BagParser
                parser = BagParser(file_path)
                bag_metadata = parser.parse()
                
                if 'error' not in bag_metadata:
                    # Extract key metadata fields
                    duration = bag_metadata.get('duration_seconds', 0.0)
                    message_count = bag_metadata.get('total_messages', 0)
                    
                    # Convert topics to JSON string
                    topics_data = bag_metadata.get('topics', {})
                    topics = json.dumps(topics_data, default=str)
                    
                    # Extract sensor types
                    sensor_detection = bag_metadata.get('sensor_detection', {})
                    sensor_types = json.dumps(sensor_detection, default=str)
                    
                    # Store full metadata
                    metadata = json.dumps(bag_metadata, default=str)
                    
                    logging.info(f"Successfully extracted metadata from ROS bag: {file_name}")
                    logging.info(f"  Duration: {duration}s, Messages: {message_count}, Topics: {len(topics_data)}")
                else:
                    logging.warning(f"ROS bag parsing failed for {file_name}: {bag_metadata['error']}")
                    
            except Exception as e:
                logging.warning(f"Could not parse ROS bag {file_name}: {e}")
                # Continue with basic file info
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO rosbags (flight_id, file_path, file_name, file_size,
                                         duration, message_count, topics, sensor_types, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (flight_id, file_path, file_name, file_size,
                     duration, message_count, topics, sensor_types, metadata))
                conn.commit()

                return True, file_name
        except Exception as e:
            logging.error(f"Error adding ROS bag: {e}")
            return False, str(e)
    
    def ingest_campaign_folder(self, campaign_path: str, default_tags: str = None, default_description: str = None, tagging_config: dict = None) -> bool:
        """Ingest a campaign folder with the specified structure and optional manual tagging."""
        try:
            campaign_name = os.path.basename(campaign_path)
            logging.info(f"Starting ingestion of campaign: {campaign_name}")
            
            # Add campaign (or get existing one)
            success, campaign_db_id = self.add_campaign(campaign_name)
            if not success:
                # Check if campaign already exists
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT id FROM campaigns WHERE name = ?", (campaign_name,))
                    existing_campaign = cursor.fetchone()
                    if existing_campaign:
                        campaign_db_id = existing_campaign[0]
                        logging.info(f"Campaign already exists, using: {campaign_db_id}")
                    else:
                        logging.error(f"Failed to add campaign: {campaign_name}")
                        return False
            
            logging.info(f"Added campaign: {campaign_db_id}")
            
            # Look for drone-imagery folder
            drone_imagery_path = os.path.join(campaign_path, "drone-imagery")
            if not os.path.exists(drone_imagery_path):
                logging.error(f"Drone imagery folder not found: {drone_imagery_path}")
                return False
            
            # Process each flight folder
            for flight_folder in os.listdir(drone_imagery_path):
                flight_path = os.path.join(drone_imagery_path, flight_folder)
                if not os.path.isdir(flight_path):
                    continue
                
                logging.info(f"Processing flight folder: {flight_folder}")
                
                # Look for flight metadata YAML
                yaml_path = os.path.join(flight_path, "flight_metadata.yaml")
                if os.path.exists(yaml_path):
                    try:
                        with open(yaml_path, 'r') as f:
                            yaml_data = yaml.safe_load(f)
                            
                            # Determine flight type and process accordingly
                            if 'muas_flight_schema' in yaml_data:
                                flight_data = self._convert_muas_schema_to_flight(yaml_data['muas_flight_schema'], flight_folder, campaign_db_id)
                                flight_type = 'muas'
                            elif 'mavic2_schema' in yaml_data:
                                flight_data = self._convert_mavic2_schema_to_flight(yaml_data['mavic2_schema'], flight_folder, campaign_db_id)
                                flight_type = 'mavic2'
                            elif 'seeding_uas_schema' in yaml_data:
                                flight_data = self._convert_seeding_uas_schema_to_flight(yaml_data['seeding_uas_schema'], flight_folder, campaign_db_id)
                                flight_type = 'seeding_uas'
                            else:
                                logging.warning(f"No recognized schema found in {yaml_path}")
                                continue
                            
                            # Set flight type
                            flight_data['flight_type'] = flight_type
                            
                            # Add flight to database
                            success, flight_id = self.add_flight(flight_data)
                            if not success:
                                logging.error(f"Failed to add flight {flight_data['id']}: {flight_id}")
                                continue
                            
                            logging.info(f"Added flight: {flight_id}")
                            
                            # Process images
                            self._process_flight_images(flight_id, flight_path, default_tags, default_description, tagging_config)
                            
                            # Process ROS bags
                            self._process_flight_rosbags(flight_id, flight_path)
                            
                    except Exception as e:
                        logging.error(f"Error processing YAML {yaml_path}: {e}")
                        continue
                    else:
                        logging.warning(f"No flight metadata found in {flight_path}")
            
            return True
        except Exception as e:
            logging.error(f"Error ingesting campaign: {e}")
            return False

    def _convert_muas_schema_to_flight(self, schema_data: Dict[str, Any], flight_folder: str, campaign_id: str) -> Dict[str, Any]:
        """Convert MUAS YAML schema data to database flight format."""
        flight_id = f"FLIGHT-{flight_folder.replace('_', '-').upper()}"
        
        return {
            'id': flight_id,
            'campaign_id': campaign_id,
            'flight_number': schema_data.get('flight_number', 'Unknown'),
            'pilot': schema_data.get('pilot', 'Unknown Pilot'),
            'date': schema_data.get('date', '2024-01-01'),
            'location': schema_data.get('location', 'Unknown location'),
            'takeoff_time': schema_data.get('takeoff_time', '00:00:00'),
            'mission': schema_data.get('mission', {}),
            'plan': schema_data.get('plan', {}),
            'data_captured': schema_data.get('data_captured', {}),
            'environment': schema_data.get('environment', {}),
            'notes': schema_data.get('notes', 'MUAS flight data')
        }

    def _convert_mavic2_schema_to_flight(self, schema_data: Dict[str, Any], flight_folder: str, campaign_id: str) -> Dict[str, Any]:
        """Convert Mavic2 YAML schema data to database flight format."""
        flight_id = f"FLIGHT-{flight_folder.replace('_', '-').upper()}"
        
        return {
            'id': flight_id,
            'campaign_id': campaign_id,
            'flight_number': schema_data.get('flight_number', 'Unknown'),
            'pilot': schema_data.get('pilot', 'Unknown Pilot'),
            'date': schema_data.get('date', '2024-01-01'),
            'location': schema_data.get('location', 'Unknown location'),
            'takeoff_time': schema_data.get('takeoff_time', '00:00:00'),
            'mission': schema_data.get('mission', {}),
            'plan': schema_data.get('plan', {}),
            'data_captured': schema_data.get('data_captured', {}),
            'environment': schema_data.get('environment', {}),
            'notes': schema_data.get('notes', 'Mavic2 flight data')
        }

    def _convert_seeding_uas_schema_to_flight(self, schema_data: Dict[str, Any], flight_folder: str, campaign_id: str) -> Dict[str, Any]:
        """Convert Seeding UAS YAML schema data to database flight format."""
        flight_id = f"FLIGHT-{flight_folder.replace('_', '-').upper()}"
        
        return {
            'id': flight_id,
            'campaign_id': campaign_id,
            'flight_number': schema_data.get('flight_number', 'Unknown'),
            'pilot': schema_data.get('pilot', 'Unknown Pilot'),
            'date': schema_data.get('date', '2024-01-01'),
            'location': schema_data.get('location', 'Unknown location'),
            'takeoff_time': schema_data.get('takeoff_time', '00:00:00'),
            'mission': schema_data.get('mission', {}),
            'plan': schema_data.get('plan', {}),
            'data_captured': schema_data.get('data_captured', {}),
            'environment': schema_data.get('environment', {}),
            'notes': schema_data.get('notes', 'Seeding UAS flight data')
        }

    def _process_flight_images(self, flight_id: str, flight_path: str, default_tags: str = None, default_description: str = None, tagging_config: dict = None):
        """Process all images in a flight folder and add them to the database."""
        image_folders = ['dji-h20t', 'parrot-sequoia']
        
        for folder_name in image_folders:
            folder_path = os.path.join(flight_path, folder_name)
            if not os.path.exists(folder_path):
                continue
            
            logging.info(f"Processing images in {folder_name}")
            
            # Recursively search for image files in the folder and subfolders
            for root, dirs, files in os.walk(folder_path):
                for file_name in files:
                    if file_name.lower().endswith(('.jpg', '.jpeg', '.tiff', '.tif')):
                        file_path = os.path.join(root, file_name)
                        
                        # Determine tags and description for this file
                        file_tags = default_tags
                        file_description = default_description
                        
                        # Apply tagging configuration if provided
                        if tagging_config:
                            # Check for file-specific tags
                            for pattern, config in tagging_config.items():
                                if pattern in file_path or pattern in file_name:
                                    if 'tags' in config:
                                        file_tags = config['tags']
                                    if 'description' in config:
                                        file_description = config['description']
                                    break
                        
                        success, result = self.add_image(flight_id, file_path, file_tags, file_description)
                        if success:
                            logging.info(f"Added image: {result}")
                        else:
                            logging.warning(f"Failed to add image {file_name}: {result}")
    
    def _process_flight_rosbags(self, flight_id: str, flight_path: str):
        """Process all ROS bag files in a flight folder and add them to the database."""
        rosbag_folders = ['rosbags', 'rosbag']
        total_bags = 0
        successful_bags = 0
        
        for folder_name in rosbag_folders:
            folder_path = os.path.join(flight_path, folder_name)
            if not os.path.exists(folder_path):
                continue
            
            logging.info(f"Processing ROS bags in {folder_name}")
            
            # Recursively search for .bag files in the folder and subfolders
            bag_files = []
            for root, dirs, files in os.walk(folder_path):
                for file_name in files:
                    if file_name.lower().endswith('.bag'):
                        file_path = os.path.join(root, file_name)
                        bag_files.append((file_name, file_path))
            
            if not bag_files:
                logging.info(f"No .bag files found in {folder_name}")
                continue

            logging.info(f"Found {len(bag_files)} ROS bag files in {folder_name}")

            for file_name, file_path in bag_files:
                total_bags += 1
                
                if os.path.isfile(file_path):
                    success, result = self.add_rosbag(flight_id, file_path)
                    if success:
                        successful_bags += 1
                        logging.info(f"✓ Added ROS bag: {result}")
                    else:
                        logging.warning(f"✗ Failed to add ROS bag {file_name}: {result}")
                else:
                    logging.warning(f"Skipping non-file item: {file_name}")

        if total_bags > 0:
            logging.info(f"ROS bag processing complete: {successful_bags}/{total_bags} bags successfully added")
        else:
            logging.info("No ROS bag files found for this flight")

    def list_campaigns(self) -> List[Dict[str, Any]]:
        """Get a list of all campaigns in the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM campaigns ORDER BY date_created DESC')
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception as e:
            logging.error(f"Error listing campaigns: {e}")
            return []

    def list_flights(self, campaign_id: str = None) -> List[Dict[str, Any]]:
        """Get a list of flights, optionally filtered by campaign."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                if campaign_id:
                    cursor.execute('''
                        SELECT f.*, c.name as campaign_name 
                        FROM flights f
                        JOIN campaigns c ON f.campaign_id = c.id
                        WHERE f.campaign_id = ?
                        ORDER BY f.date_created DESC
                    ''', (campaign_id,))
                else:
                    cursor.execute('''
                        SELECT f.*, c.name as campaign_name 
                        FROM flights f
                        JOIN campaigns c ON f.campaign_id = c.id
                        ORDER BY f.date_created DESC
                    ''')
                
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception as e:
            logging.error(f"Error listing flights: {e}")
            return []

    def get_flight_details(self, flight_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific flight including type-specific data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get basic flight info
                cursor.execute('''
                    SELECT f.*, c.name as campaign_name
                    FROM flights f
                    JOIN campaigns c ON f.campaign_id = c.id
                    WHERE f.id = ?
                ''', (flight_id,))

                flight_data = cursor.fetchone()
                if not flight_data:
                    return {}

                columns = [description[0] for description in cursor.description]
                flight_info = dict(zip(columns, flight_data))

                # Get type-specific data
                flight_type = flight_info['flight_type']
                if flight_type == 'muas':
                    cursor.execute('SELECT * FROM muas_flight_data WHERE flight_id = ?', (flight_id,))
                elif flight_type == 'mavic2':
                    cursor.execute('SELECT * FROM mavic2_flight_data WHERE flight_id = ?', (flight_id,))
                elif flight_type == 'seeding_uas':
                    cursor.execute('SELECT * FROM seeding_uas_flight_data WHERE flight_id = ?', (flight_id,))

                type_data = cursor.fetchone()
                if type_data:
                    type_columns = [description[0] for description in cursor.description]
                    type_info = dict(zip(type_columns, type_data))
                    flight_info.update(type_info)

                # Get image count and sample metadata
                cursor.execute('SELECT COUNT(*) FROM images WHERE flight_id = ?', (flight_id,))
                flight_info['image_count'] = cursor.fetchone()[0]

                # Get sample image metadata
                cursor.execute('''
                    SELECT file_name, camera_type, camera_make, camera_model, bands, 
                           date_taken, tags, metadata
                    FROM images 
                    WHERE flight_id = ? 
                    LIMIT 3
                ''', (flight_id,))
                sample_images = cursor.fetchall()
                if sample_images:
                    image_columns = ['file_name', 'camera_type', 'camera_make', 'camera_model', 
                                   'bands', 'date_taken', 'tags', 'metadata']
                    flight_info['sample_images'] = [dict(zip(image_columns, img)) for img in sample_images]

                # Get ROS bag count and sample metadata
                cursor.execute('SELECT COUNT(*) FROM rosbags WHERE flight_id = ?', (flight_id,))
                flight_info['rosbag_count'] = cursor.fetchone()[0]

                # Get sample ROS bag metadata
                cursor.execute('''
                    SELECT file_name, duration, message_count, topics, sensor_types, metadata
                    FROM rosbags 
                    WHERE flight_id = ? 
                    LIMIT 3
                ''', (flight_id,))
                sample_rosbags = cursor.fetchall()
                if sample_rosbags:
                    rosbag_columns = ['file_name', 'duration', 'message_count', 'topics', 
                                    'sensor_types', 'metadata']
                    flight_info['sample_rosbags'] = [dict(zip(rosbag_columns, bag)) for bag in sample_rosbags]

                return flight_info

        except Exception as e:
            logging.error(f"Error getting flight details: {e}")
            return {}

    def search_campaigns(self, query=None):
        """Search for campaigns by name or description."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                if query:
                    cursor.execute(
                        "SELECT * FROM campaigns WHERE name LIKE ? OR description LIKE ?",
                        (f"%{query}%", f"%{query}%")
                    )
                else:
                    cursor.execute("SELECT * FROM campaigns")
                
                return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error searching campaigns: {e}")
            return []

    def search_flights(self, query=None, flight_type=None, campaign_id=None):
        """Search for flights by name, pilot, or other criteria."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                conditions = []
                params = []
                
                if query:
                    conditions.append("(f.flight_number LIKE ? OR f.pilot LIKE ? OR f.location LIKE ?)")
                    params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
                
                if flight_type:
                    conditions.append("f.flight_type = ?")
                    params.append(flight_type)
                
                if campaign_id:
                    conditions.append("f.campaign_id = ?")
                    params.append(campaign_id)
                
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                
                sql = f"""
                    SELECT f.* FROM flights f
                    WHERE {where_clause}
                    ORDER BY f.date_created DESC
                """
                
                cursor.execute(sql, params)
                return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error searching flights: {e}")
            return []

    def search_by_sensor_config(self, lidar_orientation=None, lidar_present=None, 
                               imu_present=None, camera_type=None, flight_type=None):
        """Advanced search by sensor configuration."""
        try:
            results = []
            
            # If lidar parameters are specified, only search MUAS flights
            if lidar_orientation is not None or lidar_present is not None:
                if not flight_type or flight_type == 'muas':
                    muas_results = self._search_muas_sensor_config(
                        lidar_orientation, lidar_present, imu_present, camera_type
                    )
                    results.extend(muas_results)
            else:
                # Search MUAS flights
                if not flight_type or flight_type == 'muas':
                    muas_results = self._search_muas_sensor_config(
                        lidar_orientation, lidar_present, imu_present, camera_type
                    )
                    results.extend(muas_results)
                
                # Search Mavic2 flights
                if not flight_type or flight_type == 'mavic2':
                    mavic2_results = self._search_mavic2_sensor_config(
                        imu_present, camera_type
                    )
                    results.extend(mavic2_results)
                
                # Search Seeding UAS flights
                if not flight_type or flight_type == 'seeding_uas':
                    suas_results = self._search_seeding_uas_sensor_config(
                        imu_present
                    )
                    results.extend(suas_results)
            
            return results
        except Exception as e:
            logging.error(f"Error searching by sensor config: {e}")
            return []

    def _search_muas_sensor_config(self, lidar_orientation=None, lidar_present=None, 
                                  imu_present=None, camera_type=None):
        """Search MUAS flights by sensor configuration."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                conditions = []
                params = []
                
                if lidar_orientation is not None:
                    conditions.append("mfd.lidar_orientation = ?")
                    params.append(lidar_orientation)
                
                if lidar_present is not None:
                    conditions.append("mfd.lidar_present = ?")
                    params.append(lidar_present)
                
                if imu_present is not None:
                    conditions.append("mfd.imu_present = ?")
                    params.append(imu_present)
                
                if camera_type:
                    if camera_type.lower() == 'wide':
                        conditions.append("mfd.h20t_wide_sd_images = 1")
                    elif camera_type.lower() == 'thermal':
                        conditions.append("mfd.h20t_thermal_sd_images = 1")
                    elif camera_type.lower() == 'zoom':
                        conditions.append("mfd.h20t_zoom_sd_images = 1")
                
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                
                sql = f"""
                    SELECT 
                        f.id as flight_id,
                        f.flight_type,
                        f.pilot,
                        f.date,
                        f.location,
                        mfd.lidar_present,
                        mfd.lidar_orientation,
                        mfd.imu_present,
                        mfd.camera,
                        mfd.sequoia_rgb_ros,
                        mfd.sequoia_multispec_ros
                    FROM flights f
                    JOIN muas_flight_data mfd ON f.id = mfd.flight_id
                    WHERE f.flight_type = 'muas' AND {where_clause}
                """
                
                cursor.execute(sql, params)
                rows = cursor.fetchall()
                
                return [dict(zip([col[0] for col in cursor.description], row)) for row in rows]
        except Exception as e:
            logging.error(f"Error searching MUAS sensor config: {e}")
            return []

    def _search_mavic2_sensor_config(self, imu_present=None, camera_type=None):
        """Search Mavic2 flights by sensor configuration."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                conditions = []
                params = []
                
                if camera_type:
                    if camera_type.lower() == 'wide':
                        conditions.append("m2fd.camera_wide_sd_images = 1")
                
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                
                sql = f"""
                    SELECT 
                        f.id as flight_id,
                        f.flight_type,
                        f.pilot,
                        f.date,
                        f.location,
                        m2fd.camera_wide_sd_images,
                        m2fd.orientation
                    FROM flights f
                    JOIN mavic2_flight_data m2fd ON f.id = m2fd.flight_id
                    WHERE f.flight_type = 'mavic2' AND {where_clause}
                """
                
                cursor.execute(sql, params)
                rows = cursor.fetchall()
                
                return [dict(zip([col[0] for col in cursor.description], row)) for row in rows]
        except Exception as e:
            logging.error(f"Error searching Mavic2 sensor config: {e}")
            return []

    def _search_seeding_uas_sensor_config(self, imu_present=None):
        """Search Seeding UAS flights by sensor configuration."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                conditions = []
                params = []
                
                if imu_present is not None:
                    conditions.append("sud.imu_present = ?")
                    params.append(imu_present)
                
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                
                sql = f"""
                    SELECT 
                        f.id as flight_id,
                        f.flight_type,
                        f.pilot,
                        f.date,
                        f.location,
                        sud.imu_present,
                        sud.range_finder_present
                    FROM flights f
                    JOIN seeding_uas_flight_data sud ON f.id = sud.flight_id
                    WHERE f.flight_type = 'seeding_uas' AND {where_clause}
                """
                
                cursor.execute(sql, params)
                rows = cursor.fetchall()
                
                return [dict(zip([col[0] for col in cursor.description], row)) for row in rows]
        except Exception as e:
            logging.error(f"Error searching Seeding UAS sensor config: {e}")
            return []

    def list_flight_files(self, campaign_id, flight_id):
        """List all files for a specific flight."""
        try:
            files = []
            
            # Get images
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT file_name, file_size, camera_type, bands FROM images WHERE flight_id = ?",
                    (flight_id,)
                )
                for row in cursor.fetchall():
                    files.append({
                        'type': 'image',
                        'name': row[0],
                        'size_mb': row[1] / (1024 * 1024),
                        'camera_type': row[2],
                        'bands': row[3]
                    })
            
            # Get ROS bags
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT file_name, file_size, duration, message_count FROM rosbags WHERE flight_id = ?",
                    (flight_id,)
                )
                for row in cursor.fetchall():
                    files.append({
                        'type': 'rosbag',
                        'name': row[0],
                        'size_mb': row[1] / (1024 * 1024),
                        'duration': row[2] or 0,
                        'message_count': row[3] or 0
                    })
            
            # Get YAML files (flight metadata)
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM campaigns WHERE id = ?",
                    (campaign_id,)
                )
                campaign = cursor.fetchone()
                if campaign:
                    # Check if flight metadata YAML exists
                    yaml_path = f"{campaign[0]}/drone-imagery/{flight_id}/flight_metadata.yaml"
                    if os.path.exists(yaml_path):
                        files.append({
                            'type': 'yaml',
                            'name': 'flight_metadata.yaml',
                            'size_mb': os.path.getsize(yaml_path) / (1024 * 1024)
                        })
            
            return files
        except Exception as e:
            logging.error(f"Error listing flight files: {e}")
            return []

    def delete_campaign(self, campaign_id: str) -> Tuple[bool, str]:
        """Delete a campaign and all its associated data (cascade deletion)."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # First, verify the campaign exists
                cursor.execute("SELECT id, name FROM campaigns WHERE id = ?", (campaign_id,))
                campaign = cursor.fetchone()
                if not campaign:
                    return False, f"Campaign with ID '{campaign_id}' not found"
                
                campaign_name = campaign[1]
                
                # Get all flight IDs for this campaign
                cursor.execute("SELECT id FROM flights WHERE campaign_id = ?", (campaign_id,))
                flight_ids = [row[0] for row in cursor.fetchall()]
                
                # Delete all images for flights in this campaign
                if flight_ids:
                    placeholders = ','.join('?' * len(flight_ids))
                    cursor.execute(f"DELETE FROM images WHERE flight_id IN ({placeholders})", flight_ids)
                    images_deleted = cursor.rowcount
                    
                    # Delete all ROS bags for flights in this campaign
                    cursor.execute(f"DELETE FROM rosbags WHERE flight_id IN ({placeholders})", flight_ids)
                    rosbags_deleted = cursor.rowcount
                    
                    # Delete all flight-specific data tables
                    for flight_id in flight_ids:
                        # Delete MUAS data
                        cursor.execute("DELETE FROM muas_flight_data WHERE flight_id = ?", (flight_id,))
                        # Delete Mavic2 data
                        cursor.execute("DELETE FROM mavic2_flight_data WHERE flight_id = ?", (flight_id,))
                        # Delete Seeding UAS data
                        cursor.execute("DELETE FROM seeding_uas_flight_data WHERE flight_id = ?", (flight_id,))
                    
                    # Delete all flights
                    cursor.execute("DELETE FROM flights WHERE campaign_id = ?", (campaign_id,))
                    flights_deleted = cursor.rowcount
                else:
                    images_deleted = rosbags_deleted = flights_deleted = 0
                
                # Finally, delete the campaign itself
                cursor.execute("DELETE FROM campaigns WHERE id = ?", (campaign_id,))
                campaign_deleted = cursor.rowcount
                
                conn.commit()
                
                return True, f"Successfully deleted campaign '{campaign_name}' (ID: {campaign_id}). " \
                           f"Deleted: {flights_deleted} flights, {images_deleted} images, {rosbags_deleted} ROS bags"
                
        except Exception as e:
            logging.error(f"Error deleting campaign {campaign_id}: {e}")
            return False, f"Error deleting campaign: {e}"

    def list_images(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """List all images in the database with pagination."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, file_name, file_type, file_size, camera_make, camera_model, 
                           date_taken, tags, description, date_added
                    FROM images 
                    ORDER BY date_added DESC 
                    LIMIT ? OFFSET ?
                ''', (limit, offset))
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        'id': row[0],
                        'file_name': row[1],
                        'file_type': row[2],
                        'file_size': row[3],
                        'camera_make': row[4],
                        'camera_model': row[5],
                        'date_taken': row[6],
                        'tags': row[7],
                        'description': row[8],
                        'date_added': row[9]
                    })
                return results
        except Exception as e:
            logging.error(f"Error listing images: {e}")
            return []

    def get_count(self) -> int:
        """Get total count of images in the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT COUNT(*) FROM images')
                return cursor.fetchone()[0]
        except Exception as e:
            logging.error(f"Error getting image count: {e}")
            return 0

    def delete_image(self, image_id: int) -> bool:
        """Delete an image from the database by its ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM images WHERE id = ?', (image_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logging.error(f"Error deleting image {image_id}: {e}")
            return False

    def get_image_metadata(self, image_id: int) -> Dict[str, Any]:
        """Get metadata for a specific image by its ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, file_name, file_type, file_size, camera_make, camera_model,
                           date_taken, tags, description, metadata, date_added
                    FROM images WHERE id = ?
                ''', (image_id,))
                
                row = cursor.fetchone()
                if not row:
                    return {}
                
                return {
                    'id': row[0],
                    'file_name': row[1],
                    'file_type': row[2],
                    'file_size': row[3],
                    'camera_make': row[4],
                    'camera_model': row[5],
                    'date_taken': row[6],
                    'tags': row[7],
                    'description': row[8],
                    'metadata': row[9],
                    'date_added': row[10]
                }
        except Exception as e:
            logging.error(f"Error getting image metadata for ID {image_id}: {e}")
            return {}

    def list_campaign_files(self, campaign_id):
        """List all flights and their file counts for a campaign."""
        try:
            flights = []
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, flight_type, pilot, date FROM flights WHERE campaign_id = ?",
                    (campaign_id,)
                )
                
                for row in cursor.fetchall():
                    flight_id, flight_type, pilot, date = row
                    
                    # Count images
                    with sqlite3.connect(self.db_path) as img_conn:
                        img_cursor = img_conn.cursor()
                        img_cursor.execute(
                            "SELECT COUNT(*) FROM images WHERE flight_id = ?",
                            (flight_id,)
                        )
                        image_count = img_cursor.fetchone()[0]
                    
                    # Count ROS bags
                    with sqlite3.connect(self.db_path) as bag_conn:
                        bag_cursor = bag_conn.cursor()
                        bag_cursor.execute(
                            "SELECT COUNT(*) FROM rosbags WHERE flight_id = ?",
                            (flight_id,)
                        )
                        rosbag_count = bag_cursor.fetchone()[0]
                    
                    # Check for YAML file
                    yaml_count = 0
                    with sqlite3.connect(self.db_path) as campaign_conn:
                        campaign_cursor = campaign_conn.cursor()
                        campaign_cursor.execute(
                            "SELECT name FROM campaigns WHERE id = ?",
                            (campaign_id,)
                        )
                        campaign = campaign_cursor.fetchone()
                        if campaign:
                            yaml_path = f"{campaign[0]}/drone-imagery/{flight_id}/flight_metadata.yaml"
                            if os.path.exists(yaml_path):
                                yaml_count = 1
                
                    flights.append({
                        'flight_id': flight_id,
                        'flight_type': flight_type,
                        'pilot': pilot,
                        'date': date,
                        'image_count': image_count,
                        'rosbag_count': rosbag_count,
                        'yaml_count': yaml_count
                    })
            
            return flights
        except Exception as e:
            logging.error(f"Error listing campaign files: {e}")
            return []

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Campaign Database Management")
    parser.add_argument("command", choices=["ingest", "list-campaigns", "list-flights", "flight-details", "delete-campaign"])
    parser.add_argument("--campaign-id", help="Campaign ID for list-flights or delete-campaign command")
    parser.add_argument("--flight-id", help="Flight ID for flight-details command")
    parser.add_argument("campaign_path", nargs="?", help="Path to campaign folder for ingest command")
    
    args = parser.parse_args()
    
    db = CampaignDB()
    
    if args.command == "ingest":
        if not args.campaign_path:
            print("Error: Campaign path required for ingest command")
            exit(1)
        
        print(f"Ingesting campaign from: {args.campaign_path}")
        success = db.ingest_campaign_folder(args.campaign_path)
        if success:
            print("✓ Campaign ingestion completed successfully")
        else:
            print("✗ Campaign ingestion failed")
    
    elif args.command == "list-campaigns":
        campaigns = db.list_campaigns()
        if campaigns:
            print(f"\nFound {len(campaigns)} campaign(s):")
            print("-" * 79)
            print(f"{'ID':<30} {'Name':<30} {'Location':<20} {'Created':<20}")
            print("-" * 79)
            for campaign in campaigns:
                location = campaign.get('location', 'N/A')
                location_display = location[:19] if location and location != 'N/A' else 'N/A'
                date_created = campaign.get('date_created', 'N/A')
                date_display = date_created[:19] if date_created and date_created != 'N/A' else 'N/A'
                print(f"{campaign['id']:<30} {campaign['name']:<30} {location_display:<20} {date_display:<20}")
        else:
            print("No campaigns found")
    
    elif args.command == "list-flights":
        if not args.campaign_id:
            print("Error: Campaign ID required for list-flights command")
            exit(1)
        
        flights = db.list_flights(args.campaign_id)
        if flights:
            print(f"\nFlights for campaign ID {args.campaign_id}:")
            print(f"Found {len(flights)} flight(s):")
            print("-" * 79)
            print(f"{'Flight ID':<30} {'Type':<15} {'Purpose':<25} {'Start':<20} {'Site':<20} {'Campaign':<20}")
            print("-" * 79)
            for flight in flights:
                purpose = flight.get('mission_purpose', 'N/A')[:24]
                start = flight.get('datetime_start', 'N/A')[:19]
                site = flight.get('site_name', 'N/A')[:19]
                campaign = flight.get('campaign_name', 'N/A')[:19]
                print(f"{flight['id']:<30} {flight.get('flight_type', 'N/A')[:14]:<15} {purpose:<25} {start:<20} {site:<20} {campaign:<20}")
        else:
            print("No flights found")
    
    elif args.command == "flight-details":
        if not args.flight_id:
            print("Error: Flight ID required for flight-details command")
            exit(1)

        flight_details = db.get_flight_details(args.flight_id)
        if not flight_details:
            print(f"Flight not found: {args.flight_id}")
            exit(1)

        print(f"Flight Details: {flight_details.get('campaign_name', 'Unknown')}")
        print("=" * 60)
        print(f"Flight ID: {flight_details.get('id', 'Unknown')}")
        print(f"Campaign: {flight_details.get('campaign_name', 'Unknown')}")
        print(f"Flight Type: {flight_details.get('flight_type', 'Unknown')}")
        print(f"Flight Number: {flight_details.get('flight_number', 'Unknown')}")
        print(f"Pilot: {flight_details.get('pilot', 'Unknown')}")
        print(f"Date: {flight_details.get('date', 'Unknown')}")
        print(f"Location: {flight_details.get('location', 'Unknown')}")
        print(f"Takeoff Time: {flight_details.get('takeoff_time', 'Unknown')}")
        print()

        # Display type-specific data
        flight_type = flight_details.get('flight_type', '')
        if flight_type == 'muas':
            print("MUAS Specific Data:")
            print(f"  Mission Planner: {flight_details.get('mission_planner', 'N/A')}")
            print(f"  Flight Altitude: {flight_details.get('flight_altitude', 'N/A')}")
            print(f"  Forward Overlap: {flight_details.get('forward_overlap', 'N/A')}")
            print(f"  Side Overlap: {flight_details.get('side_overlap', 'N/A')}")
            print(f"  Flight Velocity: {flight_details.get('flight_velocity', 'N/A')}")
            print(f"  Flight Path: {flight_details.get('flight_path_type', 'N/A')}")
            print(f"  H20T Images: {flight_details.get('h20t_wide_sd_images', 'N/A')}")
            print(f"  Sequoia Images: {flight_details.get('sequoia_rgb_sd', 'N/A')}")
            print(f"  LiDAR: {flight_details.get('lidar_present', 'N/A')}")
            print(f"  IMU: {flight_details.get('imu_present', 'N/A')}")
        elif flight_type == 'mavic2':
            print("Mavic2 Specific Data:")
            print(f"  Mission Planner: {flight_details.get('mission_planner', 'N/A')}")
            print(f"  Flight Altitude: {flight_details.get('flight_altitude', 'N/A')}")
            print(f"  Forward Overlap: {flight_details.get('forward_overlap', 'N/A')}")
            print(f"  Side Overlap: {flight_details.get('side_overlap', 'N/A')}")
            print(f"  Flight Velocity: {flight_details.get('flight_velocity', 'N/A')}")
            print(f"  Orientation: {flight_details.get('orientation', 'N/A')}")
        elif flight_type == 'seeding_uas':
            print("Seeding UAS Specific Data:")
            print(f"  Mission Type: {flight_details.get('mission_type', 'N/A')}")
            print(f"  Flight Altitude: {flight_details.get('flight_altitude', 'N/A')}")
            print(f"  Altitude Sensor: {flight_details.get('flight_altitude_sensor', 'N/A')}")
            print(f"  Flight Mode: {flight_details.get('flight_mode_during_data_collection', 'N/A')}")
            print(f"  Seed Capsules: {flight_details.get('number_of_seed_capsules_propelled', 'N/A')}")
            print(f"  IMU: {flight_details.get('imu_present', 'N/A')}")
            print(f"  Range Finder: {flight_details.get('range_finder_present', 'N/A')}")

        print()
        print("Data Summary:")
        print(f"  Images: {flight_details.get('image_count', 0)}")
        print(f"  ROS Bags: {flight_details.get('rosbag_count', 0)}")

        # Display sample image metadata
        if 'sample_images' in flight_details and flight_details['sample_images']:
            print()
            print("Sample Image Metadata:")
            for i, img in enumerate(flight_details['sample_images'][:2], 1):
                print(f"  {i}. {img['file_name']}")
                print(f"     Camera: {img['camera_make']} {img['camera_model']} ({img['camera_type']})")
                print(f"     Bands: {img['bands']}")
                if img['date_taken'] and img['date_taken'] != 'Unknown':
                    print(f"     Date: {img['date_taken']}")
                if img['tags']:
                    print(f"     Tags: {img['tags']}")
                if img['metadata'] and img['metadata'] != '{}':
                    try:
                        meta = json.loads(img['metadata'])
                        if 'error' not in meta:
                            print(f"     Metadata: {len(meta)} fields extracted")
                    except:
                        pass

        # Display ROS bag information
        if flight_details.get('rosbag_count', 0) > 0:
            print(f"\nROS Bags ({flight_details.get('rosbag_count', 0)}):")
            print("-" * 40)
            
            # Query ROS bags for this flight
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT file_name, duration, message_count, topics, sensor_types, file_size
                    FROM rosbags WHERE flight_id = ?
                ''', (args.flight_id,))
                
                rosbags = cursor.fetchall()
                for bag in rosbags:
                    file_name, duration, msg_count, topics, sensors, size = bag
                    print(f"  {file_name}")
                    print(f"     Size: {size} bytes")
                    
                    if duration and duration > 0:
                        print(f"     Duration: {duration} seconds")
                    if msg_count and msg_count > 0:
                        print(f"     Messages: {msg_count}")
                        
                    # Parse and display topics
                    try:
                        topics_data = json.loads(topics) if topics else {}
                        if topics_data:
                            print(f"     Topics: {len(topics_data)}")
                            for topic_name, topic_info in list(topics_data.items())[:3]:  # Show first 3 topics
                                msg_type = topic_info.get('message_type', 'Unknown')
                                msg_count = topic_info.get('message_count', 0)
                                print(f"       • {topic_name}: {msg_type} ({msg_count} msgs)")
                            if len(topics_data) > 3:
                                print(f"       ... and {len(topics_data) - 3} more topics")
                    except:
                        pass
                        
                    # Parse and display sensor types
                    try:
                        sensors_data = json.loads(sensors) if sensors else {}
                        if sensors_data:
                            active_sensors = [k for k, v in sensors_data.items() if v is True]
                            if active_sensors:
                                print(f"     Sensors: {', '.join(active_sensors)}")
                    except:
                        pass
                    print()
        else:
            print("\nROS Bags: None")

        print()
        print(f"Notes: {flight_details.get('notes', 'No notes available')}") 
    
    elif args.command == "delete-campaign":
        if not args.campaign_id:
            print("Error: Campaign ID required for delete-campaign command")
            exit(1)
        
        # Show confirmation prompt
        print(f"WARNING: This will permanently delete campaign '{args.campaign_id}' and ALL associated data!")
        print("This includes:")
        print("  - All flights in the campaign")
        print("  - All images in those flights")
        print("  - All ROS bags in those flights")
        print("  - All flight-specific metadata")
        print()
        
        confirm = input("Are you sure you want to proceed? Type 'DELETE' to confirm: ")
        if confirm != "DELETE":
            print("Campaign deletion cancelled.")
            exit(0)
        
        print(f"Deleting campaign: {args.campaign_id}")
        success, message = db.delete_campaign(args.campaign_id)
        if success:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")
            exit(1)
