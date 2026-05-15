#!/usr/bin/env python3
"""
Image Parsers CLI

A comprehensive command-line interface for parsing image metadata and managing image databases.
"""

import argparse
import sys
import os
import json


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from parser.jpeg_parser import JPEGParser
from parser.tiff_parser import TIFFParser
from parser.bag_parser import BagParser


# Import the real database logic
from campaign_db import CampaignDB

def parse_file(filepath: str) -> dict:
    """Parse metadata from a single file using the appropriate parser."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    
    _, ext = os.path.splitext(filepath.lower())
    
    # Select parser based on file extension
    if ext in [".jpg", ".jpeg"]:
        parser = JPEGParser(filepath)
    elif ext in [".tif", ".tiff"]:
        parser = TIFFParser(filepath)
    elif ext in [".bag"]:
        parser = BagParser(filepath)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")
    
    return parser.parse()

def clean_metadata_for_json(metadata: dict) -> dict:
    """Clean metadata dictionary to make it JSON serializable."""
    #Clean metadata by converting bytes to strings for JSON output.
    clean_metadata = {}
    for key, value in metadata.items():
        if isinstance(value, bytes):
            try:
                value = value.decode(errors="ignore").strip("\x00")
            except Exception:
                value = str(value)
        clean_metadata[key] = value
    return clean_metadata

def cmd_parse(args):
    """Parse metadata from a file and display the results."""
    try:
        metadata = parse_file(args.filepath)
        clean_metadata = clean_metadata_for_json(metadata)
        
        # Check for empty or "no exif" metadata
        if not clean_metadata or (
            len(clean_metadata) == 1 and "info" in clean_metadata and 
            "no exif" in clean_metadata["info"].lower()
        ):
            print(f"Error: Could not parse metadata from file: {args.filepath}", file=sys.stderr)
            sys.exit(2)
        
        # Output as formatted JSON
        print(json.dumps(clean_metadata, indent=2, ensure_ascii=False))
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(3)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(2)

def cmd_add(args):
    """Add an image or ROS bag file to the database."""
    db = CampaignDB()
    tags = [tag.strip() for tag in args.tags.split(',')] if args.tags else None
    
    # Parse metadata unless --no-metadata flag is used
    parse_metadata = not getattr(args, 'no_metadata', False)
    
    # Check if input is a file or directory
    if os.path.isfile(args.image_path):
        # Single file
        success, result = db.add_image(args.image_path, tags, args.description, parse_metadata)
        if success:
            print(f"✓ Added (ID: {result})")
            if parse_metadata:
                print(f"  └─ Metadata parsed and stored")
        else:
            print(f"✗ Failed: {result}")
            sys.exit(1)
    elif os.path.isdir(args.image_path):
        # scan for supported image files
        supported_extensions = {'.jpg', '.jpeg', '.tif', '.tiff', '.bag'}
        added_count = 0
        failed_count = 0
        skipped_count = 0
        
        print(f"Scanning directory: {args.image_path}")
        print(f"Supported formats: {', '.join(supported_extensions)}")
        print("-" * 60)
        
        for root, dirs, files in os.walk(args.image_path):
            for file in files:
                file_path = os.path.join(root, file)
                _, ext = os.path.splitext(file.lower())
                
                if ext in supported_extensions:
                    print(f"Processing: {file}...", end=" ")
                    success, result = db.add_image(file_path, tags, args.description, parse_metadata)
                    
                    if success:
                        print(f"✓ Added (ID: {result})")
                        added_count += 1
                    else:
                        if "already exists" in str(result):
                            print(f"⏭ Skipped (already exists)")
                            skipped_count += 1
                        else:
                            print(f"✗ Failed: {result}")
                            failed_count += 1
                else:
                    # Skip unsupported files
                    pass
        
        print("-" * 60)
        print(f"Summary: {added_count} added, {skipped_count} skipped, {failed_count} failed")
        
        if failed_count > 0:
            sys.exit(1)
    else:
        print(f"Error: Path does not exist: {args.image_path}", file=sys.stderr)
        sys.exit(1)

def cmd_search(args):
    """Search for campaigns, flights, files, or sensor configurations."""
    db = CampaignDB()
    
    # Parse tags
    tags = None
    if args.tags:
        tags = [tag.strip() for tag in args.tags.split(',') if args.tags.strip()]
    
    # Check if this is a campaign or flight search
    if args.campaign:
        # Search for campaigns
        campaigns = db.search_campaigns(args.query)
        if not campaigns:
            print("No campaigns found.")
            return
        
        print(f"Found {len(campaigns)} campaign(s):")
        print("=" * 80)
        for campaign in campaigns:
            print(f"Campaign ID: {campaign[0]}")
            print(f"Name: {campaign[1]}")
            print(f"Description: {campaign[2] or 'None'}")
            print(f"Location: {campaign[3] or 'None'}")
            print(f"Date Created: {campaign[4]}")
            print("-" * 80)
        return
    
    elif args.flight:
        # Search for flights
        flights = db.search_flights(args.query, args.flight_type, args.campaign_id)
        if not flights:
            print("No flights found.")
            return
        
        print(f"Found {len(flights)} flight(s):")
        print("=" * 80)
        for flight in flights:
            print(f"Flight ID: {flight[0]}")
            print(f"Campaign ID: {flight[1]}")
            print(f"Flight Type: {flight[2]}")
            print(f"Flight Number: {flight[3]}")
            print(f"Pilot: {flight[4]}")
            print(f"Date: {flight[5]}")
            print(f"Location: {flight[6]}")
            print(f"Takeoff Time: {flight[7]}")
            print("-" * 80)
        return
    
    elif args.sensor_search:
        # Advanced sensor search
        sensor_results = db.search_by_sensor_config(
            lidar_orientation=args.lidar_orientation,
            lidar_present=args.lidar_present,
            imu_present=args.imu_present,
            camera_type=args.camera_type,
            flight_type=args.flight_type
        )
        
        if not sensor_results:
            print("No flights found with the specified sensor configuration.")
            return
        
        print(f"Found {len(sensor_results)} flight(s) with matching sensor configuration:")
        print("=" * 80)
        for result in sensor_results:
            print(f"Flight ID: {result['flight_id']}")
            print(f"Flight Type: {result['flight_type']}")
            print(f"Pilot: {result['pilot']}")
            print(f"Date: {result['date']}")
            print(f"Location: {result['location']}")
            
            # Show sensor configuration
            if result['flight_type'] == 'muas':
                print(f"Lidar Present: {result.get('lidar_present', 'N/A')}")
                print(f"Lidar Orientation: {result.get('lidar_orientation', 'N/A')}")
                print(f"IMU Present: {result.get('imu_present', 'N/A')}")
                print(f"Camera: {result.get('camera', 'N/A')}")
                print(f"Sequoia RGB: {result.get('sequoia_rgb_ros', 'N/A')}")
                print(f"Sequoia Multispec: {result.get('sequoia_multispec_ros', 'N/A')}")
            elif result['flight_type'] == 'mavic2':
                print(f"Camera Wide: {result.get('camera_wide_sd_images', 'N/A')}")
                print(f"Orientation: {result.get('orientation', 'N/A')}")
            elif result['flight_type'] == 'seeding_uas':
                print(f"IMU Present: {result.get('imu_present', 'N/A')}")
                print(f"Range Finder: {result.get('range_finder_present', 'N/A')}")
            
            print("-" * 80)
        return
    
    elif args.list_files:
        # List files under specific campaign/flight
        if args.campaign_id and args.flight_id:
            # List files for specific flight
            files = db.list_flight_files(args.campaign_id, args.flight_id)
            if not files:
                print(f"No files found for flight {args.flight_id} in campaign {args.campaign_id}")
                return
            
            print(f"Files for flight {args.flight_id} in campaign {args.campaign_id}:")
            print("=" * 80)
            
            # Group files by type
            images = [f for f in files if f['type'] == 'image']
            rosbags = [f for f in files if f['type'] == 'rosbag']
            yamls = [f for f in files if f['type'] == 'yaml']
            
            if images:
                print(f"\nIMAGES ({len(images)}):")
                print("-" * 40)
                for img in images:
                    print(f"  {img['name']} ({img['camera_type'] or 'Unknown'}) - {img['size_mb']:.1f}MB")
            
            if rosbags:
                print(f"\nROS BAGS ({len(rosbags)}):")
                print("-" * 40)
                for bag in rosbags:
                    print(f"  {bag['name']} - {bag['duration']:.1f}s, {bag['message_count']} messages")
            
            if yamls:
                print(f"\nYAML FILES ({len(yamls)}):")
                print("-" * 40)
                for yaml_file in yamls:
                    print(f"  {yaml_file['name']} - {yaml_file['size_mb']:.1f}MB")
            
            print(f"\nTotal: {len(files)} files")
            
        elif args.campaign_id:
            # List all flights and their file counts for a campaign
            campaign_files = db.list_campaign_files(args.campaign_id)
            if not campaign_files:
                print(f"No files found for campaign {args.campaign_id}")
                return
            
            print(f"Files for campaign {args.campaign_id}:")
            print("=" * 80)
            
            for flight_info in campaign_files:
                print(f"\nFlight: {flight_info['flight_id']} ({flight_info['flight_type']})")
                print(f"Pilot: {flight_info['pilot']} | Date: {flight_info['date']}")
                print(f"Images: {flight_info['image_count']} | ROS Bags: {flight_info['rosbag_count']} | YAML: {flight_info['yaml_count']}")
                print("-" * 40)
            
            # Show totals
            total_images = sum(f['image_count'] for f in campaign_files)
            total_rosbags = sum(f['rosbag_count'] for f in campaign_files)
            total_yamls = sum(f['yaml_count'] for f in campaign_files)
            print(f"\nCampaign Totals: {total_images} images, {total_rosbags} ROS bags, {total_yamls} YAML files")
        
        else:
            print("Please specify either --campaign-id or both --campaign-id and --flight-id")
        return
    
    # Search for all file types using search library
    from lib.search_engine import SearchEngine
    search_engine = SearchEngine('campaign_db.db')
    
    # Convert CLI arguments to search parameters
    if args.type:
        if args.type.startswith('.'):
            file_type = args.type[1:]  # Remove the dot
        else:
            file_type = args.type
    else:
        file_type = None
    
    # Search for all files (images, bags, etc.)
    results = search_engine.search_files()
    
    # Filter results based on query and type if provided
    filtered_results = []
    for result in results:
        # Filter by query (search in filename)
        if args.query and args.query.lower() not in result.file_path.lower():
            continue
        
        # Filter by file type - handle both file_type.value and direct string comparison
        if file_type:
            # Check file extension in path
            file_ext = result.file_path.lower().split('.')[-1] if '.' in result.file_path else ''
            # Also check file_type.value if it exists
            type_match = False
            if result.file_type and hasattr(result.file_type, 'value'):
                type_match = file_type.lower() in result.file_type.value.lower()
            elif file_ext:
                type_match = file_type.lower() == file_ext.lower()
            
            if not type_match:
                continue
            
        filtered_results.append(result)
    
    results = filtered_results
    
    if not results:
        print("No data found.")
        return
    
    print(f"Found {len(results)} file(s):")
    
    if args.show_metadata:
        # Show detailed view with metadata
        for i, result in enumerate(results, 1):
            print(f"\n{'='*80}")
            print(f"Result {i}:")
            print(f"{'='*80}")
            print(f"File: {result.file_path}")
            # Handle file type display - bag files might have None file_type
            if result.file_type and hasattr(result.file_type, 'value'):
                print(f"Type: {result.file_type.value}")
            else:
                # Extract file extension from path
                file_ext = result.file_path.split('.')[-1].upper() if '.' in result.file_path else 'UNKNOWN'
                print(f"Type: {file_ext}")
            
            print(f"Size: {result.file_size / (1024*1024):.1f}MB" if result.file_size >= 1024*1024 else f"Size: {result.file_size / 1024:.0f}KB")
            
            # Show data type specific information
            if result.data_type and hasattr(result.data_type, 'value'):
                if result.data_type.value == 'ROSBAG':
                    print(f"Data Type: ROS Bag")
                    # Show bag-specific metadata if available
                    if result.metadata:
                        duration = result.metadata.get('duration_seconds', 'N/A')
                        messages = result.metadata.get('total_messages', 'N/A')
                        topics = result.metadata.get('total_topics', 'N/A')
                        print(f"Duration: {duration}s | Messages: {messages} | Topics: {topics}")
                else:
                    print(f"Data Type: {result.data_type.value}")
            
            print(f"Camera: {result.camera_make} {result.camera_model}")
            print(f"Flight: {result.flight_id}")
            print(f"Date Taken: {result.date_taken}")
            print(f"Tags: {result.tags or 'None'}")
            print(f"Description: {result.description or 'None'}")
            
            # Show metadata
            if result.metadata:
                print(f"\nMetadata:")
                print(f"{'-'*40}")
                print(json.dumps(result.metadata, indent=2, ensure_ascii=False))
            else:
                print(f"\nMetadata: None")
    else:
        # Show compact table view (existing behavior)
        print("-" * 80)
        print(f"{'Type':<6} {'Size':<10} {'Name':<30} {'Tags':<20}")
        print("-" * 80)
        
        for result in results:
            # Format size
            size_mb = result.file_size / (1024 * 1024)
            size_str = f"{size_mb:.1f}MB" if size_mb >= 1 else f"{result.file_size / 1024:.0f}KB"
            
            # Get filename from path
            file_name = result.file_path.split('/')[-1]
            
            # Truncate name
            if len(file_name) > 28:
                file_name = file_name[:25] + "..."
            
            # Truncate tags
            tags = result.tags or ""
            if len(tags) > 18:
                tags = tags[:15] + "..."
            
            # Handle file type display for table view
            if result.file_type and hasattr(result.file_type, 'value'):
                type_str = result.file_type.value
            else:
                # Extract file extension from path
                file_ext = result.file_path.split('.')[-1].upper() if '.' in result.file_path else 'UNKNOWN'
                type_str = file_ext
            
            print(f"{type_str:<6} {size_str:<10} {file_name:<30} {tags:<20}")

def cmd_list(args):
    """List images in the database with optional filtering."""
    db = CampaignDB()
    results = db.list_images(args.limit, args.offset)
    total_count = db.get_count()
    if not results:
        print("No files in database.")
        return
    print(f"Database contains {total_count} file(s):")
    print("-" * 80)
    print(f"{'ID':<4} {'Type':<6} {'Size':<10} {'Name':<30} {'Tags':<20}")
    print("-" * 80)
    for row in results:
        image_id = row['id']
        file_name = row['file_name']
        file_type = row['file_type']
        file_size = row['file_size']
        tags = row['tags'] or ""
        description = row['description'] or ""
        date_added = row['date_added']
        
        size_mb = file_size / (1024 * 1024)
        size_str = f"{size_mb:.1f}MB" if size_mb >= 1 else f"{file_size / 1024:.0f}KB"
        if len(file_name) > 28:
            file_name = file_name[:25] + "..."
        if len(tags) > 18:
            tags = tags[:15] + "..."
        
        print(f"{image_id:<4} {file_type:<6} {size_str:<10} {file_name:<30} {tags:<20}")

def cmd_delete(args):
    """Delete an image from the database by its ID."""
    db = CampaignDB()
    if db.delete_image(args.image_id):
        print(f"✓ Successfully deleted file ID {args.image_id}")
    else:
        print(f"✗ File ID {args.image_id} not found")
        sys.exit(1)

def cmd_metadata(args):
    """Display detailed metadata for a specific image."""
    db = CampaignDB()
    metadata = db.get_image_metadata(args.image_id)
    if metadata:
        print(f"Metadata for file ID {args.image_id}:")
        print(json.dumps(metadata, indent=2, ensure_ascii=False))
    else:
        print(f"No metadata found for file ID {args.image_id}")

def cmd_ingest(args):
    """Ingest a campaign folder and add all flights, images, and ROS bags."""
    db = CampaignDB()
    campaign_path = args.campaign_path
    
    if not os.path.exists(campaign_path):
        print(f"Error: Campaign path '{campaign_path}' does not exist.")
        return
    
    print(f"Ingesting campaign: {campaign_path}")
    
    # Handle tagging configuration
    tagging_config = None
    if args.tag_config:
        try:
            import json
            with open(args.tag_config, 'r') as f:
                tagging_config = json.load(f)
            print(f"Loaded tagging configuration from: {args.tag_config}")
        except Exception as e:
            print(f"Warning: Could not load tagging config: {e}")
    
    try:
        # Use the updated ingest_campaign_folder method with tagging support
        db.ingest_campaign_folder(
            campaign_path, 
            default_tags=args.tags,
            default_description=args.description,
            tagging_config=tagging_config
        )
        print(f"✓ Successfully ingested campaign: {campaign_path}")
    except Exception as e:
        print(f"✗ Error ingesting campaign: {e}")

def cmd_list_campaigns(args):
    """List all campaigns in the database."""
    db = CampaignDB()
    campaigns = db.search_campaigns()
    
    if not campaigns:
        print("No campaigns found in the database.")
        return
    
    print(f"Found {len(campaigns)} campaign(s):")
    print("=" * 80)
    for campaign in campaigns:
        print(f"Campaign ID: {campaign[0]}")
        print(f"Name: {campaign[1]}")
        print(f"Description: {campaign[2] or 'None'}")
        print(f"Location: {campaign[3] or 'None'}")
        print(f"Date Created: {campaign[4]}")
        print("-" * 80)

def cmd_list_flights(args):
    """List flights in the database, optionally filtered by campaign."""
    """Handle the 'list-flights' command."""
    db = CampaignDB()
    flights = db.search_flights(campaign_id=args.campaign_id)
    
    if not flights:
        print(f"No flights found for campaign ID: {args.campaign_id}")
        return
    
    print(f"Found {len(flights)} flight(s) for campaign {args.campaign_id}:")
    print("=" * 80)
    for flight in flights:
        print(f"Flight ID: {flight[0]}")
        print(f"Campaign ID: {flight[1]}")
        print(f"Flight Type: {flight[2]}")
        print(f"Flight Number: {flight[3]}")
        print(f"Pilot: {flight[4]}")
        print(f"Date: {flight[5]}")
        print(f"Location: {flight[6]}")
        print(f"Takeoff Time: {flight[7]}")
        print("-" * 80)

def cmd_delete_campaign(args):
    """Delete a campaign and all its associated data."""
    """Handle the 'delete-campaign' command."""
    db = CampaignDB()
    campaign_id = args.campaign_id
    
    # Show confirmation prompt
    print(f"WARNING: This will permanently delete campaign '{campaign_id}' and ALL associated data!")
    print("This includes:")
    print("  - All flights in the campaign")
    print("  - All images in those flights")
    print("  - All ROS bags in those flights")
    print("  - All flight-specific metadata")
    print()
    
    confirm = input("Are you sure you want to proceed? Type 'DELETE' to confirm: ")
    if confirm != "DELETE":
        print("Campaign deletion cancelled.")
        return
    
    print(f"Deleting campaign: {campaign_id}")
    success, message = db.delete_campaign(campaign_id)
    if success:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
        sys.exit(1)

def cmd_list_flight_details(args):
    """Display detailed information about a specific flight."""
    """Handle the 'flight-details' command."""
    db = CampaignDB()
    flight_id = args.flight_id
    
    # Get flight details
    flight_details = db.get_flight_details(flight_id)
    
    if not flight_details:
        print(f"No flight found with ID: {flight_id}")
        return
    
    print(f"Flight Details for: {flight_id}")
    print("=" * 80)
    
    # Display basic flight information
    print("FLIGHT INFORMATION:")
    print("-" * 40)
    print(f"  Flight ID: {flight_details.get('id', 'Unknown')}")
    print(f"  Campaign: {flight_details.get('campaign_name', 'Unknown')}")
    print(f"  Flight Type: {flight_details.get('flight_type', 'Unknown')}")
    print(f"  Flight Number: {flight_details.get('flight_number', 'Unknown')}")
    print(f"  Pilot: {flight_details.get('pilot', 'Unknown')}")
    print(f"  Date: {flight_details.get('date', 'Unknown')}")
    print(f"  Location: {flight_details.get('location', 'Unknown')}")
    print(f"  Takeoff Time: {flight_details.get('takeoff_time', 'Unknown')}")
    print()
    
    # Display type-specific data
    flight_type = flight_details.get('flight_type', '')
    if flight_type == 'muas':
        print("MUAS SPECIFIC DATA:")
        print("-" * 40)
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
        print()
    elif flight_type == 'mavic2':
        print("MAVIC2 SPECIFIC DATA:")
        print("-" * 40)
        print(f"  Mission Planner: {flight_details.get('mission_planner', 'N/A')}")
        print(f"  Flight Altitude: {flight_details.get('flight_altitude', 'N/A')}")
        print(f"  Forward Overlap: {flight_details.get('forward_overlap', 'N/A')}")
        print(f"  Side Overlap: {flight_details.get('side_overlap', 'N/A')}")
        print(f"  Flight Velocity: {flight_details.get('flight_velocity', 'N/A')}")
        print(f"  Orientation: {flight_details.get('orientation_mode', 'N/A')}")
        print()
    elif flight_type == 'seeding_uas':
        print("SEEDING UAS SPECIFIC DATA:")
        print("-" * 40)
        print(f"  Mission Type: {flight_details.get('mission_planner_mission_or_manual', 'N/A')}")
        print(f"  Flight Altitude: {flight_details.get('flight_altitude', 'N/A')}")
        print(f"  Altitude Sensor: {flight_details.get('flight_altitude', 'N/A')}")
        print(f"  Flight Mode: {flight_details.get('flight_path_type', 'N/A')}")
        print(f"  IMU: {flight_details.get('imu_present', 'N/A')}")
        print()
    
    # Display data summary
    print("DATA SUMMARY:")
    print("-" * 40)
    print(f"  Images: {flight_details.get('image_count', 0)}")
    print(f"  ROS Bags: {flight_details.get('rosbag_count', 0)}")
    print()
    
    # Display images
    if 'sample_images' in flight_details and flight_details['sample_images']:
        print("IMAGES:")
        print("-" * 40)
        for i, img in enumerate(flight_details['sample_images'][:3], 1):  # Show first 3
            print(f"  {i}. {img.get('file_name', 'Unknown')}")
            print(f"     Camera: {img.get('camera_make', 'Unknown')} {img.get('camera_model', 'Unknown')} ({img.get('camera_type', 'Unknown')})")
            if img.get('date_taken') and img['date_taken'] != 'Unknown':
                print(f"     Date: {img['date_taken']}")
            if img.get('tags'):
                print(f"     Tags: {img['tags'][:50]}..." if len(img['tags']) > 50 else f"     Tags: {img['tags']}")
        print()
    
    # Display ROS bags
    if 'sample_rosbags' in flight_details and flight_details['sample_rosbags']:
        print("ROS BAGS:")
        print("-" * 40)
        for bag in flight_details['sample_rosbags']:
            print(f"  {bag.get('file_name', 'Unknown')}")
            print(f"     Size: {bag.get('file_size', 0)} bytes")
            duration = bag.get('duration', 0) or 0
            if duration > 0:
                print(f"     Duration: {duration} seconds")
            messages = bag.get('message_count', 0) or 0
            if messages > 0:
                print(f"     Messages: {messages}")
            print()
    
    # Display notes
    if flight_details.get('notes'):
        print("NOTES:")
        print("-" * 40)
        print(f"  {flight_details['notes']}")
        print()
    
    # Display file counts
    total_files = len(flight_details.get('sample_images', [])) + len(flight_details.get('sample_rosbags', []))
    print(f"Total Files: {total_files}")

def cmd_help(args):
    """Display comprehensive help information for all commands."""
    """Handle the 'help' command to show help for specific commands or general help."""
    if args.command:
        # Show help for specific command
        if args.command == "parse":
            print("""
PARSE COMMAND
=============
Parse metadata from image files or ROS bag files.

Usage:
  python3 -m cli.main parse <filepath>

Arguments:
  filepath    Path to the image file (.jpg, .jpeg, .tif, .tiff, .bag)

Supported Formats:
  - JPEG Images (.jpg, .jpeg) - Extracts EXIF metadata
  - TIFF Images (.tif, .tiff) - Extracts TIFF metadata  
  - ROS Bag Files (.bag) - Extracts ROS 1 bag metadata

Examples:
  python3 -m cli.main parse photo.jpg
  python3 -m cli.main parse data.bag
  python3 -m cli.main parse image.tiff
            """)
        elif args.command == "add":
            print("""
ADD COMMAND
===========
Add an image, ROS bag file, or folder of files to the database.

Usage:
  python3 -m cli.main add <image_path> [options]

Arguments:
  image_path    Path to the file or folder to add

Options:
  --tags TEXT           Comma-separated tags for the image(s)
  --description TEXT    Description of the image(s)
  --no-metadata        Do not parse and store metadata (faster for bulk operations)

Examples:
  python3 -m cli.main add photo.jpg --tags "nature,holiday"
  python3 -m cli.main add data.bag --tags "ros,lidar"
  python3 -m cli.main add folder/ --tags "bulk,processed"
            """)
        elif args.command == "search":
            print("""
SEARCH COMMAND
==============
Advanced search functionality for campaigns, flights, and sensor configurations.

BASIC SEARCH:
  --query QUERY       Search by filename, tags, or description
  --type TYPE         Search by file type (e.g. --type '.jpg', --type '.tiff', --type '.bag')
  --tags TAGS         Search by specific tags (comma-separated, e.g. --tags 'nature,holiday')
  --show-metadata     Show detailed metadata for each result

CAMPAIGN SEARCH:
  --campaign          Search for campaigns by name or description
  --query QUERY       Campaign search query (optional)

FLIGHT SEARCH:
  --flight            Search for flights by name, pilot, or location
  --query QUERY       Flight search query (optional)
  --flight-type TYPE  Filter by flight type ('muas', 'mavic2', 'seeding_uas')
  --campaign-id ID    Filter flights by campaign ID

SENSOR CONFIGURATION SEARCH:
  --sensor-search     Perform advanced sensor configuration search
  --lidar-orientation ORIENTATION  Search by lidar orientation (e.g. 'horizontal', 'vertical')
  --lidar-present     Search for flights with lidar present
  --imu-present       Search for flights with IMU present
  --camera-type TYPE  Search by camera type ('wide', 'thermal', 'zoom')
  --flight-type TYPE  Filter by flight type for sensor search

FILE LISTING:
  --list-files        List files under a specific campaign or flight
  --campaign-id ID    Campaign ID for file listing
  --flight-id ID      Flight ID for file listing (optional)

Examples:
  # Basic search
  python3 -m cli.main search --query "nature"
  python3 -m cli.main search --type ".bag" --show-metadata
  
  # Campaign search
  python3 -m cli.main search --campaign --query "field-D"
  
  # Flight search
  python3 -m cli.main search --flight --query "Rahim"
  python3 -m cli.main search --flight --flight-type "muas"
  
  # Sensor configuration search
  python3 -m cli.main search --sensor-search --lidar-orientation "horizontal"
  python3 -m cli.main search --sensor-search --imu-present --flight-type "muas"
  
  # File listing
  python3 -m cli.main search --list-files --campaign-id "CAMP-001"
  python3 -m cli.main search --list-files --campaign-id "CAMP-001" --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M"
            """)
        elif args.command == "list":
            print("""
LIST COMMAND
============
List all files in the database with pagination support.

Usage:
  python3 -m cli.main list [options]

Options:
  --limit INT     Maximum number of images to show (default: 50)
  --offset INT    Number of images to skip (for pagination, default: 0)

Examples:
  python3 -m cli.main list
  python3 -m cli.main list --limit 100
  python3 -m cli.main list --limit 20 --offset 40
            """)
        elif args.command == "delete":
            print("""
DELETE COMMAND
==============
Delete a file from the database by its ID.

Usage:
  python3 -m cli.main delete <image_id>

Arguments:
  image_id    ID of the file to delete (use 'list' command to find IDs)

Examples:
  python3 -m cli.main delete 123
            """)
        elif args.command == "metadata":
            print("""
METADATA COMMAND
================
Show stored metadata for a specific file.

Usage:
  python3 -m cli.main metadata <image_id>

Arguments:
  image_id    ID of the file to show metadata for (use 'list' to find IDs)

Examples:
  python3 -m cli.main metadata 123
            """)
        elif args.command == "ingest":
            print("""
INGEST COMMAND
==============
Ingest a complete campaign folder into the database.

Usage:
  python3 -m cli.main ingest <campaign_path>

Arguments:
  campaign_path    Path to the campaign folder to ingest

This command will:
  1. Parse the campaign structure
  2. Extract flight metadata from YAML files
  3. Process images and extract EXIF/TIFF metadata
  4. Process ROS bag files and extract comprehensive metadata
  5. Store everything in the organized database structure

Examples:
  python3 -m cli.main ingest "2024-10-14_field-D-example"
            """)
        elif args.command == "list-campaigns":
            print("""
LIST-CAMPAIGNS COMMAND
======================
List all campaigns in the database.

Usage:
  python3 -m cli.main list-campaigns

This command shows:
  - Campaign ID
  - Campaign name
  - Description
  - Location
  - Date created
            """)
        elif args.command == "list-flights":
            print("""
LIST-FLIGHTS COMMAND
====================
List all flights for a specific campaign.

Usage:
  python3 -m cli.main list-flights --campaign-id <campaign_id>

Arguments:
  --campaign-id ID    ID of the campaign to list flights for

This command shows:
  - Flight ID
  - Flight type (muas, mavic2, seeding_uas)
  - Pilot name
  - Date
  - Location
  - Takeoff time

Examples:
  python3 -m cli.main list-flights --campaign-id "CAMP-001"
            """)
        elif args.command == "flight-details":
            print("""
FLIGHT-DETAILS COMMAND
======================
Get detailed information about a specific flight.

Usage:
  python3 -m cli.main flight-details --flight-id <flight_id>

Arguments:
  --flight-id ID    ID of the flight to get details for

This command shows:
  - Flight metadata from YAML
  - Image files with camera type, bands, and metadata
  - ROS bag files with duration, message count, topics, and sensor types
  - File sizes and counts

Examples:
  python3 -m cli.main flight-details --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M"
            """)
        elif args.command == "delete-campaign":
            print("""
DELETE-CAMPAIGN COMMAND
=======================
Delete a campaign and all its associated data (cascade deletion).

WARNING: This operation is IRREVERSIBLE and will permanently delete:
  - The campaign itself
  - All flights in the campaign
  - All images in those flights
  - All ROS bags in those flights
  - All flight-specific metadata

Usage:
  python3 -m cli.main delete-campaign --campaign-id <campaign_id>

Arguments:
  --campaign-id ID    ID of the campaign to delete

Safety Features:
  - Confirmation prompt requiring typing 'DELETE'
  - Detailed warning about what will be deleted
  - Clear success/failure messages

Examples:
  python3 -m cli.main delete-campaign --campaign-id "CAMP-20250915-2024-10-14-field-D-example"
            """)
        elif args.command == "help":
            print("""
HELP COMMAND
============
Show comprehensive help for the Garrulus Dataset Organiser.

Usage:
  python3 -m cli.main help [command]

Arguments:
  command    Optional: Specific command to show help for

This command provides:
  - General project overview and functionality
  - Complete list of available commands
  - Detailed help for specific commands
  - Usage examples and project structure

Examples:
  python3 -m cli.main help                    # Show general help
  python3 -m cli.main help search            # Show search command help
  python3 -m cli.main help ingest            # Show ingest command help
            """)
        else:
            print(f"Unknown command: {args.command}")
            print("Use 'help' without arguments to see all available commands.")
    else:
        # Show general help
        print("""
GARRULUS DATASET ORGANISER - COMPREHENSIVE HELP
==================================================

OVERVIEW
--------
The Garrulus Dataset Organiser is a comprehensive system for managing drone imagery datasets 
with ROS bag files, images, and metadata. It organizes data hierarchically by campaigns, 
flights, and data types, extracting comprehensive metadata from various file formats.

CORE FUNCTIONALITY
------------------
1. **Data Ingestion**: Import complete campaign folders with automatic metadata extraction
2. **Advanced Search**: Find flights by sensor configuration, pilot, location, and more
3. **File Management**: Organize and track images, ROS bags, and YAML metadata
4. **Metadata Extraction**: Automatic EXIF/TIFF image metadata and ROS bag analysis
5. **Campaign Organization**: Hierarchical structure: Campaign → Flights → Data Files

AVAILABLE COMMANDS
------------------

DATA MANAGEMENT:
  ingest <campaign_path>     - Ingest a complete campaign folder
  add <file_path>            - Add individual files or folders to database
  delete <file_id>           - Remove files from database
  delete-campaign            - Delete entire campaign and all data (cascade deletion)

SEARCH & QUERY:
  search                     - Advanced search with multiple criteria
  list-campaigns             - List all campaigns
  list-flights               - List flights for a campaign
  flight-details             - Get detailed flight information

LISTING & VIEWING:
  list                      - List all files with pagination
  metadata <file_id>        - Show stored metadata for a file

UTILITY:
  parse <file_path>         - Parse metadata from individual files
  help [command]            - Show this help or command-specific help

ADVANCED SEARCH CAPABILITIES
----------------------------
• **Sensor Configuration Search**: Find flights with specific lidar orientation, IMU presence, camera types
• **Flight Type Filtering**: Search within MUAS, Mavic2, or Seeding UAS flights
• **Campaign & Flight Search**: Search by name, pilot, location, or other criteria
• **File Listing**: View all files under campaigns or specific flights

SUPPORTED FILE FORMATS
---------------------
• **Images**: JPEG (.jpg, .jpeg), TIFF (.tif, .tiff) with EXIF metadata extraction
• **ROS Bags**: ROS 1 bag files (.bag) with comprehensive metadata analysis
• **Metadata**: YAML files with flight configuration and sensor setup

DATABASE STRUCTURE
------------------
• **Campaigns**: Root level organization
• **Flights**: Individual flight missions with type-specific data
• **Images**: Stored with camera type, bands, and extracted metadata
• **ROS Bags**: Stored with duration, message counts, topics, and sensor types
• **Flight Metadata**: YAML-based configuration and sensor setup

EXAMPLES
--------
# Ingest a campaign
python3 -m cli/main.py ingest "2024-10-14_field-D-example"

# Find flights with horizontal lidar
python3 -m cli/main.py search --sensor-search --lidar-orientation "horizontal"

# List all files in a campaign
python3 -m cli/main.py search --list-files --campaign-id "CAMP-001"

# Get detailed flight information
python3 -m cli/main.py flight-details --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M"

# Search for flights by pilot
python3 -m cli/main.py search --flight --query "Rahim"



For more detailed help on any command, use:
  python3 -m cli/main.py help <command_name>

PROJECT STRUCTURE
-----------------
• campaign_db.py          - Core database management and search functionality
• parser/                 - Metadata extraction modules for different file types
• cli/main.py            - Command-line interface

For additional information, see the README.md file.
        """)

def main():
    """Main CLI entry point that sets up argument parsing and routes commands."""
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Garrulus Dataset Organiser - Comprehensive drone dataset management system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
For comprehensive help and examples, use:
  python3 -m cli.main help

For command-specific help, use:
  python3 -m cli.main help <command>

Examples:
  python3 -m cli.main ingest "2024-10-14_field-D-example"    # Ingest a campaign
  python3 -m cli.main search --sensor-search --lidar-orientation "horizontal"  # Find horizontal lidar flights
  python3 -m cli.main list-campaigns                          # List all campaigns
  python3 -m cli.main flight-details --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M" # Get flight details
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Parse command
    parse_parser = subparsers.add_parser(
        "parse", 
        help="Parse metadata from image files or ROS bag files"
    )
    parse_parser.add_argument(
        "filepath", 
        help="Path to the image file (.jpg, .jpeg, .tif, .tiff, .bag)"
    )
    parse_parser.set_defaults(func=cmd_parse)
    
    # Add command
    add_parser = subparsers.add_parser(
        "add", 
        help="Add an image, ROS bag file, or folder of files to the database. Stores file path, tags, description, and metadata."
    )
    add_parser.add_argument(
        "image_path", 
        help="Path to the file or folder to add. If folder, will scan for supported files (.jpg, .jpeg, .tif, .tiff, .bag)."
    )
    add_parser.add_argument(
        "--tags", 
        help="Comma-separated tags for the image(s) (e.g. --tags 'nature,holiday')."
    )
    add_parser.add_argument(
        "--description", 
        help="Description of the image(s)."
    )
    add_parser.add_argument(
        "--no-metadata", 
        action="store_true", 
        help="Do not parse and store metadata (faster for bulk operations)."
    )
    add_parser.set_defaults(func=cmd_add)
    
    # Search command
    search_parser = subparsers.add_parser(
        "search", 
        help="Search for files in the database by filename, tags, or description."
    )
    search_parser.add_argument(
        "--query", 
        help="Search by filename, tags, or description."
    )
    search_parser.add_argument(
        "--type", 
        help="Search by file type (e.g. --type '.jpg', --type '.tiff')."
    )
    search_parser.add_argument(
        "--tags", 
        help="Search by specific tags (comma-separated, e.g. --tags 'nature,holiday')."
    )
    search_parser.add_argument(
        "--show-metadata", 
        action="store_true", 
        help="Show detailed metadata for each result."
    )
    search_parser.add_argument(
        "--campaign", 
        action="store_true", 
        help="Search for campaigns by name."
    )
    search_parser.add_argument(
        "--flight", 
        action="store_true", 
        help="Search for flights by name or pilot."
    )
    search_parser.add_argument(
        "--campaign-id", 
        type=str, 
        help="ID of the campaign to search flights for."
    )
    search_parser.add_argument(
        "--flight-type", 
        help="Type of flight (e.g. --flight-type 'muas', --flight-type 'mavic2')."
    )
    search_parser.add_argument(
        "--sensor-search", 
        action="store_true", 
        help="Perform an advanced sensor configuration search."
    )
    search_parser.add_argument(
        "--lidar-orientation", 
        help="Lidar orientation (e.g. --lidar-orientation 'north')."
    )
    search_parser.add_argument(
        "--lidar-present", 
        action="store_const",
        const=True,
        help="Search for flights with lidar present."
    )
    search_parser.add_argument(
        "--imu-present", 
        action="store_const",
        const=True,
        help="Search for IMU present."
    )
    search_parser.add_argument(
        "--camera-type", 
        help="Camera type (e.g. --camera-type 'wide')."
    )
    search_parser.add_argument(
        "--list-files", 
        action="store_true", 
        help="List files under a specific campaign or flight."
    )
    search_parser.add_argument(
        "--flight-id", 
        help="ID of the flight to list files for."
    )
    search_parser.set_defaults(func=cmd_search)
    
    # List command
    list_parser = subparsers.add_parser(
        "list", 
        help="List all files in the database."
    )
    list_parser.add_argument(
        "--limit", 
        type=int, 
        default=50, 
        help="Maximum number of images to show (default: 50)."
    )
    list_parser.add_argument(
        "--offset", 
        type=int, 
        default=0, 
        help="Number of images to skip (for pagination)."
    )
    list_parser.set_defaults(func=cmd_list)
    
    # Delete command
    delete_parser = subparsers.add_parser(
        "delete", 
        help="Delete a file from the database by its ID."
    )
    delete_parser.add_argument(
        "image_id", 
        type=int, 
        help="ID of the file to delete. Use the 'list' command to find IDs."
    )
    delete_parser.set_defaults(func=cmd_delete)
    
    # Metadata command
    metadata_parser = subparsers.add_parser(
        "metadata", 
        help="Show stored metadata for a specific file."
    )
    metadata_parser.add_argument(
        "image_id", 
        type=int, 
        help="ID of the file to show metadata for (use 'list' to find IDs)."
    )
    metadata_parser.set_defaults(func=cmd_metadata)
    
    # Help command
    help_parser = subparsers.add_parser(
        "help", 
        help="Show help message or help for a specific command"
    )
    help_parser.add_argument(
        "command", 
        nargs="?", 
        help="Command to show help for"
    )
    help_parser.set_defaults(func=cmd_help)
    
    # Ingest command
    ingest_parser = subparsers.add_parser(
        "ingest", 
        help="Ingest a complete campaign folder into the database with optional manual tagging"
    )
    ingest_parser.add_argument(
        "campaign_path", 
        help="Path to the campaign folder to ingest"
    )
    ingest_parser.add_argument(
        "--tags", 
        help="Default tags to apply to all files in the campaign (e.g., 'field-survey,agriculture')"
    )
    ingest_parser.add_argument(
        "--description", 
        help="Default description to apply to all files in the campaign"
    )
    ingest_parser.add_argument(
        "--tag-config", 
        help="Path to JSON file containing file-specific tagging configuration"
    )
    ingest_parser.set_defaults(func=cmd_ingest)
    
    # List campaigns command
    list_campaigns_parser = subparsers.add_parser(
        "list-campaigns", 
        help="List all campaigns in the database"
    )
    list_campaigns_parser.set_defaults(func=cmd_list_campaigns)
    
    # List flights command
    list_flights_parser = subparsers.add_parser(
        "list-flights", 
        help="List all flights for a specific campaign"
    )
    list_flights_parser.add_argument(
        "--campaign-id", 
        type=str, 
        required=True,
        help="ID of the campaign to list flights for"
    )
    list_flights_parser.set_defaults(func=cmd_list_flights)
    
    # Flight details command
    flight_details_parser = subparsers.add_parser(
        "flight-details", 
        help="Get detailed information about a specific flight"
    )
    flight_details_parser.add_argument(
        "--flight-id", 
        type=str, 
        required=True,
        help="ID of the flight to get details for"
    )
    flight_details_parser.set_defaults(func=cmd_list_flight_details)
    
    # Delete campaign command
    delete_campaign_parser = subparsers.add_parser(
        "delete-campaign", 
        help="Delete a campaign and all its associated data (cascade deletion)"
    )
    delete_campaign_parser.add_argument(
        "--campaign-id", 
        type=str, 
        required=True,
        help="ID of the campaign to delete"
    )
    delete_campaign_parser.set_defaults(func=cmd_delete_campaign)
    
    args = parser.parse_args()
    
    # If no command specified, show help
    if not args.command:
        parser.print_help()
        return
    
    # Execute the command
    args.func(args)

if __name__ == "__main__":
    main()
