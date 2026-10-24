import os
import sys
from pathlib import Path

# When bundled with PyInstaller, sys._MEIPASS holds bundled static assets & binaries
if getattr(sys, 'frozen', False):
    BUNDLE_DIR = Path(sys._MEIPASS)
    # Store user data (uploads & outputs) in %LOCALAPPDATA% to prevent Program Files permission issues
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "YouTubeShortsStudioPro"
else:
    BUNDLE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BUNDLE_DIR

BASE_DIR = BUNDLE_DIR
UPLOAD_DIR = DATA_DIR / "uploads"
OUTPUT_DIR = DATA_DIR / "outputs"
STATIC_DIR = BUNDLE_DIR / "static"

import json

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# User persistent settings file in LocalAppData
SETTINGS_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "YouTubeShortsStudioPro"
SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
SETTINGS_FILE = SETTINGS_DIR / "settings.json"

def load_settings() -> dict:
    """Loads persistent user settings from disk."""
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_settings(data: dict):
    """Saves user settings to persistent disk storage."""
    current = load_settings()
    current.update(data)
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=2)
    except Exception as e:
        print(f"[WARN] Failed to write settings file: {e}")

def get_gemini_api_key() -> str:
    """Retrieves persisted Gemini API key or environment fallback."""
    settings = load_settings()
    return settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or ""


def get_ffmpeg_binary() -> str:
    """Finds bundled ffmpeg binary or falls back to system PATH."""
    candidates = [
        BUNDLE_DIR / "bin" / "ffmpeg.exe",
        Path(__file__).resolve().parent / "bin" / "ffmpeg.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return "ffmpeg"

def get_ffprobe_binary() -> str:
    """Finds bundled ffprobe binary or falls back to system PATH."""
    candidates = [
        BUNDLE_DIR / "bin" / "ffprobe.exe",
        Path(__file__).resolve().parent / "bin" / "ffprobe.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return "ffprobe"

# Default font candidates on Windows
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
]

def get_system_font(size: int = 48, bold: bool = True):
    from PIL import ImageFont
    if bold:
        for p in [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]:
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()
