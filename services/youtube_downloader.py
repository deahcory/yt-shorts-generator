import os
import subprocess
import json
import uuid
import yt_dlp
from pathlib import Path
from config import UPLOAD_DIR, get_ffprobe_binary, get_ffmpeg_binary

def extract_youtube_info(url: str):
    """Fetches video metadata without downloading the full video stream."""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'ios', 'web']
            }
        },
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "title": info.get("title", "Untitled Video"),
            "uploader": info.get("uploader", "Unknown Creator"),
            "duration": int(info.get("duration", 0)),
            "thumbnail": info.get("thumbnail", ""),
            "description": (info.get("description", "") or "")[:1000],
            "tags": info.get("tags", []),
            "view_count": info.get("view_count", 0),
            "webpage_url": info.get("webpage_url", url),
        }

def download_youtube_video(url: str, output_dir: Path, job_id: str):
    """Downloads highest available 1080p/720p mp4 stream and returns filepath."""
    target_pattern = str(output_dir / f"{job_id}_source.%(ext)s")
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': target_pattern,
        'merge_output_format': 'mp4',
        'quiet': False,
        'no_warnings': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'ios', 'web']
            }
        },
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        final_filename = ydl.prepare_filename(info)
        # Ensure mp4 extension
        if not final_filename.endswith(".mp4"):
            mp4_candidate = str(Path(final_filename).with_suffix(".mp4"))
            if os.path.exists(mp4_candidate):
                return mp4_candidate, info
        return final_filename, info

def probe_local_video(file_path: str):
    """Probes local uploaded video for duration and resolution using ffprobe/ffmpeg."""
    cmd = [
        get_ffprobe_binary(),
        "-v", "error",
        "-show_entries", "format=duration:stream=width,height",
        "-of", "json",
        file_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        duration = float(data.get("format", {}).get("duration", 0))
        streams = data.get("streams", [{}])
        width = int(streams[0].get("width", 1920)) if streams else 1920
        height = int(streams[0].get("height", 1080)) if streams else 1080
        return {
            "title": Path(file_path).stem.replace("_", " ").title(),
            "uploader": "Local File Upload",
            "duration": int(duration),
            "width": width,
            "height": height,
            "thumbnail": "",
            "description": f"Uploaded local video file ({Path(file_path).name})",
            "tags": ["uploaded", "video"],
            "webpage_url": "",
        }
    except Exception:
        # Fallback duration estimate
        return {
            "title": Path(file_path).stem.replace("_", " ").title(),
            "uploader": "Local File Upload",
            "duration": 180,
            "width": 1920,
            "height": 1080,
            "thumbnail": "",
            "description": "Local video file",
            "tags": ["shorts"],
            "webpage_url": "",
        }
