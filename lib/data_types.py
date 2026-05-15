"""
Data type definitions for drone dataset search engine.

"""

from enum import Enum
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


class DataType(Enum):
    """Main data categories in drone datasets."""
    IMAGE = "image"
    VIDEO = "video"
    ROSBAG = "rosbag"
    METADATA = "metadata"
    FLIGHT_DATA = "flight_data"
    CAMPAIGN_DATA = "campaign_data"


class FileType(Enum):
    """Supported file formats."""
    # Image formats
    JPEG = "jpeg"
    JPG = "jpg"
    TIFF = "tiff"
    TIF = "tif"
    PNG = "png"
    
    # Video formats
    MP4 = "mp4"
    AVI = "avi"
    MOV = "mov"
    
    # Data formats
    BAG = "bag"
    YAML = "yaml"
    YML = "yml"
    JSON = "json"
    CSV = "csv"
    XLSX = "xlsx"


class SensorType(Enum):
    """Types of sensors found in drone data."""
    # Cameras
    RGB_CAMERA = "rgb_camera"
    THERMAL_CAMERA = "thermal_camera"
    MULTISPECTRAL_CAMERA = "multispectral_camera"
    HYPERSPECTRAL_CAMERA = "hyperspectral_camera"
    
    # LiDAR
    LIDAR = "lidar"
    LIDAR_HORIZONTAL = "lidar_horizontal"
    LIDAR_VERTICAL = "lidar_vertical"
    
    # Navigation
    GPS = "gps"
    IMU = "imu"
    COMPASS = "compass"
    BAROMETER = "barometer"
    
    # Other
    RADAR = "radar"
    SONAR = "sonar"


class FlightType(Enum):
    """Types of drone flights."""
    MUAS = "muas"
    MAVIC2 = "mavic2"
    SEEDING_UAS = "seeding_uas"
    CUSTOM = "custom"


@dataclass
class SearchCriteria:
    """Search criteria for filtering drone data."""
    data_types: Optional[List[DataType]] = None
    file_types: Optional[List[FileType]] = None
    sensor_types: Optional[List[SensorType]] = None
    flight_types: Optional[List[FlightType]] = None
    date_range: Optional[tuple] = None
    campaign_name: Optional[str] = None
    flight_id: Optional[str] = None
    has_gps: Optional[bool] = None
    has_lidar: Optional[bool] = None
    has_thermal: Optional[bool] = None
    altitude_range: Optional[tuple] = None
    resolution_range: Optional[tuple] = None


@dataclass
class SearchCriteria:
    """Search criteria for drone dataset queries."""
    # Date filtering
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    
    # Time filtering
    time_from: Optional[str] = None
    time_to: Optional[str] = None
    
    # Sensor filtering
    sensors: Optional[List[str]] = None
    
    # Position/orientation filtering
    h20t_orientation: Optional[str] = None
    lidar_position: Optional[str] = None
    multispectral_position: Optional[str] = None
    
    # Data type filtering
    data_types: Optional[List[DataType]] = None
    
    # File type filtering
    file_types: Optional[List[FileType]] = None


@dataclass
class SearchResult:
    """Result of a search operation."""
    file_path: str
    data_type: DataType
    file_type: FileType
    metadata: Dict[str, Any]
    campaign_id: Optional[str] = None
    flight_id: Optional[str] = None
    score: float = 1.0  # Relevance score

    # Additional attributes for better search results
    camera_make: Optional[str] = None
    camera_model: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    file_size: Optional[int] = None
    date_taken: Optional[str] = None
    tags: Optional[str] = None
    description: Optional[str] = None


class DataTypeMatcher:
    """Utility class for matching data types and file extensions."""
    
    # Mapping of file extensions to data types
    EXTENSION_TO_DATATYPE = {
        '.jpg': DataType.IMAGE,
        '.jpeg': DataType.IMAGE,
        '.tiff': DataType.IMAGE,
        '.tif': DataType.IMAGE,
        '.png': DataType.IMAGE,
        '.mp4': DataType.VIDEO,
        '.avi': DataType.VIDEO,
        '.mov': DataType.VIDEO,
        '.bag': DataType.ROSBAG,
        '.yaml': DataType.METADATA,
        '.yml': DataType.METADATA,
        '.json': DataType.METADATA,
        '.csv': DataType.METADATA,
        '.xlsx': DataType.METADATA,
    }
    
    # Mapping of file extensions to file types
    EXTENSION_TO_FILETYPE = {
        '.jpg': FileType.JPEG,
        '.jpeg': FileType.JPEG,
        '.tiff': FileType.TIFF,
        '.tif': FileType.TIFF,
        '.png': FileType.PNG,
        '.mp4': FileType.MP4,
        '.avi': FileType.AVI,
        '.mov': FileType.MOV,
        '.bag': FileType.BAG,
        '.yaml': FileType.YAML,
        '.yml': FileType.YML,
        '.json': FileType.JSON,
        '.csv': FileType.CSV,
        '.xlsx': FileType.XLSX,
    }
    
    @classmethod
    def get_data_type(cls, file_path: str) -> Optional[DataType]:
        """Get data type from file path."""
        import os
        _, ext = os.path.splitext(file_path.lower())
        return cls.EXTENSION_TO_DATATYPE.get(ext)
    
    @classmethod
    def get_file_type(cls, file_path: str) -> Optional[FileType]:
        """Get file type from file path."""
        import os
        _, ext = os.path.splitext(file_path.lower())
        return cls.EXTENSION_TO_FILETYPE.get(ext)
    
    @classmethod
    def is_image_file(cls, file_path: str) -> bool:
        """Check if file is an image."""
        return cls.get_data_type(file_path) == DataType.IMAGE
    
    @classmethod
    def is_video_file(cls, file_path: str) -> bool:
        """Check if file is a video."""
        return cls.get_data_type(file_path) == DataType.VIDEO
    
    @classmethod
    def is_rosbag_file(cls, file_path: str) -> bool:
        """Check if file is a ROS bag."""
        return cls.get_data_type(file_path) == DataType.ROSBAG
