#!/usr/bin/env python3
"""
Garrulus Dataset Search Examples
This script demonstrates all available search and query functions.
Run with: python3 lib/search_examples.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from campaign_db import CampaignDB
from lib import search_images, search_rosbags, search_files

def main():
    """Demonstrate all available search and query functions with examples."""
    print("GARRULUS DATASET SEARCH EXAMPLES")
    print("=" * 60)
    print("This script demonstrates all available search and query functions.")
    print("=" * 60)
    
    # Initialize database
    db = CampaignDB()
    
    # 1. Campaign Search Examples
    print("\n1. CAMPAIGN SEARCH EXAMPLES")
    print("-" * 40)
    
    print("1.1 Search campaigns by query:")
    campaigns = db.search_campaigns('field')
    print(f"   campaigns = db.search_campaigns('field')")
    print(f"   Found {len(campaigns)} campaigns with 'field'")
    for campaign in campaigns:
        print(f"   - {campaign[1]} (ID: {campaign[0]})")
    
    print("\n1.2 Get all campaigns:")
    all_campaigns = db.search_campaigns()
    print(f"   campaigns = db.search_campaigns()")
    print(f"   Found {len(all_campaigns)} total campaigns")
    for campaign in all_campaigns:
        print(f"   - {campaign[1]} (ID: {campaign[0]})")
    
    # 2. Flight Search Examples
    print("\n2. FLIGHT SEARCH EXAMPLES")
    print("-" * 40)
    
    print("2.1 Search flights by type:")
    muas_flights = db.search_flights(flight_type='muas')
    print(f"   flights = db.search_flights(flight_type='muas')")
    print(f"   Found {len(muas_flights)} MUAS flights")
    for flight in muas_flights:
        print(f"   - {flight[2]} (Type: {flight[3]}, Pilot: {flight[4]})")
    
    print("\n2.2 Search flights by query:")
    pilot_flights = db.search_flights(query='Rahim')
    print(f"   flights = db.search_flights(query='Rahim')")
    print(f"   Found {len(pilot_flights)} flights with 'Rahim'")
    for flight in pilot_flights:
        print(f"   - {flight[2]} (Pilot: {flight[4]})")
    
    print("\n2.3 Get all flights:")
    all_flights = db.search_flights()
    print(f"   flights = db.search_flights()")
    print(f"   Found {len(all_flights)} total flights")
    for flight in all_flights:
        print(f"   - {flight[2]} (Type: {flight[3]}, Pilot: {flight[4]})")
    
    # 3. Advanced Sensor Search Examples
    print("\n3. ADVANCED SENSOR SEARCH EXAMPLES")
    print("-" * 40)
    
    print("3.1 Search by lidar configuration:")
    lidar_results = db.search_by_sensor_config(lidar_present=True)
    print(f"   sensor_results = db.search_by_sensor_config(lidar_present=True)")
    print(f"   Found {len(lidar_results)} flights with lidar")
    
    print("\n3.2 Search by lidar orientation:")
    horizontal_lidar = db.search_by_sensor_config(
        lidar_present=True,
        lidar_orientation='horizontal'
    )
    print(f"   sensor_results = db.search_by_sensor_config(")
    print(f"       lidar_present=True,")
    print(f"       lidar_orientation='horizontal'")
    print(f"   )")
    print(f"   Found {len(horizontal_lidar)} flights with horizontal lidar")
    
    print("\n3.3 Search by IMU configuration:")
    imu_results = db.search_by_sensor_config(imu_present=True)
    print(f"   sensor_results = db.search_by_sensor_config(imu_present=True)")
    print(f"   Found {len(imu_results)} flights with IMU")
    
    print("\n3.4 Search by flight type and sensors:")
    muas_sensor_results = db.search_by_sensor_config(
        flight_type='muas',
        lidar_present=True,
        imu_present=True
    )
    print(f"   sensor_results = db.search_by_sensor_config(")
    print(f"       flight_type='muas',")
    print(f"       lidar_present=True,")
    print(f"       imu_present=True")
    print(f"   )")
    print(f"   Found {len(muas_sensor_results)} MUAS flights with lidar and IMU")
    
    # 4. Library Search Examples
    print("\n4. LIBRARY SEARCH EXAMPLES")
    print("-" * 40)
    
    print("4.1 Search images:")
    images = search_images()
    print(f"   images = search_images()")
    print(f"   Found {len(images)} total images")
    
    h20t_images = search_images(h20t_orientation='Horizontal')
    print(f"   h20t_images = search_images(h20t_orientation='Horizontal')")
    print(f"   Found {len(h20t_images)} H20T horizontal images")
    
    print("\n4.2 Search ROS bags:")
    rosbags = search_rosbags()
    print(f"   rosbags = search_rosbags()")
    print(f"   Found {len(rosbags)} total ROS bags")
    
    sensor_rosbags = search_rosbags(sensors=['IMU', 'lidar'])
    print(f"   sensor_rosbags = search_rosbags(sensors=['IMU', 'lidar'])")
    print(f"   Found {len(sensor_rosbags)} ROS bags with IMU and lidar")
    
    print("\n4.3 Cross-data-type search:")
    all_files = search_files()
    print(f"   all_files = search_files()")
    print(f"   Found {len(all_files)} total files")
    
    horizontal_files = search_files(h20t_orientation='Horizontal')
    print(f"   horizontal_files = search_files(h20t_orientation='Horizontal')")
    print(f"   Found {len(horizontal_files)} files with H20T horizontal orientation")
    
    print("\n4.4 User Example 1: Image search with date range and multiple sensors")
    print("   Datatype: image, date: 2023-3-4 to 2024-12-28, sensor: [h20t-wide, h20t-zoom]")
    user_example_1 = search_images(
        date_from="2023-3-4",
        date_to="2024-12-28",
        sensors=["h20t-wide", "h20t-zoom"]
    )
    print(f"   user_example_1 = search_images(")
    print(f"       date_from='2023-3-4',")
    print(f"       date_to='2024-12-28',")
    print(f"       sensors=['h20t-wide', 'h20t-zoom']")
    print(f"   )")
    print(f"   Found {len(user_example_1)} images")
    for i, result in enumerate(user_example_1[:2]):
        print(f"   {i+1}. {result.file_path}")
        print(f"      Camera: {result.camera_make} {result.camera_model}")
    
    print("\n4.5 User Example 2: ROS bag search with multiple criteria")
    print("   Datatype: rosbag, sensor: [IMU, lidar, multi spectral], time: 12:00-18:00")
    print("   date: 2024-2-1 to 2024-4-30, Lidar-orientation: Horizontal, Multi-spectral-pos: Belly")
    user_example_2 = search_rosbags(
        date_from="2024-2-1",
        date_to="2024-4-30",
        time_from="12:00",
        time_to="18:00",
        sensors=["IMU", "lidar", "multi spectral"],
        lidar_position="Horizontal",
        multispectral_position="Belly"
    )
    print(f"   user_example_2 = search_rosbags(")
    print(f"       date_from='2024-2-1',")
    print(f"       date_to='2024-4-30',")
    print(f"       time_from='12:00',")
    print(f"       time_to='18:00',")
    print(f"       sensors=['IMU', 'lidar', 'multi spectral'],")
    print(f"       lidar_position='Horizontal',")
    print(f"       multispectral_position='Belly'")
    print(f"   )")
    print(f"   Found {len(user_example_2)} ROS bags")
    for i, result in enumerate(user_example_2[:2]):
        print(f"   {i+1}. {result.file_path}")
        print(f"      Size: {result.file_size} bytes")
    
    print("\n4.6 User Example 3: Cross-data-type search with H20T orientation")
    print("   Date: 2024-1-20 to 2025-1-20, H20T-orientation: Horizontal")
    user_example_3 = search_files(
        date_from="2024-1-20",
        date_to="2025-1-20",
        h20t_orientation="Horizontal"
    )
    print(f"   user_example_3 = search_files(")
    print(f"       date_from='2024-1-20',")
    print(f"       date_to='2025-1-20',")
    print(f"       h20t_orientation='Horizontal'")
    print(f"   )")
    print(f"   Found {len(user_example_3)} files")
    
    # Group by data type
    by_type = {}
    for result in user_example_3:
        data_type = result.data_type.value
        if data_type not in by_type:
            by_type[data_type] = []
        by_type[data_type].append(result)
    
    for data_type, type_results in by_type.items():
        print(f"   {data_type.upper()}: {len(type_results)} files")
        for i, result in enumerate(type_results[:2]):
            print(f"     {i+1}. {result.file_path}")
    
    # 5. Combined Search Examples
    print("\n5. COMBINED SEARCH EXAMPLES")
    print("-" * 40)
    
    print("5.1 Find campaign and its flights:")
    campaign = db.search_campaigns('field')[0] if db.search_campaigns('field') else None
    if campaign:
        print(f"   Campaign: {campaign[1]}")
        campaign_flights = db.search_flights(campaign_id=campaign[0])
        print(f"   campaign_flights = db.search_flights(campaign_id='{campaign[0]}')")
        print(f"   Found {len(campaign_flights)} flights in this campaign")
        for flight in campaign_flights:
            print(f"   - {flight[2]} (Type: {flight[3]})")
    
    print("\n5.2 Find MUAS flights with specific sensors:")
    muas_flights = db.search_flights(flight_type='muas')
    for flight in muas_flights:
        print(f"   Flight: {flight[2]}")
        sensor_config = db.search_by_sensor_config(
            flight_type='muas',
            lidar_present=True
        )
        print(f"   Has lidar: {len(sensor_config) > 0}")
    
    # 6. Data Analysis Examples
    print("\n6. DATA ANALYSIS EXAMPLES")
    print("-" * 40)
    
    print("6.1 Camera breakdown:")
    all_images = search_images()
    cameras = {}
    for img in all_images:
        make = img.camera_make or "Unknown"
        model = img.camera_model or "Unknown"
        camera = f"{make} {model}"
        cameras[camera] = cameras.get(camera, 0) + 1
    
    print("   Camera types found:")
    for camera, count in cameras.items():
        print(f"   - {camera}: {count} images")
    
    print("\n6.2 File type breakdown:")
    file_types = {}
    for img in all_images:
        if img.file_type:
            ft = img.file_type.value
            file_types[ft] = file_types.get(ft, 0) + 1
    
    print("   File types found:")
    for ft, count in file_types.items():
        print(f"   - {ft}: {count} files")
    
    print("\n6.3 Multispectral analysis:")
    multispectral = [img for img in all_images if img.camera_make == 'Parrot']
    print(f"   Found {len(multispectral)} multispectral images")
    
    bands = {}
    for img in multispectral:
        if 'RED' in img.file_path:
            bands['RED (660 nm)'] = bands.get('RED (660 nm)', 0) + 1
        elif 'GRE' in img.file_path:
            bands['GREEN (550 nm)'] = bands.get('GREEN (550 nm)', 0) + 1
        elif 'NIR' in img.file_path:
            bands['NIR (Near Infrared)'] = bands.get('NIR (Near Infrared)', 0) + 1
        else:
            bands['Other'] = bands.get('Other', 0) + 1
    
    print("   Spectral bands:")
    for band, count in bands.items():
        print(f"   - {band}: {count} files")
    
    # 7. Summary
    print("\n7. SUMMARY")
    print("-" * 40)
    
    print("Available search functions:")
    print("   Database searches:")
    print("   - db.search_campaigns(query)")
    print("   - db.search_flights(query, flight_type, campaign_id)")
    print("   - db.search_by_sensor_config(lidar_present, lidar_orientation, imu_present, camera_type, flight_type)")
    print()
    print("   Library searches:")
    print("   - search_images(date_from, date_to, sensors, h20t_orientation)")
    print("   - search_rosbags(date_from, date_to, time_from, time_to, sensors, lidar_position, multispectral_position)")
    print("   - search_files(date_from, date_to, h20t_orientation)")
    
    print("\nAll search examples completed successfully!")
    print("You can copy any of these examples for your own use.")

if __name__ == "__main__":
    main()
