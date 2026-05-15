# Garrulus Dataset Organiser

Traditional file system organization fails to provide the sophisticated search, filtering, and analysis capabilities required for scientific research and operational decision-making. The Garrulus Dataset Organiser implements a hierarchical, metadata-rich database architecture that transforms raw drone data into a comprehensive system for managing, organizing, and searching drone imagery and ROS bag data with advanced metadata extraction and hierarchical campaign organization.

## Table of Contents

1. [Features](#features)
2. [Supported Formats](#supported-formats)
3. [Installation](#installation)
4. [Project Structure](#project-structure)
5. [CLI Interface Usage](#cli-interface-usage)
6. [Python Library Usage](#python-library-usage)
7. [Database Schema](#database-schema)
8. [Testing](#testing)
9. [CI/CD Pipeline](#cicd-pipeline)
10. [Troubleshooting](#troubleshooting)

## Features

### Core Functionality
- **Hierarchical Organization**: Campaigns contain flights, flights contain images and ROS bags
- **Metadata Extraction**: Automatic parsing of EXIF, TIFF tags, and ROS bag metadata
- **Multi-format Support**: JPEG, TIFF, MP4, and ROS bag files
- **Advanced Search**: Cross-data-type search with multiple criteria
- **Database Management**: SQLite-based storage with comprehensive schema
- **CLI Interface**: Complete command-line interface for all operations
- **Python Library**: Programmatic access to all functionality

### Camera Support
- **DJI H20T**: RGB and thermal camera with orientation detection
- **Parrot Sequoia**: Multispectral camera with spectral band analysis
- **Canon EOS**: Standard DSLR cameras with EXIF metadata
- **Generic Cameras**: Support for any camera with EXIF data

### Search Capabilities
- **Date Range Searches**: Support for multiple date formats (DD.MM.YYYY, YYYY-MM-DD)
- **Sensor-based Filtering**: Search by camera types, orientations, and sensor configurations
- **ROS Bag Analysis**: Filter by topics, message counts, and sensor types
- **Cross-data-type Queries**: Search across images, videos, and ROS bags simultaneously
- **Advanced Filtering**: Combine multiple criteria for precise results

## Supported Formats

### Image Formats
- **JPEG/JPG**: EXIF metadata extraction, GPS coordinates, camera settings
- **TIFF/TIF**: TIFF tag parsing, multispectral band information
- **MP4**: Video metadata, duration, codec information

### Data Formats
- **ROS Bags**: Topic analysis, message counts, sensor type detection
- **YAML**: Flight metadata, campaign configuration
- **JSON**: Search results, show metadata

### Metadata Standards
- **EXIF**: Camera settings, GPS coordinates, timestamps
- **TIFF Tags**: Spectral information, calibration data
- **ROS Topics**: Sensor data streams, message types

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Git (for cloning the repository)

### Step 1: Clone the Repository
```bash
git clone https://git.inf.h-brs.de/sdp-ss2025/brennan/garrulus-dataset-organiser.git
cd garrulus-dataset-organiser
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```
### Optional: Install with ROS Support
```bash
pip install -r requirements.txt
pip install rosbag  # For ROS bag processing
```

**Help funtion:**
```bash
 python3 cli/main.py help
```



## Project Structure

```
garrulus-dataset-organiser/
├── Core System
│   ├── campaign_db.py          # Main database management
│   ├── campaign_db.db          # SQLite database
│
├── Python Search Library
│   └── lib/
│       ├── search_engine.py    # Core search functionality
│       ├── data_types.py       # Data type definitions & enums
│       ├── search_examples.py  # Comprehensive usage examples
│       └── README.md           # Library documentation
│
├── File Parsers
│   └── parser/
│       ├── base_parser.py      # Abstract base parser class
│       ├── jpeg_parser.py      # JPEG/EXIF metadata extraction
│       ├── tiff_parser.py      # TIFF multispectral metadata
│       ├── mp4_parser.py       # MP4 video metadata
│       └── bag_parser.py       # ROS bag file metadata
│
├── CLI Interface
│   └── cli/
│       └── main.py             # Command-line interface
│
├── Test Suite
│   └── tests/
│       ├── cli/                # CLI functionality tests
│       └── parsers/            # Parser validation tests
│
├── Sample Data
│   ├── 2024-10-14_field-D-example/  # drone campaign data
│      └── drone-imagery/
│          ├── flight_m300_8_default-altitude-30m/
│          │   ├── dji-h20t/        # DJI H20T images
│          │   ├── parrot-sequoia/  # Multispectral TIFF files
│          │   └── rosbags/         # ROS bag files
│          ├── flight_mavic-2-pro_41_gcp_search/
│          └── flight_suas_5_first-test/
│   
│
└── Configuration
├── requirements.txt        # Python dependencies
    ├── setup.py               # Package setup
    ├── .gitlab-ci.yml         # CI/CD pipeline
```



## CLI Interface Usage

### Campaign Ingestion

The ingestion process loads campaign data into the database with comprehensive metadata parsing.

#### Basic Campaign Ingestion
```bash
python3 cli/main.py ingest "path/to/campaign/folder"
```

#### Advanced Ingestion with Tagging
```bash
python3 cli/main.py ingest "2024-10-14_field-D-example" \
    --tags "field-survey,agriculture" \
    --description "Agricultural field survey campaign" \
    
```

#### Campaign Structure Requirements
Your campaign folder should follow this structure:
```
campaign_name/
├── drone-imagery/
│   ├── flight_name_1/
│   │   ├── flight_metadata.yaml
│   │   ├── dji-h20t/
│   │   │   ├── DJI_*.JPG
│   │   │   └── DJI_*.MP4
│   │   ├── parrot-sequoia/
│   │   │   ├── 0336/
│   │   │   │   ├── IMG_*_GRE.TIF
│   │   │   │   ├── IMG_*_RED.TIF
│   │   │   │   └── IMG_*_NIR.TIF
│   │   │   └── sequoia_*.dat
│   │   └── rosbags/
│   │       └── *.bag
│   └── flight_name_2/
│       └── ...
```

### CLI Commands Reference

#### Campaign Management
```bash
# List all campaigns
python3 cli/main.py list-campaigns

# Delete a campaign (with confirmation)
python3 cli/main.py delete-campaign --campaign-id "CAMP-ID"
```

#### Flight Management
```bash
# List all flights
python3 cli/main.py list-flights

# List flights for specific campaign
python3 cli/main.py list-flights --campaign-id "CAMP-20250915-2024-10-14-field-D-example"

# Get detailed flight information
python3 cli/main.py flight-details --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M"
```

#### File Operations

```bash
# Search campaigns
python3 -m cli.main search --query "nature"
python3 -m cli.main search --type ".bag" --show-metadata
python3 -m cli.main search --campaign --query "field-D"

# Search flights
python3 -m cli.main search --flight --query "Rahim"
python3 -m cli.main search --flight --flight-type "muas"

# Advanced sensor search
python3 -m cli.main search --sensor-search --lidar-orientation "horizontal"
python3 -m cli.main search --sensor-search --imu-present --flight-type "muas"
```


Based on the actual data in this project:

#### List Campaigns
```bash
python3 cli/main.py list-campaigns
```
Output:
```
Found 1 campaigns:
- 2024-10-14_field-D-example (ID: CAMP-20250915-2024-10-14-field-D-example)
```

#### List Flights
```bash
python3 cli/main.py list-flights
```
Output:
```
Found 3 flights:
- mavic2 (Type: M2P-001, Pilot: Aisha Malik)
- seeding_uas (Type: SUAS-001, Pilot: Imran Qureshi)
- muas (Type: MUAS-001, Pilot: Rahim Khan)
```

#### Flight Details
```bash
python3 cli/main.py flight-details --flight-id "FLIGHT-FLIGHT-M300-8-DEFAULT-ALTITUDE-30M"
```
Output:
```
Flight Details: muas
Type: MUAS-001
Pilot: Rahim Khan
Date: 2025-08-31
Location: North Plot, Karimabad Valley
Takeoff Time: 09:02:00

Images: 96 files
- DJI H20T: 69 images
- Parrot Sequoia: 25 images
- Canon EOS 40D: 1 image
- DJI ZH20T: 1 image

ROS Bags: 1 file
- 2_2024-10-14-12-07-31_lidar-vertical_imu.bag (801MB)
```

## Python Library Usage

### Basic Import and Setup
```python
from lib import search_images, search_rosbags, search_files
from campaign_db import CampaignDB

# Initialize database connection
db = CampaignDB()
```

### Image Search Examples

#### Basic Image Search
```python
# Find all images
all_images = search_images()
print(f"Found {len(all_images)} total images")

# Search by H20T orientation
h20t_horizontal = search_images(h20t_orientation="Horizontal")
print(f"Found {len(h20t_horizontal)} H20T horizontal images")
```

#### Date Range Searches
```python
# Search images from specific date (DD.MM.YYYY format)
october_images = search_images(date_from="14.10.2024", date_to="14.10.2024")

# Search images from date range (YYYY-MM-DD format)
range_images = search_images(date_from="2024-10-01", date_to="2024-10-31")
```

#### Sensor-based Searches
```python
# Search with single sensor
h20t_wide = search_images(sensors=["h20t-wide"])

# Search with multiple sensors (AND logic)
multi_sensor = search_images(sensors=["h20t-wide", "h20t-zoom"])
```

### ROS Bag Search Examples

#### Basic ROS Bag Search
```python
# Find all ROS bags
all_rosbags = search_rosbags()
print(f"Found {len(all_rosbags)} total ROS bags")

# Search by sensors
imu_lidar_bags = search_rosbags(sensors=["IMU", "lidar"])
```

#### Time-based Searches
```python
# Search by time range
morning_bags = search_rosbags(time_from="06:00", time_to="12:00")
afternoon_bags = search_rosbags(time_from="12:00", time_to="18:00")
```

#### Position-based Searches
```python
# Search by lidar position
horizontal_lidar = search_rosbags(lidar_position="Horizontal")
vertical_lidar = search_rosbags(lidar_position="Vertical")

# Search by multispectral position
belly_multispectral = search_rosbags(multispectral_position="Belly")
```

### Cross-Data-Type Searches

#### Search All File Types
```python
# Find all files with H20T horizontal orientation
horizontal_files = search_files(h20t_orientation="Horizontal")

# Search across all data types by date
all_october_files = search_files(date_from="2024-10-01", date_to="2024-10-31")
```

### Database Query Examples

#### Campaign and Flight Searches
```python
# Search campaigns by name
field_campaigns = db.search_campaigns("field")

# Search flights by pilot
pilot_flights = db.search_flights(query="Rahim")

# Search flights by type
muas_flights = db.search_flights(flight_type="muas")
```

#### Advanced Sensor Configuration Searches
```python
# Find flights with lidar
lidar_flights = db.search_by_sensor_config(lidar_present=True)

# Find MUAS flights with horizontal lidar
muas_horizontal = db.search_by_sensor_config(
    flight_type="muas",
    lidar_present=True,
    lidar_orientation="horizontal"
)
```

### Result Processing

#### Working with Search Results
```python
# Get search results
results = search_images(h20t_orientation="Horizontal")

# Process results
for result in results:
    print(f"File: {result.file_path}")
    print(f"Camera: {result.camera_make} {result.camera_model}")
    print(f"Date: {result.date_taken}")
    print(f"Size: {result.file_size} bytes")
    print("---")
```

### Running Comprehensive Examples
```bash
# Run all search examples
python3 lib/search_examples.py
```

This will demonstrate all available search functions with real data from database.



### Relationships
- **Campaigns** → **Flights** (One-to-Many)
- **Flights** → **Images** (One-to-Many)
- **Flights** → **ROS Bags** (One-to-Many)

### Data Indexes
The database includes indexes on:
- `flights.campaign_id` for efficient campaign-based queries
- `images.flight_id` for efficient flight-based image queries
- `rosbags.flight_id` for efficient flight-based ROS bag queries
- `images.file_type` for file type filtering
- `images.camera_make` and `images.camera_model` for camera-based searches

## Testing

### Running Tests
```bash
#Install pytest if not available
pip install pytest

#Check pytest version
python3 -m pytest --version

#Run all tests with verbose output
python3 -m pytest tests/ -v

#Run only parser tests (all pass - 24 tests)
python3 -m pytest tests/parsers/ -v

#Run specific parser test files
python3 -m pytest tests/parsers/test_jpeg_parser.py -v
python3 -m pytest tests/parsers/test_tiff_parser.py -v
python3 -m pytest tests/parsers/test_mp4_parser.py -v
python3 -m pytest tests/parsers/test_bag_parser.py -v

#Run CLI tests only
python3 -m pytest tests/cli/ -v

#Use python3 -m pytest instead of just pytest
python3 -m pytest tests/ -v

#Parser tests all pass (24/24)
python3 -m pytest tests/parsers/ -v

#CLI tests have some failures (5/8 pass)
python3 -m pytest tests/cli/ -v

```

### Test Structure
```
tests/
├── conftest.py                 # Test configuration and fixtures
├── cli/
│   └── test_cli_main.py       # CLI functionality tests
└── parsers/
    ├── test_jpeg_parser.py    # JPEG parser tests
    ├── test_tiff_parser.py    # TIFF parser tests
    ├── test_mp4_parser.py     # MP4 parser tests
    └── test_bag_parser.py     # ROS bag parser tests
```

### Test Data
Test files are located in `test_files/` directory:
- Sample images with and without EXIF data
- Sample TIFF files for multispectral testing
- Sample ROS bags for sensor data testing
- Corrupted files for error handling tests


## CI/CD Pipeline

### GitLab CI Configuration
The project uses GitLab CI/CD with the following pipeline:

```yaml
pytest:
  stage: test
  image: python:3.10
  tags:
    - jdTrsu49 
  before_script:
    - pip install -r requirements.txt
    - pip install pytest-cov
  script:
    - pytest tests/ --tb=short --maxfail=5
  allow_failure: true
```

### Pipeline Features
- **Automated Testing**: Runs on every commit and merge request
- **Python 3.10**: Uses latest stable Python version
- **Dependency Installation**: Automatically installs all requirements
- **Test Coverage**: Includes coverage reporting
- **Failure Tolerance**: Allows pipeline to pass even if some tests fail

## Troubleshooting

### Common Issues

#### 1. Import Errors
**Problem**: `ModuleNotFoundError: No module named 'parser'`
**Solution**: Ensure you're running from the project root directory:
```bash
cd garrulus-dataset-organiser
python3 -m cli.main -help

```

#### 2. Database Connection Issues
**Problem**: `sqlite3.OperationalError: database is locked`
**Solution**: Close any other processes using the database:
```bash
# Check for running processes
ps aux | grep python
# Kill any hanging processes
kill <process_id>
```

#### 3. ROS Bag Processing Issues
**Problem**: `ModuleNotFoundError: No module named 'rosbag'`
**Solution**: Install ROS bag support:
```bash
pip install rosbag
# Or install with ROS support
pip install -r requirements.txt
pip install rosbag
```

#### 4. File Permission Issues
**Problem**: `PermissionError: [Errno 13] Permission denied`
**Solution**: Check file permissions and ownership:
```bash
# Check permissions
ls -la campaign_db.db
# Fix permissions if needed
chmod 664 campaign_db.db
```


### Getting Help
1. Check the logs for detailed error messages
2. Run with verbose output: `python3 campaign_db.py --verbose`
3. Test with sample files in `test_files/` directory
4. Check the test suite for usage examples
5. Review the source code for implementation details



### Known Limitations
1. **ROS Bag Processing**: Requires ROS 1 environment for full functionality
2. **Large Files**: Very large ROS bags (>2GB) may require significant memory