import os
import sys
import shutil
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

def build():
    print("=" * 70)
    print("BUILDING YOUTUBE SHORTS STUDIO PRO DESKTOP EXECUTABLE")
    print("=" * 70)

    dist_dir = ROOT_DIR / "dist"
    build_dir = ROOT_DIR / "build"
    
    # Static & Binaries to bundle
    static_src = str(ROOT_DIR / "static")
    bin_ffmpeg = str(ROOT_DIR / "bin" / "ffmpeg.exe")
    bin_ffprobe = str(ROOT_DIR / "bin" / "ffprobe.exe")
    icon_path = str(ROOT_DIR / "app_icon.ico")

    # PyInstaller arguments
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "YouTubeShortsStudioPro",
        "--noconfirm",
        "--clean",
        "--noconsole",  # Desktop GUI mode without command prompt window
        "--icon", icon_path,
        "--add-data", f"{static_src};static",
        "--add-data", f"{bin_ffmpeg};bin",
        "--add-data", f"{bin_ffprobe};bin",
        "--add-data", f"{icon_path};.",
        "--hidden-import", "uvicorn",
        "--hidden-import", "uvicorn.logging",
        "--hidden-import", "uvicorn.loops",
        "--hidden-import", "uvicorn.loops.auto",
        "--hidden-import", "uvicorn.protocols",
        "--hidden-import", "uvicorn.protocols.http",
        "--hidden-import", "uvicorn.protocols.http.auto",
        "--hidden-import", "uvicorn.lifespan",
        "--hidden-import", "uvicorn.lifespan.on",
        "--hidden-import", "fastapi",
        "--hidden-import", "starlette",
        "--hidden-import", "starlette.staticfiles",
        "--hidden-import", "yt_dlp",
        "--hidden-import", "webview",
        "--hidden-import", "webview.platforms.winforms",
        "--hidden-import", "webview.platforms.edgechromium",
        "--hidden-import", "pythonnet",
        "--hidden-import", "clr_loader",
        "--hidden-import", "PIL",
        "--hidden-import", "requests",
        "--onedir",  # Folder distribution for fast startup & reliable Inno Setup compression
        str(ROOT_DIR / "desktop_main.py")
    ]

    print("Running PyInstaller...")
    res = subprocess.run(cmd, cwd=str(ROOT_DIR))
    if res.returncode != 0:
        print(f"[ERROR] PyInstaller failed with code {res.returncode}")
        sys.exit(res.returncode)

    output_app = dist_dir / "YouTubeShortsStudioPro" / "YouTubeShortsStudioPro.exe"
    if output_app.exists():
        print(f"\n[SUCCESS] Built desktop application at: {output_app}")
    else:
        print(f"\n[ERROR] Output executable not found at: {output_app}")
        sys.exit(1)

if __name__ == "__main__":
    build()
