# Garrulus Dataset Search Engine

A focused Python library for searching and filtering drone datasets by specific data types, file formats, and metadata criteria.

## 🚀 Quick Start

```python
from lib import search_images, search_rosbags, search_files

# Quick searches
images = search_images()  # Find all images
rosbags = search_rosbags()  # Find all ROS bags
all_files = search_files()  # Find all files across data types
```

## 🔍 Search Examples

### Example 1: H20T Camera Images
```bash
python3 -c "
from lib import search_images

# Find H20T horizontal camera images
results = search_images(h20t_orientation='Horizontal')
print(f'Found {len(results)} H20T horizontal images')
for i, img in enumerate(results[:3]):
    print(f'{i+1}. {img.file_path.split(\"/\")[-1]} - {img.camera_make} {img.camera_model}')
"
```

### Example 2: ROS Bag with IMU and Lidar
```bash
python3 -c "
from lib import search_rosbags

# Find ROS bags with IMU and lidar sensors
results = search_rosbags(sensors=['IMU', 'lidar'])
print(f'Found {len(results)} ROS bags with IMU and lidar')
for bag in results:
    print(f'Bag: {bag.file_path.split(\"/\")[-1]}')
    sensors = bag.metadata.get('sensor_detection', {})
    print(f'Sensors: IMU={sensors.get(\"has_imu\", False)}, Lidar={sensors.get(\"has_laser_scan\", False)}')
"
```

### Example 3: H20T Zoom Level Analysis
```bash
python3 -c "
from lib import search_images
import json

# Find H20T images and analyze zoom levels
results = search_images()
h20t_images = [f for f in results if f.camera_make == 'DJI' and f.camera_model == 'H20T']
print(f'Found {len(h20t_images)} H20T images')

# Check zoom levels from EXIF metadata
zoom_levels = {}
for img in h20t_images[:5]:  # Check first 5 images
    if img.metadata:
        try:
            if isinstance(img.metadata, str):
                meta = json.loads(img.metadata)
            else:
                meta = img.metadata
            
            # Look for focal length in EXIF data
            focal_length = meta.get('EXIF', {}).get('FocalLength', 'Unknown')
            filename = img.file_path.split('/')[-1]
            print(f'  {filename}: Focal Length = {focal_length}')
        except:
            print(f'  {img.file_path.split(\"/\")[-1]}: Metadata parsing failed')
"
```

### Example 4: Multispectral Data Search
```bash
python3 -c "
from lib import search_images

# Find multispectral images by camera
results = search_images()
multispectral = [f for f in results if f.camera_make == 'Parrot' and f.camera_model == 'Sequoia']
print(f'Found {len(multispectral)} multispectral images')

# Show spectral band breakdown
bands = {}
for img in multispectral:
    if 'RED' in img.file_path:
        bands['RED (660 nm)'] = bands.get('RED (660 nm)', 0) + 1
    elif 'GRE' in img.file_path:
        bands['GREEN (550 nm)'] = bands.get('GREEN (550 nm)', 0) + 1
    else:
        bands['Other'] = bands.get('Other', 0) + 1

print('Spectral bands found:')
for band, count in bands.items():
    print(f'  {band}: {count} files')
"
```

### Example 5: Cross-Data-Type Search with H20T Orientation
```bash
python3 -c "
from lib import search_files

# Find all files with H20T Horizontal orientation
results = search_files(h20t_orientation='Horizontal')
print(f'Found {len(results)} files with H20T Horizontal orientation')
print('Data types found:')
data_types = {}
for result in results:
    dt = result.data_type.value
    data_types[dt] = data_types.get(dt, 0) + 1
for dt, count in data_types.items():
    print(f'  {dt}: {count} files')
"
```

## 📚 Core Functions

### `search_images()`
Search for images with specified criteria.

```python
search_images(
    date_from=None,           # Start date (YYYY-MM-DD format)
    date_to=None,             # End date (YYYY-MM-DD format)
    sensors=None,             # List of sensors (AND logic)
    h20t_orientation=None     # "Horizontal" or "Thermal"
)
```

**Examples:**
```bash
# Find H20T horizontal images (68 results)
python3 -c "from lib import search_images; results = search_images(h20t_orientation='Horizontal'); print(f'Found {len(results)} H20T horizontal images')"

# Find images in date range (74 results)
python3 -c "from lib import search_images; results = search_images(date_from='2025-09-01', date_to='2025-09-10'); print(f'Found {len(results)} images in September 2025')"

# Find all images (74 results)
python3 -c "from lib import search_images; results = search_images(); print(f'Found {len(results)} total images')"

# Find H20T thermal images (0 results - no thermal data available)
python3 -c "from lib import search_images; results = search_images(h20t_orientation='Thermal'); print(f'Found {len(results)} H20T thermal images')"

# Find TIFF images (3 results - multispectral data)
python3 -c "from lib import search_images; results = search_images(); tiff_files = [f for f in results if f.file_type and f.file_type.value in ['tiff', 'tif']]; print(f'Found {len(tiff_files)} TIFF images')"

# Find H20T images for zoom analysis (68 results - check EXIF focal length for zoom levels)
python3 -c "from lib import search_images; results = search_images(); h20t_images = [f for f in results if f.camera_make == 'DJI' and f.camera_model == 'H20T']; print(f'Found {len(h20t_images)} H20T images - check EXIF focal length for zoom levels')"

# Find multispectral images by camera (3 results - Parrot Sequoia)
python3 -c "from lib import search_images; results = search_images(); multispectral = [f for f in results if f.camera_make == 'Parrot' and f.camera_model == 'Sequoia']; print(f'Found {len(multispectral)} multispectral images')"

# Find RED band images (1 result - 660 nm)
python3 -c "from lib import search_images; results = search_images(); red_band = [f for f in results if 'RED' in f.file_path]; print(f'Found {len(red_band)} RED band images')"

# Find GREEN band images (1 result - 550 nm)
python3 -c "from lib import search_images; results = search_images(); green_band = [f for f in results if 'GRE' in f.file_path]; print(f'Found {len(green_band)} GREEN band images')"
```

### `search_rosbags()`
Search for ROS bags with specified criteria.

```python
search_rosbags(
    date_from=None,              # Start date (YYYY-MM-DD format)
    date_to=None,                # End date (YYYY-MM-DD format)
    time_from=None,              # Start time (HH:MM or HH:MM:SS)
    time_to=None,                # End time (HH:MM or HH:MM:SS)
    sensors=None,                # List of sensors (AND logic)
    lidar_position=None,         # "Horizontal" or "Vertical"
    multispectral_position=None  # "Belly" or "Horizontal"
)
```

**Examples:**
```bash
# Find ROS bags with IMU and lidar (1 result)
python3 -c "from lib import search_rosbags; results = search_rosbags(sensors=['IMU', 'lidar']); print(f'Found {len(results)} ROS bags with IMU and lidar')"

# Find ROS bags in date range (1 result)
python3 -c "from lib import search_rosbags; results = search_rosbags(date_from='2024-10-01', date_to='2024-10-31'); print(f'Found {len(results)} ROS bags in October 2024')"

# Find all ROS bags (1 result)
python3 -c "from lib import search_rosbags; results = search_rosbags(); print(f'Found {len(results)} total ROS bags')"

# Find ROS bags with vertical lidar (1 result)
python3 -c "from lib import search_rosbags; results = search_rosbags(lidar_position='Vertical'); print(f'Found {len(results)} ROS bags with vertical lidar')"
```

### `search_files()`
Cross-data-type search across images, videos, and ROS bags.

```python
search_files(
    date_from=None,           # Start date (YYYY-MM-DD format)
    date_to=None,             # End date (YYYY-MM-DD format)
    h20t_orientation=None     # "Horizontal" or "Thermal"
)
```

**Examples:**
```bash
# Find all files with H20T horizontal orientation (69 results)
python3 -c "from lib import search_files; results = search_files(h20t_orientation='Horizontal'); print(f'Found {len(results)} files with H20T horizontal orientation')"

# Find TIFF files (3 results - multispectral data)
python3 -c "from lib import search_files; results = search_files(); tiff_files = [f for f in results if f.file_type and f.file_type.value in ['tiff', 'tif']]; print(f'Found {len(tiff_files)} TIFF files')"

# Find multispectral files by camera (3 results - Parrot Sequoia)
python3 -c "from lib import search_files; results = search_files(); multispectral = [f for f in results if f.camera_make == 'Parrot' and f.camera_model == 'Sequoia']; print(f'Found {len(multispectral)} multispectral files')"

# Find RED band files (1 result - 660 nm)
python3 -c "from lib import search_files; results = search_files(); red_band = [f for f in results if 'RED' in f.file_path]; print(f'Found {len(red_band)} RED band files')"

# Find files in date range (75 results)
python3 -c "from lib import search_files; results = search_files(date_from='2024-10-01', date_to='2025-09-10'); print(f'Found {len(results)} files in date range')"

# Find all files (75 results)
python3 -c "from lib import search_files; results = search_files(); print(f'Found {len(results)} total files')"

# Find all files with H20T thermal orientation (0 results - no thermal data)
python3 -c "from lib import search_files; results = search_files(h20t_orientation='Thermal'); print(f'Found {len(results)} files with H20T thermal orientation')"
```

## 📊 Search Results

All search functions return a list of `SearchResult` objects with the following attributes:

```python
@dataclass
class SearchResult:
    file_path: str              # Full file path
    data_type: DataType         # IMAGE, VIDEO, ROSBAG, etc.
    file_type: FileType         # JPEG, TIFF, MP4, BAG, etc.
    metadata: Dict[str, Any]    # Parsed metadata
    campaign_id: Optional[str]  # Campaign ID
    flight_id: Optional[str]    # Flight ID
    score: float                # Relevance score (1.0)
    
    # Additional attributes
    camera_make: Optional[str]  # Camera manufacturer
    camera_model: Optional[str] # Camera model
    width: Optional[int]        # Image width
    height: Optional[int]       # Image height
    file_size: Optional[int]    # File size in bytes
    date_taken: Optional[str]   # Date taken
    tags: Optional[str]         # Tags
    description: Optional[str]  # Description
```

## 🎯 Key Features

### ✅ Date Format
- **YYYY-MM-DD**: `"2023-04-03"`, `"2024-12-28"`, `"2024-10-14"`, `"2025-09-02"`

### ✅ Time Filtering
- **HH:MM**: `"12:00"`, `"18:00"`
- **HH:MM:SS**: `"12:00:00"`, `"18:30:45"`

### ✅ Sensor Logic
- **AND Logic**: All specified sensors must be present
- **Case Insensitive**: `"IMU"`, `"imu"`, `"Imu"` all work
- **Exact Matching**: Matches exact sensor names in metadata

### ✅ H20T Orientation
- **Horizontal**: Matches `W.JPG` files (H20T Wide camera)
- **Thermal**: Matches `T.JPG` files (H20T Thermal camera) - *Not available in current dataset*
- **Zoom**: Determined by EXIF focal length metadata (not file suffix) - *Available in current dataset*

### ✅ H20T Zoom Recognition
- **File Pattern**: All H20T images use `W.JPG` suffix (Wide camera)
- **Zoom Level**: Check EXIF metadata for focal length values
- **Zoom Range**: 23× hybrid optical zoom, up to 200× digital zoom
- **Detection**: Filter by `camera_make='DJI'` and `camera_model='H20T'` then check metadata

### ✅ Multispectral Data Filtering
- **Camera-based**: Filter by `camera_make='Parrot'` and `camera_model='Sequoia'`
- **Spectral Bands**: Filter by file name patterns:
  - **RED**: `'RED'` in file path (660 nm)
  - **GREEN**: `'GRE'` in file path (550 nm)
  - **NIR**: `'NIR'` in file path (Near Infrared) - *Not available in current dataset*
  - **REG**: `'REG'` in file path (Red Edge) - *Not available in current dataset*
- **File Type**: Filter by `file_type='tiff'` or `file_type='tif'`

### ✅ Position Constraints
- **Lidar Position**: `"Horizontal"`, `"Vertical"`
- **Multi-spectral Position**: `"Belly"`, `"Horizontal"`

### ✅ Cross-Data-Type Search
- Search across images, videos, and ROS bags
- Unified result format
- Same column structure for all data types

## 📋 Supported Data Types

### Data Types
- **IMAGE**: JPEG, TIFF, PNG files
- **VIDEO**: MP4, AVI, MOV files
- **ROSBAG**: .bag files
- **METADATA**: YAML, JSON, CSV files

### File Types
- **Images**: JPEG, JPG, TIFF, TIF, PNG
- **Videos**: MP4, AVI, MOV
- **Data**: BAG, YAML, YML, JSON, CSV, XLSX

### Sensor Types
- **Cameras**: RGB_CAMERA, THERMAL_CAMERA
- **Sensors**: LIDAR, GPS, IMU, MULTI_SPECTRAL
- **Specific**: h20t-wide, h20t-zoom, h20t-thermal

## 🛠️ Installation

The library is part of the Garrulus Dataset Organiser project. No separate installation needed - just import from the `lib` directory.

```python
from lib import search_images, search_rosbags, search_files
from lib.data_types import DataType, FileType, SearchResult
```

## 📝 Example Usage

See `lib/search_examples.py` for comprehensive examples of all features.

```bash
python3 -c "from lib.search_examples import main; main()"
```

## 🔧 Advanced Usage

### Using SearchEngine Class
```python
from lib import SearchEngine

engine = SearchEngine("campaign_db.db")

# Search with engine instance
images = engine.search_images(sensors=["h20t-wide"])
rosbags = engine.search_rosbags(sensors=["IMU", "lidar"])
files = engine.search_files(h20t_orientation="Horizontal")
```

### Working with Results
```bash
python3 -c "
from lib import search_images

results = search_images(h20t_orientation='Horizontal')
print(f'Found {len(results)} H20T horizontal images')

# Simple format - show first 3 results
for i, result in enumerate(results[:3]):
    print(f'{i+1}. File: {result.file_path.split(\"/\")[-1]}')
    print(f'   Type: {result.data_type.value}')
    print(f'   Camera: {result.camera_make} {result.camera_model}')
    print(f'   Size: {result.file_size} bytes')
    print()
"
```

### Tabular Display Format
```bash
python3 -c "
from lib import search_images
results = search_images(h20t_orientation='Horizontal')
print('Found', len(results), 'images:')
print('-' * 100)
print('#   Filename' + ' ' * 29 + 'Camera' + ' ' * 14 + 'Size' + ' ' * 8 + 'Type')
print('-' * 100)
for i, result in enumerate(results, 1):
    filename = result.file_path.split('/')[-1]
    camera = str(result.camera_make) + ' ' + str(result.camera_model)
    size = str(result.file_size) + ' bytes'
    file_type = result.file_type.value if result.file_type else 'Unknown'
    print(str(i) + '   ' + filename[:39] + '   ' + camera[:19] + '   ' + size[:11] + '   ' + file_type)
"
```

## 🎯 Use Cases

1. **Find H20T camera images** with specific orientation
2. **Locate ROS bags** with multiple sensors
3. **Search by date range** for temporal analysis
4. **Filter by sensor combinations** for specific data
5. **Cross-data-type search** for comprehensive analysis
6. **Position-based filtering** for sensor placement analysis

## 📊 Database Schema

The library works with the following database tables:
- **images**: Image files with metadata
- **rosbags**: ROS bag files with sensor information
- **flights**: Flight information
- **campaigns**: Campaign information

## 🔍 Troubleshooting

### Common Issues

1. **No results found**: Check if date ranges match actual data
2. **Sensor not found**: Verify sensor names match database metadata
3. **Date format error**: Use DD.MM.YYYY or YYYY-MM-DD format
4. **Import errors**: Ensure you're importing from the `lib` directory

### Debug Tips

```bash
# Check what data is available
python3 -c "
from lib import search_files
all_files = search_files()
print(f'Total files: {len(all_files)}')

# Check by data type
data_types = {}
for result in all_files:
    dt = result.data_type.value
    data_types[dt] = data_types.get(dt, 0) + 1

print('Data type breakdown:')
for dt, count in data_types.items():
    print(f'  {dt}: {count} files')
"
```