# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/desktop_main.py'],
    pathex=[],
    binaries=[],
    datas=[('C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/static', 'static'), ('C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/bin/ffmpeg.exe', 'bin'), ('C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/bin/ffprobe.exe', 'bin'), ('C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/app_icon.ico', '.')],
    hiddenimports=['uvicorn', 'uvicorn.logging', 'uvicorn.loops', 'uvicorn.loops.auto', 'uvicorn.protocols', 'uvicorn.protocols.http', 'uvicorn.protocols.http.auto', 'uvicorn.lifespan', 'uvicorn.lifespan.on', 'fastapi', 'starlette', 'starlette.staticfiles', 'yt_dlp', 'webview', 'webview.platforms.winforms', 'webview.platforms.edgechromium', 'pythonnet', 'clr_loader', 'PIL', 'requests'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='YouTubeShortsStudioPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:/Users/deahc/.gemini/antigravity/scratch/yt-shorts-generator/app_icon.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='YouTubeShortsStudioPro',
)
