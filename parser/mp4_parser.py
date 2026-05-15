"""MP4 video metadata parser using ffprobe.

Extracts video and audio stream metadata (codec, resolution, frame rate,
duration) from MP4 files by invoking the ffprobe command-line tool.
"""

import os
import subprocess
import json
from typing import Dict
from parser.base_parser import BaseParser

class MP4Parser(BaseParser):
    """Parser for extracting metadata from MP4 video files using ffprobe."""
    
    def parse(self) -> Dict[str, str]:
        """Extract metadata from MP4 files using ffprobe command-line tool."""
        if not os.path.isfile(self.filepath):
            return {
                "error": f"File not found: {self.filepath}",
                "parse_status": "failed",
                "Parser": "MP4Parser"
            }

        metadata: Dict[str, str] = {}

        try:
            # Use ffprobe to extract metadata
            cmd = [
                "ffprobe",
                "-v", "error",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                self.filepath
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            if result.returncode != 0:
                raise RuntimeError(f"ffprobe error: {result.stderr}")

            probe_data = json.loads(result.stdout)

            # Extract format-level metadata
            format_info = probe_data.get("format", {})
            metadata["Filename"] = format_info.get("filename")
            metadata["Duration"] = format_info.get("duration")
            metadata["Size"] = format_info.get("size")
            metadata["BitRate"] = format_info.get("bit_rate")
            metadata["Format"] = format_info.get("format_long_name")

            # Optionally extract video/audio stream info
            for stream in probe_data.get("streams", []):
                if stream.get("codec_type") == "video":
                    metadata["VideoCodec"] = stream.get("codec_name")
                    metadata["Width"] = str(stream.get("width"))
                    metadata["Height"] = str(stream.get("height"))
                    metadata["FrameRate"] = stream.get("avg_frame_rate")
                elif stream.get("codec_type") == "audio":
                    metadata["AudioCodec"] = stream.get("codec_name")
                    metadata["AudioChannels"] = str(stream.get("channels"))

            metadata["Parser"] = "MP4Parser"
            return metadata

        except Exception as e:
            return {
                "error": str(e),
                "parse_status": "failed",
                "Parser": "MP4Parser"
            }
