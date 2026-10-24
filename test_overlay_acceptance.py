import os
import sys
import subprocess
import shutil
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

from services.renderer import create_graphic_overlay, render_short_video
from services.profiles import get_profile

source_video = r"C:\Users\deahc\.gemini\antigravity\scratch\yt-shorts-generator\uploads\job_648d7bad_source.mp4"
output_dir = r"C:\Users\deahc\.gemini\antigravity\scratch\yt-shorts-generator\outputs"
artifact_dir = r"C:\Users\deahc\.gemini\antigravity\brain\1731fcab-1379-4ab2-aba8-6d734cd87336"

sleep_profile = get_profile("sleep_relaxation")

hook_headline = "Fall asleep tonight with this gentle story"
subtitle_teaser = "Close your eyes and breathe gently"
badge_text = "BEDTIME AUDIO • PART 1"

styles = ["clean", "banner", "minimal"]
results = {}

print("=" * 70)
print("RUNNING OVERLAY ACCEPTANCE TEST: 40-SECOND LUCKY HORSESHOE CLIP")
print("=" * 70)

for st in styles:
    print(f"\n--- RENDERING STYLE: {st.upper()} ---")
    overlay_png = os.path.join(output_dir, f"acceptance_overlay_{st}.png")
    output_mp4 = os.path.join(output_dir, f"acceptance_horseshoe_{st}.mp4")
    frame_jpg = os.path.join(output_dir, f"framegrab_sleep_{st}.jpg")
    
    # Create overlay
    create_graphic_overlay(
        output_png_path=overlay_png,
        hook_headline=hook_headline,
        subtitle_teaser=subtitle_teaser,
        part_number=1,
        theme="electric_blue",
        badge_text=badge_text,
        overlay_style=st,
        hook_position="upper_third",
        show_eyebrow=True,
        show_lower_third=True,
        font_size_scale=1.0,
        outline_strength=3
    )
    
    # Render 40-second video with FFmpeg
    success = render_short_video(
        source_video_path=source_video,
        output_video_path=output_mp4,
        start_time=0,
        duration=40,
        overlay_png_path=overlay_png,
        layout_mode="blurred_mirror"
    )
    assert success and os.path.exists(output_mp4), f"Failed to render {output_mp4}"
    
    # Extract frame grab at t=6s
    grab_cmd = [
        "ffmpeg", "-y",
        "-ss", "6",
        "-i", output_mp4,
        "-vframes", "1",
        "-update", "1",
        frame_jpg
    ]
    subprocess.run(grab_cmd, capture_output=True, check=True)
    assert os.path.exists(frame_jpg), f"Failed to grab frame {frame_jpg}"
    
    # Copy frame grab to artifact directory for presentation
    artifact_frame_path = os.path.join(artifact_dir, f"framegrab_sleep_{st}.jpg")
    shutil.copyfile(frame_jpg, artifact_frame_path)
    
    # Verify overlay image transparency and safe zones
    overlay_img = Image.open(overlay_png)
    w, h = overlay_img.size
    assert (w, h) == (1080, 1920)
    
    # Check bottom 22% rule (y >= 1498)
    # No non-transparent pixels allowed in bottom 22%
    bottom_crop = overlay_img.crop((0, 1498, 1080, 1920))
    bottom_alpha = [p[3] for p in bottom_crop.getdata() if p[3] > 10]
    assert len(bottom_alpha) == 0, f"FAIL: {len(bottom_alpha)} visible pixels found in bottom 22% in {st} style!"
    
    # Check Clean style: verify the 16:9 focal window (y=656 to 1264) is 100% untouched
    if st == "clean":
        focal_crop = overlay_img.crop((0, 656, 1080, 1264))
        focal_alpha = [p[3] for p in focal_crop.getdata() if p[3] > 10]
        assert len(focal_alpha) == 0, f"FAIL: Clean overlay covers focal center ({len(focal_alpha)} pixels)!"
        print("[PASS] Clean style verification: 16:9 focal window (horseshoe & doorway) is 100% uncovered!")
        
    print(f"[PASS] Style '{st}': Bottom 22% is 100% clean (0 pixels in forbidden zone).")
    print(f"[SUCCESS] Frame grab generated: {frame_jpg} ({os.path.getsize(frame_jpg)} bytes)")
    results[st] = {
        "video": output_mp4,
        "frame": frame_jpg,
        "artifact_frame": artifact_frame_path
    }

print("\n>>> ALL 3 STYLES VERIFIED AND RENDERED WITH EXIT CODE 0 <<<")
sys.exit(0)
