"""TIFF metadata parser using PIL/Pillow.

Extracts TIFF tags (camera make/model, datetime, orientation, GPS info)
from TIFF image files using the Pillow library with custom tag mappings
for drone-specific metadata fields.
"""

import os
from PIL import Image, TiffTags
from typing import Dict
from parser.base_parser import BaseParser

class TIFFParser(BaseParser):
    """Parser for extracting metadata from TIFF image files."""
    
    def __init__(self, filepath: str):
        """Initialize TIFF parser with custom tag mappings."""
        super().__init__(filepath)
        # Keep original TIFF tag mappings
        self.tiff_tags = {
            256: "ImageWidth",
            257: "ImageLength", 
            258: "BitsPerSample",
            259: "Compression",
            262: "PhotometricInterpretation",
            270: "ImageDescription",
            271: "Make",
            272: "Model",
            273: "StripOffsets",
            274: "Orientation",
            277: "SamplesPerPixel",
            279: "StripByteCounts",
            280: "MinSampleValue",
            284: "PlanarConfiguration",
            305: "Software",
            306: "DateTime",
            50827: "JPEGInterchangeFormat",
            50713: "CFAPattern",
            50714: "CFAPattern2",
            50735: "BodySerialNumber",
            34853: "GPSInfo",
            34665: "ExifIFD"
        }

    def get_tag_name(self, tag_id: int) -> str:
        """Get human-readable name for TIFF tag ID."""
        if tag_id in self.tiff_tags:
            return self.tiff_tags[tag_id]
        elif tag_id in TiffTags.TAGS:
            return TiffTags.TAGS[tag_id]
        else:
            return f"UnknownTag_{tag_id}"

    def parse(self) -> Dict[str, str]:
        """Extract metadata from TIFF files using PIL library."""
        if not os.path.isfile(self.filepath):
            return {
                "error": f"File not found: {self.filepath}",
                "parse_status": "failed",
                "Parser": "TIFFParser"
            }
        
        metadata: Dict[str, str] = {}
        readable_tags: Dict[str, str] = {}

        try:
            with Image.open(self.filepath) as img:
                metadata["Format"] = img.format
                metadata["Mode"] = img.mode
                metadata["Size"] = f"{img.width}x{img.height}"

                if hasattr(img, "tag_v2"):
                    for tag_id, value in img.tag_v2.items():
                        # Skip XMP metadata as it's very verbose and not human-readable
                        if tag_id == 700:  # XMP tag
                            continue
                        tag_name = self.get_tag_name(tag_id)
                        readable_tags[tag_name] = str(value)

                    metadata["TIFFTags"] = readable_tags

                    # Keep original field names - extract standard fields
                    if 306 in img.tag_v2:  # DateTime
                        metadata["DateTime"] = str(img.tag_v2[306])

                    if 274 in img.tag_v2:  # Orientation
                        metadata["Orientation"] = str(img.tag_v2[274])

                    if 270 in img.tag_v2:  # ImageDescription
                        metadata["ImageDescription"] = str(img.tag_v2[270])

                    if 271 in img.tag_v2:  # Make
                        metadata["Make"] = str(img.tag_v2[271])

                    if 272 in img.tag_v2:  # Model
                        metadata["Model"] = str(img.tag_v2[272])

                    if 305 in img.tag_v2:  # Software
                        metadata["Software"] = str(img.tag_v2[305])

                    if 50735 in img.tag_v2:  # BodySerialNumber
                        metadata["BodySerialNumber"] = str(img.tag_v2[50735])

                metadata["Parser"] = "TIFFParser"
            return metadata
        except Exception as e:
            return {
                "error": str(e),
                "parse_status": "failed",
                "Parser": "TIFFParser"
            }
