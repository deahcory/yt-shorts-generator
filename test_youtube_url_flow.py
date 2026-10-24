import sys
sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

print("[TEST] Testing /api/video-info with real YouTube video...")
# Test with a known short public YouTube video (Me at the zoo - 19s)
res = client.post("/api/video-info", json={"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"})
assert res.status_code == 200, f"Failed: {res.text}"
data = res.json()
assert data["success"] is True
info = data["info"]
print(f"[SUCCESS] Title: {info['title']}")
print(f"Uploader: {info['uploader']}")
print(f"Duration: {info['duration']}s")
print(f"Thumbnail URL: {info['thumbnail']}")
print("\n>>> YOUTUBE URL FLOW TEST PASSED WITH EXIT CODE 0 <<<")
sys.exit(0)
