"""JPEG metadata parser using EXIF extraction.

Extracts EXIF metadata (camera make/model, date, orientation, color space)
from JPEG image files using the exifread library.
"""

import os
import exifread
from typing import Dict
from parser.base_parser import BaseParser

class JPEGParser(BaseParser):
    """Parser for extracting EXIF metadata from JPEG image files."""
    
    def parse(self) -> Dict[str, str]:
        """Extract EXIF metadata from JPEG files using exifread library."""
        if not os.path.isfile(self.filepath):
            return {
                "error": f"File not found: {self.filepath}",
                "parse_status": "failed",
                "Parser": "JPEGParser"
            }

        metadata: Dict[str, str] = {}
        raw_tags: Dict[str, str] = {}

        try:
            with open(self.filepath, "rb") as image_file:
                tags = exifread.process_file(image_file, details=False)

            if not tags:
                metadata["info"] = "No EXIF metadata found"
            else:
                for tag, value in tags.items():
                    raw_tags[tag] = str(value)

                # Store original tags
                metadata["RawEXIF"] = raw_tags

                # Extract common fields - keeping original field names
                datetime_str = raw_tags.get("EXIF DateTimeOriginal") or raw_tags.get("Image DateTime")
                if datetime_str:
                    metadata["DateTime"] = datetime_str

                # Keep original field names
                if "Image Make" in raw_tags:
                    metadata["Image Make"] = raw_tags["Image Make"]
                
                if "Image Model" in raw_tags:
                    metadata["Image Model"] = raw_tags["Image Model"]

                orientation = raw_tags.get("Image Orientation")
                if orientation:
                    metadata["Image Orientation"] = orientation

                if "EXIF ColorSpace" in raw_tags:
                    colorspace = raw_tags["EXIF ColorSpace"]
                    metadata["EXIF ColorSpace"] = colorspace

            metadata["Parser"] = "JPEGParser"
            return metadata

        except Exception as e:
            return {
                "error": str(e),
                "parse_status": "failed",
                "Parser": "JPEGParser"
            }
