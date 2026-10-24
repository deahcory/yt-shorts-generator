import os
import sys
import time
import socket
import threading
from pathlib import Path
import urllib.request
import webview

# Paths configuration
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import app as app_module
from app import app
import uvicorn

def is_server_ready(port: int) -> bool:
    """Checks if server on port is responding."""
    try:
        url = f"http://127.0.0.1:{port}/api/profiles"
        with urllib.request.urlopen(url, timeout=1) as resp:
            return resp.status == 200
    except Exception:
        return False

def find_available_port(default_port: int = 8000) -> int:
    """Finds an open port starting from default_port."""
    for p in range(default_port, default_port + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    return 8000

def run_server(port: int, server_holder: dict):
    config = uvicorn.Config(
        app=app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        access_log=False
    )
    server = uvicorn.Server(config)
    server_holder["server"] = server
    server.run()

def apply_window_icon(icon_path: str):
    """Applies custom .ico icon to the native WinForms window frame and taskbar."""
    try:
        time.sleep(0.6)
        if os.path.exists(icon_path):
            import System.Drawing
            import webview.platforms.winforms as wf
            ico = System.Drawing.Icon(icon_path)
            for form in wf.BrowserView.instances.values():
                form.Icon = ico
    except Exception:
        pass

def main():
    target_port = 8000
    server_started_here = False
    server_holder = {}

    # 1. Check if backend is already running; start in daemon thread if not
    if not is_server_ready(target_port):
        target_port = find_available_port(8000)
        server_thread = threading.Thread(target=run_server, args=(target_port, server_holder), daemon=True)
        server_thread.start()
        server_started_here = True

        start_wait = time.time()
        while time.time() - start_wait < 15:
            if is_server_ready(target_port):
                break
            time.sleep(0.3)

    app_url = f"http://127.0.0.1:{target_port}/"
    icon_path = str(APP_DIR / "app_icon.ico")

    # Persistent storage directory for embedded WebView2
    storage_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "YouTubeShortsStudioPro" / "webview_data"
    storage_dir.mkdir(parents=True, exist_ok=True)

    # 2. Configure native window settings
    webview.settings['ALLOW_DOWNLOADS'] = True
    webview.settings['SHOW_DEFAULT_MENUS'] = False

    # Apply app icon in background thread once window renders
    icon_thread = threading.Thread(target=apply_window_icon, args=(icon_path,), daemon=True)
    icon_thread.start()

    # 3. Create native Windows desktop application window
    window = webview.create_window(
        title="YouTube Shorts Studio Pro",
        url=app_url,
        width=1320,
        height=900,
        min_size=(980, 680),
        text_select=True,
        background_color="#0a0c10"
    )

    # Starts native WinForms/WebView2 application loop with persistent storage enabled
    webview.start(
        gui="edgechromium",
        debug=False,
        private_mode=False,
        storage_path=str(storage_dir)
    )

    # 4. Clean shutdown when the desktop window is closed
    if "server" in server_holder:
        try:
            server_holder["server"].should_exit = True
        except Exception:
            pass

    os._exit(0)

if __name__ == "__main__":
    main()
