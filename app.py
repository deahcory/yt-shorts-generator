import os
import time
import uuid
import asyncio
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import UPLOAD_DIR, OUTPUT_DIR, STATIC_DIR, load_settings, save_settings, get_gemini_api_key
from services.youtube_downloader import extract_youtube_info, download_youtube_video, probe_local_video
from services.profiles import (
    PROFILES,
    get_profile,
    match_profile_from_description,
    interpret_custom_channel_profile
)
from services.analyzer import analyze_and_plan_shorts
from services.renderer import create_graphic_overlay, render_short_video
from services.metadata_optimizer import format_shorts_seo_package

app = FastAPI(title="YouTube Shorts Studio Pro")

# Initialize environment with persistent settings
_persisted_key = get_gemini_api_key()
if _persisted_key:
    os.environ["GEMINI_API_KEY"] = _persisted_key

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory jobs tracking
jobs = {}

class GenerateRequest(BaseModel):
    url: Optional[str] = None
    file_id: Optional[str] = None
    num_shorts: int = 3
    profile_id: str = "high_energy_viral"
    channel_description: Optional[str] = None
    theme: Optional[str] = None
    layout_mode: str = "blurred_mirror"
    gemini_api_key: Optional[str] = None
    overlay_style: Optional[str] = None
    hook_position: str = "upper_third"
    show_eyebrow: bool = True
    show_lower_third: bool = True
    font_size_scale: float = 1.0
    outline_strength: int = 3

class VideoInfoRequest(BaseModel):
    url: str

class MatchProfileRequest(BaseModel):
    description: str

class SettingsRequest(BaseModel):
    gemini_api_key: Optional[str] = None

@app.get("/api/settings")
def get_app_settings():
    """Returns persistent application settings."""
    settings = load_settings()
    key = settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or ""
    return {
        "gemini_api_key": key,
        "has_key": bool(key)
    }

@app.post("/api/settings")
def save_app_settings(req: SettingsRequest):
    """Saves application settings permanently to disk and updates environment."""
    key = (req.gemini_api_key or "").strip()
    save_settings({"gemini_api_key": key})
    if key:
        os.environ["GEMINI_API_KEY"] = key
    else:
        if "GEMINI_API_KEY" in os.environ:
            del os.environ["GEMINI_API_KEY"]
    return {
        "status": "success",
        "has_key": bool(key),
        "message": "API key saved permanently."
    }


LAST_HEARTBEAT_TIME = time.time()

@app.get("/api/heartbeat")
def heartbeat_ping():
    global LAST_HEARTBEAT_TIME
    LAST_HEARTBEAT_TIME = time.time()
    return {"status": "alive", "timestamp": LAST_HEARTBEAT_TIME}

@app.get("/api/profiles")
def list_profiles():
    """Returns the list of available channel profiles."""
    profile_list = []
    for pid, p in PROFILES.items():
        profile_list.append({
            "id": pid,
            "name": p["name"],
            "goal": p["goal"],
            "tone": p["tone"],
            "hook_rules": p["hook_rules"],
            "recommended_theme": p.get("recommended_theme", "neon_yellow"),
            "default_overlay_style": p.get("default_overlay_style", "clean")
        })
    return {"profiles": profile_list}

@app.post("/api/match-profile")
def match_profile_api(req: MatchProfileRequest):
    """Matches a user's channel description to the closest profile."""
    matched_id = match_profile_from_description(req.description)
    prof = get_profile(matched_id, req.description)
    return {
        "matched_id": matched_id,
        "profile": {
            "id": prof["id"],
            "name": prof["name"],
            "goal": prof["goal"],
            "tone": prof["tone"]
        }
    }

@app.post("/api/interpret-profile")
def interpret_profile_api(req: MatchProfileRequest):
    """Interprets a custom description into a full, active profile object."""
    prof = interpret_custom_channel_profile(req.description)
    return {
        "success": True,
        "profile": prof
    }

@app.post("/api/video-info")
def get_video_info(req: VideoInfoRequest):
    if not req.url:
        raise HTTPException(status_code=400, detail="URL is required")
    try:
        info = extract_youtube_info(req.url)
        return {"success": True, "info": info}
    except Exception as e:
        err_msg = str(e)
        if "This video is not available" in err_msg or "Video unavailable" in err_msg:
            detail = (
                "YouTube reports this video is unavailable. Please check the URL for typos "
                "(YouTube video IDs are case-sensitive) and verify that the video is not set to Private. "
                "Tip: You can also switch to the '📁 Upload Local Video' tab to upload your MP4 directly!"
            )
        elif "Private video" in err_msg:
            detail = (
                "This video is set to Private on YouTube. Please set it to Public/Unlisted, "
                "or switch to the '📁 Upload Local Video' tab to upload your MP4 file directly."
            )
        else:
            detail = f"Failed to fetch video details: {err_msg}"
        raise HTTPException(status_code=400, detail=detail)

@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".mp4", ".mov", ".mkv", ".avi", ".webm")):
        raise HTTPException(status_code=400, detail="Please upload a valid MP4/MOV/MKV video file")
    
    file_id = f"upload_{uuid.uuid4().hex[:8]}"
    ext = Path(file.filename).suffix or ".mp4"
    dest_path = UPLOAD_DIR / f"{file_id}{ext}"
    
    with open(dest_path, "wb") as f:
        content = await file.read()
        f.write(content)
        
    info = probe_local_video(str(dest_path))
    info["file_id"] = file_id
    info["filename"] = file.filename
    info["path"] = str(dest_path)
    
    return {"success": True, "info": info}

def process_shorts_job(
    job_id: str,
    url: Optional[str],
    file_id: Optional[str],
    num_shorts: int,
    profile_id: str,
    channel_description: Optional[str],
    theme: Optional[str],
    layout_mode: str,
    gemini_api_key: Optional[str],
    overlay_style: Optional[str] = None,
    hook_position: str = "upper_third",
    show_eyebrow: bool = True,
    show_lower_third: bool = True,
    font_size_scale: float = 1.0,
    outline_strength: int = 3
):
    try:
        jobs[job_id]["status"] = "processing"
        jobs[job_id]["percent"] = 10
        jobs[job_id]["message"] = "Preparing video source..."

        # Resolve channel profile
        profile = get_profile(profile_id, channel_description)
        selected_theme = theme or profile.get("recommended_theme", "neon_yellow")
        chosen_overlay_style = overlay_style or profile.get("default_overlay_style", "clean")

        source_video_path = None
        video_meta = {}

        if url:
            jobs[job_id]["message"] = "Fetching & downloading YouTube video stream..."
            try:
                source_video_path, raw_info = download_youtube_video(url, UPLOAD_DIR, job_id)
            except Exception as dl_err:
                err_str = str(dl_err)
                if "This video is not available" in err_str or "Video unavailable" in err_str:
                    raise Exception(
                        "YouTube reports this video is unavailable. Please check the URL for typos "
                        "or privacy settings, or switch to the '📁 Upload Local Video' tab to upload your MP4 directly."
                    )
                raise Exception(f"YouTube download error: {err_str}")
            video_meta = {
                "title": raw_info.get("title", "YouTube Video"),
                "description": raw_info.get("description", ""),
                "duration": int(raw_info.get("duration", 120)),
                "thumbnail": raw_info.get("thumbnail", ""),
            }
        elif file_id:
            candidates = list(UPLOAD_DIR.glob(f"{file_id}.*"))
            if not candidates:
                raise Exception("Uploaded video file not found on server")
            source_video_path = str(candidates[0])
            video_meta = probe_local_video(source_video_path)
        else:
            raise Exception("No video URL or uploaded file provided")

        jobs[job_id]["percent"] = 35
        jobs[job_id]["message"] = f"Planning {num_shorts} Shorts under '{profile['name']}' profile..."
        
        # Plan shorts strictly adhering to active profile
        active_api_key = gemini_api_key or get_gemini_api_key()
        shorts_plan = analyze_and_plan_shorts(
            video_info=video_meta,
            num_shorts=num_shorts,
            profile_id=profile_id,
            channel_description=channel_description,
            api_key=active_api_key
        )
        
        rendered_shorts = []
        total_clips = len(shorts_plan)
        
        for idx, short in enumerate(shorts_plan):
            clip_idx = idx + 1
            progress_base = 40 + int((idx / total_clips) * 50)
            jobs[job_id]["percent"] = progress_base
            jobs[job_id]["message"] = f"Rendering Short #{clip_idx}/{total_clips} ({profile['name']} style)..."
            
            # Generate transparent graphic overlay
            overlay_filename = f"{job_id}_overlay_{clip_idx}.png"
            overlay_path = str(OUTPUT_DIR / overlay_filename)
            create_graphic_overlay(
                output_png_path=overlay_path,
                hook_headline=short["hook_headline"],
                subtitle_teaser=short["subtitle_teaser"],
                part_number=clip_idx,
                theme=selected_theme,
                badge_text=short.get("badge_text"),
                overlay_style=chosen_overlay_style,
                hook_position=hook_position,
                show_eyebrow=show_eyebrow,
                show_lower_third=show_lower_third,
                font_size_scale=font_size_scale,
                outline_strength=outline_strength
            )
            
            # Render video with FFmpeg
            short_filename = f"{job_id}_short_{clip_idx}.mp4"
            output_video_path = str(OUTPUT_DIR / short_filename)
            
            success = render_short_video(
                source_video_path=source_video_path,
                output_video_path=output_video_path,
                start_time=short["start_time"],
                duration=short["duration"],
                overlay_png_path=overlay_path,
                layout_mode=layout_mode
            )
            
            if success:
                seo_package = format_shorts_seo_package(
                    short_data=short,
                    original_video_title=video_meta.get("title", ""),
                    profile=profile
                )
                rendered_shorts.append({
                    "clip_index": clip_idx,
                    "filename": short_filename,
                    "video_url": f"/outputs/{short_filename}",
                    "overlay_url": f"/outputs/{overlay_filename}",
                    "start_time": short["start_time"],
                    "end_time": short["end_time"],
                    "duration": short["duration"],
                    "hook_headline": short["hook_headline"],
                    "subtitle_teaser": short["subtitle_teaser"],
                    "badge_text": short.get("badge_text"),
                    "profile_name": profile["name"],
                    "seo": seo_package
                })

        jobs[job_id]["percent"] = 100
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["message"] = f"Successfully generated {len(rendered_shorts)} Shorts tailored to {profile['name']}!"
        jobs[job_id]["results"] = rendered_shorts
        jobs[job_id]["source_meta"] = video_meta
        jobs[job_id]["profile"] = {
            "id": profile["id"],
            "name": profile["name"],
            "goal": profile["goal"]
        }

    except Exception as e:
        print(f"[JOB ERROR] {e}")
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["message"] = f"Error: {str(e)}"

@app.post("/api/generate-shorts")
def start_generation(req: GenerateRequest, background_tasks: BackgroundTasks):
    if not req.url and not req.file_id:
        raise HTTPException(status_code=400, detail="Provide either a YouTube URL or an uploaded video file.")
    
    num_shorts = max(1, min(10, req.num_shorts))
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    
    jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "percent": 0,
        "message": "Initializing generation queue...",
        "results": [],
        "error": None
    }
    
    background_tasks.add_task(
        process_shorts_job,
        job_id=job_id,
        url=req.url,
        file_id=req.file_id,
        num_shorts=num_shorts,
        profile_id=req.profile_id,
        channel_description=req.channel_description,
        theme=req.theme,
        layout_mode=req.layout_mode,
        gemini_api_key=req.gemini_api_key,
        overlay_style=req.overlay_style,
        hook_position=req.hook_position,
        show_eyebrow=req.show_eyebrow,
        show_lower_third=req.show_lower_third,
        font_size_scale=req.font_size_scale,
        outline_strength=req.outline_strength
    )
    
    return {"success": True, "job_id": job_id}

@app.get("/api/progress/{job_id}")
def get_progress(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]

@app.get("/api/shorts/{job_id}")
def get_shorts_results(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]

# Mount outputs and static assets
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")
