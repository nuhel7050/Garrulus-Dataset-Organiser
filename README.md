<div align="center">

# Garrulus Dataset Organiser

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](#)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](#)
[![Tests](https://img.shields.io/badge/Tests-24%20Passing-brightgreen?style=flat-square)](#testing)

**A hierarchical drone dataset management system with metadata extraction, advanced search, and CLI/Python API.**

</div>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Supported Formats](#supported-formats)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
  - [CLI Interface](#cli-interface)
  - [Python Library](#python-library)
- [Database Schema](#database-schema)
- [Testing](#testing)
- [CI/CD Pipeline](#cicd-pipeline)
- [Troubleshooting](#troubleshooting)

---

## Overview

Garrulus was built to manage **6 TB+ of unstructured drone data** collected across multi-sensor field campaigns. Traditional file system organization fails to provide the sophisticated search, filtering, and analysis capabilities required for scientific research and operational decision-making. Garrulus implements a **hierarchical, metadata-rich database architecture** that transforms raw drone data into a queryable system for managing, organizing, and searching drone imagery and ROS bag data with:

- Automatic EXIF/TIFF/ROS metadata extraction
- Multi-format file support (JPEG, TIFF, MP4, ROS bags)
- Cross-data-type search with combinable filters
- Campaign → Flight → File hierarchical organization

---

## Features

### Core System
- **Hierarchical Organization** — Campaigns contain flights; flights contain images and ROS bags
- **Metadata Extraction** — Automatic parsing of EXIF, TIFF tags, and ROS bag metadata
- **Multi-format Support** — JPEG, TIFF, MP4, and ROS bag files
- **Advanced Search** — Cross-data-type search with multiple combinable criteria
- **Database Management** — SQLite-based storage with indexed schema
- **CLI Interface** — Complete command-line interface for all operations
- **Python Library** — Programmatic access to all search functionality

### Camera Support
| Camera | Type | Capabilities |
|--------|------|-------------|
| DJI H20T | RGB + Thermal | Orientation detection, GPS, gimbal data |
| Parrot Sequoia | Multispectral | GRE/RED/NIR/REG band analysis |
| Canon EOS | DSLR | Full EXIF metadata extraction |
| Generic | Any | Standard EXIF data support |

### Search Capabilities
- **Date range** — Multiple formats (`DD.MM.YYYY`, `YYYY-MM-DD`)
- **Sensor filtering** — Camera types, orientations, spectral bands
- **ROS bag analysis** — Topics, message counts, sensor types
- **Cross-data-type** — Search across images, videos, and ROS bags simultaneously
- **Sensor configuration** — LiDAR orientation, IMU presence, flight type

---

## Supported Formats

| Format | Category | Extracted Metadata |
|--------|----------|-------------------|
| JPEG/JPG | Image | EXIF, GPS coordinates, camera settings, timestamps |
| TIFF/TIF | Image | TIFF tags, multispectral band info, calibration data |
| MP4 | Video | Duration, codec, resolution |
| ROS Bag | Data | Topics, message counts, sensor types, duration |
| YAML | Config | Flight metadata, campaign configuration |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     CLI Interface                       │
│                    (cli/main.py)                         │
├─────────────────────────────────────────────────────────┤
│                   Python Search Library                  │
│              (lib/search_engine.py)                      │
├─────────────────────────────────────────────────────────┤
│                  Campaign Database                       │
│                 (campaign_db.py)                          │
├───────────┬───────────┬───────────┬─────────────────────┤
│ JPEG      │ TIFF      │ MP4       │ ROS Bag             │
│ Parser    │ Parser    │ Parser    │ Parser              │
├───────────┴───────────┴───────────┴─────────────────────┤
│                     SQLite Database                      │
│                   (campaign_db.db)                        │
└─────────────────────────────────────────────────────────┘
```

**Data Relationships:**
```
Campaign (1) ──→ (N) Flight (1) ──→ (N) Image
                                  ──→ (N) ROS Bag
```

---

## Project Structure

```
garrulus-dataset-organiser/
├── campaign_db.py              # Core database management (CRUD, queries)
├── campaign_db.db              # SQLite database
│
├── cli/
│   └── main.py                 # Command-line interface
│
├── lib/
│   ├── search_engine.py        # Core search functionality
│   ├── data_types.py           # Data type definitions & enums
│   └── search_examples.py      # Comprehensive usage examples
│
├── parser/
│   ├── base_parser.py          # Abstract base parser class
│   ├── jpeg_parser.py          # JPEG/EXIF metadata extraction
│   ├── tiff_parser.py          # TIFF multispectral metadata
│   ├── mp4_parser.py           # MP4 video metadata
│   └── bag_parser.py           # ROS bag file metadata
│
├── tests/
│   ├── conftest.py             # Test configuration & fixtures
│   ├── cli/
│   │   └── test_cli_main.py    # CLI functionality tests
│   └── parsers/
│       ├── test_jpeg_parser.py
│       ├── test_tiff_parser.py
│       ├── test_mp4_parser.py
│       └── test_bag_parser.py
│
├── 2024-10-14_field-D-example/  # Sample campaign data
│   └── drone-imagery/
│       ├── flight_m300_8_.../   # DJI H20T + Sequoia + ROS bags
│       ├── flight_mavic-2-.../  # Mavic 2 Pro imagery
│       └── flight_suas_5_.../  # Seeding UAS data
│
├── docs/
│   └── README.md               # Extended documentation
├── requirements.txt
├── setup.py
├── pyproject.toml
└── .gitlab-ci.yml              # CI/CD pipeline
```

---

## Installation

### Prerequisites
- Python 3.8+
- pip
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/nuhel7050/Garrulus-Dataset-Organiser.git
cd Garrulus-Dataset-Organiser

# Install dependencies
pip install -r requirements.txt

# Optional: ROS bag support
pip install rosbag
```

### Verify Installation

```bash
python3 cli/main.py help
```

---

## Usage

### CLI Interface

#### Campaign Ingestion

```bash
# Basic ingestion
python3 cli/main.py ingest "path/to/campaign/folder"

# With tags and description
python3 cli/main.py ingest "2024-10-14_field-D-example" \
    --tags "field-survey,agriculture" \
    --description "Agricultural field survey campaign"
```

**Required campaign folder structure:**
```
campaign_name/
├── drone-imagery/
│   ├── flight_name_1/
│   │   ├── flight_metadata.yaml
│   │   ├── dji-h20t/
│   │   │   ├── DJI_*.JPG
│   │   │   └── DJI_*.MP4
│   │   ├── parrot-sequoia/
│   │   │   └── IMG_*_{GRE,RED,NIR}.TIF
│   │   └── rosbags/
│   │       └── *.bag
│   └── flight_name_2/
│       └── ...
```

#### Campaign & Flight Management

```bash
# List all campaigns
python3 cli/main.py list-campaigns

# List flights (all or per campaign)
python3 cli/main.py list-flights
python3 cli/main.py list-flights --campaign-id "CAMP-ID"

# Flight details
python3 cli/main.py flight-details --flight-id "FLIGHT-ID"

# Delete a campaign
python3 cli/main.py delete-campaign --campaign-id "CAMP-ID"
```

#### Search Operations

```bash
# Search campaigns
python3 -m cli.main search --query "nature"
python3 -m cli.main search --campaign --query "field-D"

# Search by file type
python3 -m cli.main search --type ".bag" --show-metadata

# Search flights
python3 -m cli.main search --flight --query "Rahim"
python3 -m cli.main search --flight --flight-type "muas"

# Sensor-based search
python3 -m cli.main search --sensor-search --lidar-orientation "horizontal"
python3 -m cli.main search --sensor-search --imu-present --flight-type "muas"
```

### Python Library

```python
from lib import search_images, search_rosbags, search_files
from campaign_db import CampaignDB

db = CampaignDB()
```

#### Image Search

```python
# All images
all_images = search_images()

# By camera orientation
h20t_horizontal = search_images(h20t_orientation="Horizontal")

# By date range
october_images = search_images(date_from="2024-10-01", date_to="2024-10-31")

# By sensor
h20t_wide = search_images(sensors=["h20t-wide"])
multi_sensor = search_images(sensors=["h20t-wide", "h20t-zoom"])
```

#### ROS Bag Search

```python
# All ROS bags
all_bags = search_rosbags()

# By sensors
imu_lidar = search_rosbags(sensors=["IMU", "lidar"])

# By time range
morning = search_rosbags(time_from="06:00", time_to="12:00")

# By LiDAR position
horizontal = search_rosbags(lidar_position="Horizontal")
```

#### Cross-Data-Type Search

```python
# Search all file types
horizontal_files = search_files(h20t_orientation="Horizontal")
all_october = search_files(date_from="2024-10-01", date_to="2024-10-31")
```

#### Sensor Configuration Queries

```python
# Flights with specific sensor configs
lidar_flights = db.search_by_sensor_config(lidar_present=True)
muas_horizontal = db.search_by_sensor_config(
    flight_type="muas",
    lidar_present=True,
    lidar_orientation="horizontal"
)
```

---

## Database Schema

### Entity Relationships

| Relationship | Type |
|-------------|------|
| Campaign → Flight | One-to-Many |
| Flight → Image | One-to-Many |
| Flight → ROS Bag | One-to-Many |

### Indexes

| Index Target | Purpose |
|-------------|---------|
| `flights.campaign_id` | Efficient campaign-based queries |
| `images.flight_id` | Flight-based image lookups |
| `rosbags.flight_id` | Flight-based ROS bag lookups |
| `images.file_type` | File type filtering |
| `images.camera_make`, `images.camera_model` | Camera-based searches |

---

## Testing

```bash
# Install pytest
pip install pytest

# Run all tests
python3 -m pytest tests/ -v

# Parser tests only (24/24 passing)
python3 -m pytest tests/parsers/ -v

# CLI tests only
python3 -m pytest tests/cli/ -v

# Individual parser tests
python3 -m pytest tests/parsers/test_jpeg_parser.py -v
python3 -m pytest tests/parsers/test_tiff_parser.py -v
python3 -m pytest tests/parsers/test_mp4_parser.py -v
python3 -m pytest tests/parsers/test_bag_parser.py -v
```

---

## CI/CD Pipeline

Automated testing via GitLab CI:

```yaml
pytest:
  stage: test
  image: python:3.10
  before_script:
    - pip install -r requirements.txt
    - pip install pytest-cov
  script:
    - pytest tests/ --tb=short --maxfail=5
```

---

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|---------|
| `ModuleNotFoundError: No module named 'parser'` | Not running from project root | `cd garrulus-dataset-organiser && python3 -m cli.main help` |
| `sqlite3.OperationalError: database is locked` | Another process using DB | Kill hanging Python processes |
| `ModuleNotFoundError: No module named 'rosbag'` | ROS bag support not installed | `pip install rosbag` |
| `PermissionError: [Errno 13]` | File permission issue | `chmod 664 campaign_db.db` |

---

## Acknowledgments

Developed as part of the Software Development Project at Hochschule Bonn-Rhein-Sieg (HBRS).
