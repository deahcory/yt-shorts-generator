import os
import sys
import subprocess
import time

sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from app import app
from config import UPLOAD_DIR, OUTPUT_DIR

print("[TEST] Initializing FastAPI TestClient with Profiles...")
client = TestClient(app)

# 1. Test profiles list endpoint
res_prof = client.get("/api/profiles")
assert res_prof.status_code == 200
profiles = res_prof.json()["profiles"]
profile_ids = [p["id"] for p in profiles]
assert "sleep_relaxation" in profile_ids
assert "finance_business" in profile_ids
assert "education_howto" in profile_ids
assert "comedy_entertainment" in profile_ids
assert "high_energy_viral" in profile_ids
assert "news_commentary" in profile_ids
assert "custom" in profile_ids
print(f"[SUCCESS] Shipped {len(profiles)} profiles verified.")

# 2. Test profile auto-matching from description
res_match = client.post("/api/match-profile", json={"description": "I create soothing bedtime stories for people trying to fall asleep"})
assert res_match.status_code == 200
matched = res_match.json()
assert matched["matched_id"] == "sleep_relaxation"
print("[SUCCESS] Auto-matching identified 'sleep_relaxation' from channel description.")

# 3. Create a 6-second synthetic test video
sample_video_path = str(UPLOAD_DIR / "sample_source_test.mp4")
if os.path.exists(sample_video_path):
    os.remove(sample_video_path)

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "testsrc=duration=6:size=1280x720:rate=30",
    "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    sample_video_path
]
subprocess.run(cmd, capture_output=True, check=True)

with open(sample_video_path, "rb") as f:
    upload_res = client.post("/api/upload", files={"file": ("sample_source_test.mp4", f, "video/mp4")})
file_id = upload_res.json()["info"]["file_id"]

# 4. Generate Short under Sleep & Relaxation profile
gen_res = client.post("/api/generate-shorts", json={
    "file_id": file_id,
    "num_shorts": 1,
    "profile_id": "sleep_relaxation",
    "layout_mode": "blurred_mirror"
})
assert gen_res.status_code == 200
job_id = gen_res.json()["job_id"]

prog_res = client.get(f"/api/progress/{job_id}")
results = prog_res.json()["results"]
assert len(results) == 1
short = results[0]
seo = short["seo"]

# Verify Sleep & Relaxation compliance
assert any(p in short["hook_headline"].lower() for p in ["fall asleep", "drift off", "bedtime"])
assert "!" not in short["hook_headline"]
assert "!" not in seo["title"]
assert seo["profile_fit_score"] >= 90
assert "add a trending background audio track" not in " ".join(seo["posting_checklist"]).lower()
for h in seo["hashtags"]:
    assert not h.endswith(".")
    assert "Horshesh" not in h

print("[SUCCESS] Sleep & Relaxation end-to-end rendering and metadata verified!")
print("\n>>> ALL TESTS PASSED! EXIT CODE 0 <<<")
sys.exit(0)
