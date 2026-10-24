import os
import re
import json
import random
import requests
from typing import List, Dict, Any
from services.profiles import (
    PROFILES,
    get_profile,
    match_profile_from_description,
    clean_hashtag_from_text,
    sanitize_text_for_profile
)

def plan_shorts_heuristic(
    video_info: Dict[str, Any],
    num_shorts: int,
    profile: Dict[str, Any]
) -> List[Dict[str, Any]]:
    duration = max(int(video_info.get("duration", 60)), 10)
    title = video_info.get("title", "Featured Video")
    
    # Target clip duration: between 15s and 50s, bounded by duration
    target_clip_length = min(40, max(10, min(duration, int(duration / max(num_shorts, 1)))))
    if target_clip_length < 5:
        target_clip_length = duration

    max_start = max(0, duration - target_clip_length)
    step = max_start / max(num_shorts, 1) if num_shorts > 1 else 0
    
    clean_title_snippet = title.split("|")[0].split("-")[0].strip()
    
    # Bug fix: generate clean hashtag without word truncation
    context_hashtag = clean_hashtag_from_text(clean_title_snippet, max_words=3)
    
    templates = profile.get("hook_templates", [])
    if not templates:
        templates = [{"headline": "Key Highlight from Episode", "teaser": "Watch the core takeaway"}]
        
    shorts_plan = []
    for i in range(num_shorts):
        start = int(i * step)
        if start > max_start:
            start = max_start
            
        clip_dur = min(target_clip_length, duration - start)
        if clip_dur <= 0:
            clip_dur = duration
            start = 0
            
        end = start + clip_dur
            
        template = templates[i % len(templates)]
        hook_headline = template["headline"]
        subtitle_teaser = template["teaser"]
        
        # Build Title according to profile pattern
        title_pat = profile.get("title_pattern", "{clean_title} (Part {part}) #shorts")
        short_title = title_pat.format(
            clean_title=clean_title_snippet,
            part=i + 1
        )
        
        # Build Seed Tags + contextual tags
        profile_tags = list(profile.get("seed_tags", ["shorts", "video"]))
        if clean_title_snippet.lower() not in profile_tags:
            profile_tags.append(clean_title_snippet.lower())
        tags_str = ", ".join(profile_tags)
        
        # Build Hashtags: profile seed hashtags + context hashtag
        hashtags = list(profile.get("seed_hashtags", ["#shorts"]))
        if context_hashtag and context_hashtag not in hashtags:
            hashtags.append(context_hashtag)
            
        # Build Description from profile template
        desc_template = profile.get("description_template", "From: {title}\n\n{hashtags}")
        description = desc_template.format(
            title=title,
            hashtags=" ".join(hashtags)
        )
        
        # Strict Profile Sanitization (removing banned words, emojis, or exclamation marks if forbidden)
        hook_headline = sanitize_text_for_profile(hook_headline, profile)
        subtitle_teaser = sanitize_text_for_profile(subtitle_teaser, profile)
        short_title = sanitize_text_for_profile(short_title, profile)
        description = sanitize_text_for_profile(description, profile)
        
        # Enforce Sleep & Relaxation requirements:
        # First hook line must carry the sleep promise explicitly (fall asleep, drift off, bedtime)
        is_sleep_target = (profile.get("id") == "sleep_relaxation" or "sleep" in profile.get("name", "").lower() or "bedtime" in profile.get("name", "").lower())
        if is_sleep_target and i == 0:
            if not any(k in hook_headline.lower() for k in ["fall asleep", "drift off", "bedtime"]):
                hook_headline = "Fall asleep tonight with this gentle story"
        
        # Ensure banned generic fillers never appear
        clean_hashtags = []
        for h in hashtags:
            if h.lower() in ["#creator", "#highlights", "#keymoment"] and h.lower() not in [x.lower() for x in profile.get("seed_hashtags", [])]:
                continue
            clean_hashtags.append(h)
        hashtags = clean_hashtags

        badge_template = profile.get("badge_text", "PART {part}")
        badge_text = badge_template.format(part=i + 1)
        badge_text = sanitize_text_for_profile(badge_text, profile)

        shorts_plan.append({
            "clip_index": i + 1,
            "start_time": start,
            "end_time": end,
            "duration": clip_dur,
            "hook_headline": hook_headline,
            "subtitle_teaser": subtitle_teaser,
            "badge_text": badge_text,
            "title": short_title,
            "description": description,
            "tags": tags_str,
            "hashtags": hashtags,
            "sound_recommendation": profile.get("sound_recommendation", "Channel appropriate audio.")
        })
        
    return shorts_plan

def plan_shorts_with_gemini(
    video_info: Dict[str, Any],
    num_shorts: int,
    profile: Dict[str, Any],
    api_key: str
) -> List[Dict[str, Any]]:
    title = video_info.get("title", "")
    description = video_info.get("description", "")[:1500]
    duration = int(video_info.get("duration", 180))
    
    banned_str = ", ".join(profile.get("banned_patterns", []))
    
    prompt = f"""You are a master YouTube Shorts strategist specializing in the "{profile['name']}" channel niche.
Channel Goal: {profile['goal']}
Channel Tone: {profile['tone']}
Hook Rules: {profile['hook_rules']}
Banned Words/Patterns: {banned_str}
Allows Emojis: {profile.get('allows_emojis', True)}
Allows Exclamation Marks: {profile.get('allows_exclamation', True)}

Video Context:
Title: {title}
Description: {description}
Duration: {duration} seconds

Plan exactly {num_shorts} YouTube Shorts adhering strictly to the "{profile['name']}" profile.
CRITICAL RULES:
1. start_time (seconds) and end_time (seconds) within 0 to {max(0, duration - 10)}.
2. hook_headline: 3-8 word headline overlay matching hook rules and tone.
3. subtitle_teaser: 4-8 word lower-screen caption matching tone.
4. title: YouTube title tailored to niche (under 60 characters).
5. description: Profile-aligned description including channel call-to-action.
6. tags: Comma-separated high-relevance tags.
7. hashtags: Array of clean hashtags. NEVER truncate any hashtag mid-word!
8. profile_fit_score: Integer 90-99 evaluating fit to the profile.
9. profile_fit_reasoning: 1-2 sentence explanation of profile fit.
10. sound_recommendation: Sound advice for this niche.

Return ONLY raw JSON conforming to:
{{
  "shorts": [
    {{
      "clip_index": 1,
      "start_time": 0,
      "end_time": 30,
      "hook_headline": "...",
      "subtitle_teaser": "...",
      "title": "...",
      "description": "...",
      "tags": "...",
      "hashtags": ["#tag1", "..."],
      "profile_fit_score": 96,
      "profile_fit_reasoning": "...",
      "sound_recommendation": "..."
    }}
  ]
}}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"response_mime_type": "application/json"}
    }
    
    try:
        res = requests.post(url, json=payload, timeout=20)
        if res.status_code == 200:
            data = res.json()
            raw_text = data['candidates'][0]['content']['parts'][0]['text']
            parsed = json.loads(raw_text)
            if "shorts" in parsed and len(parsed["shorts"]) > 0:
                shorts = parsed["shorts"]
                for i, s in enumerate(shorts):
                    s["start_time"] = max(0, min(duration - 5, int(s.get("start_time", 0))))
                    s["end_time"] = min(duration, max(s["start_time"] + 5, int(s.get("end_time", s["start_time"] + 30))))
                    s["duration"] = s["end_time"] - s["start_time"]
                    
                    # Apply profile sanitization
                    s["hook_headline"] = sanitize_text_for_profile(s["hook_headline"], profile)
                    s["subtitle_teaser"] = sanitize_text_for_profile(s["subtitle_teaser"], profile)
                    s["title"] = sanitize_text_for_profile(s["title"], profile)
                    s["description"] = sanitize_text_for_profile(s["description"], profile)
                    
                    badge_template = profile.get("badge_text", "PART {part}")
                    s["badge_text"] = sanitize_text_for_profile(badge_template.format(part=i + 1), profile)
                    
                    # Ensure hashtag clean formatting
                    clean_tags = []
                    for h in s.get("hashtags", []):
                        if not h.startswith("#"):
                            h = "#" + h
                        # Ensure no mid-word truncation
                        clean_tags.append(re.sub(r'[^a-zA-Z0-9#]', '', h))
                    s["hashtags"] = clean_tags or profile.get("seed_hashtags", ["#shorts"])
                    
                return shorts[:num_shorts]
    except Exception as e:
        print(f"[WARN] Gemini planning failed ({e}). Falling back to algorithmic heuristics.")
        
    return plan_shorts_heuristic(video_info, num_shorts, profile)

def analyze_and_plan_shorts(
    video_info: Dict[str, Any],
    num_shorts: int,
    profile_id: str = "high_energy_viral",
    channel_description: str = None,
    api_key: str = None
) -> List[Dict[str, Any]]:
    # Resolve profile
    if profile_id == "auto" and channel_description:
        resolved_id = match_profile_from_description(channel_description)
        profile = get_profile(resolved_id, channel_description)
    else:
        profile = get_profile(profile_id, channel_description)

    active_key = api_key or os.environ.get("GEMINI_API_KEY")
    if active_key and len(active_key) > 10:
        try:
            return plan_shorts_with_gemini(video_info, num_shorts, profile, active_key)
        except Exception:
            pass
            
    return plan_shorts_heuristic(video_info, num_shorts, profile)
