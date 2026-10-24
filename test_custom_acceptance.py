import json
import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from services.youtube_downloader import probe_local_video
from services.profiles import get_profile, interpret_custom_channel_profile
from services.analyzer import analyze_and_plan_shorts
from services.metadata_optimizer import format_shorts_seo_package

def run_acceptance_test():
    source_path = ROOT_DIR / "uploads" / "job_648d7bad_source.mp4"
    if not source_path.exists():
        print(f"Error: {source_path} does not exist.")
        sys.exit(1)

    video_info = probe_local_video(str(source_path))
    video_info["title"] = "The Lucky Horseshoe"

    print("=" * 80)
    print("RUNNING ACCEPTANCE TEST: CUSTOM CHANNEL PROFILES IN YT SHORTS STUDIO PRO")
    print(f"Source Video Title: {video_info['title']}")
    print(f"Duration: {video_info['duration']} seconds")
    print("=" * 80)

    # ----------------------------------------------------
    # Case (a): "boring bedtime stories to fall asleep to"
    # ----------------------------------------------------
    desc_a = "boring bedtime stories to fall asleep to"
    profile_obj_a = interpret_custom_channel_profile(desc_a)
    shorts_plan_a = analyze_and_plan_shorts(
        video_info=video_info,
        num_shorts=1,
        profile_id="custom",
        channel_description=desc_a
    )
    short_a = shorts_plan_a[0]
    seo_a = format_shorts_seo_package(
        short_data=short_a,
        original_video_title=video_info["title"],
        profile=profile_obj_a
    )
    full_output_a = {
        "clip_index": short_a["clip_index"],
        "start_time": short_a["start_time"],
        "end_time": short_a["end_time"],
        "duration": short_a["duration"],
        "badge_text": short_a["badge_text"],
        "hook_headline": short_a["hook_headline"],
        "subtitle_teaser": short_a["subtitle_teaser"],
        "seo": seo_a
    }

    # ----------------------------------------------------
    # Case (b): "high-energy day trading tips for beginners"
    # ----------------------------------------------------
    desc_b = "high-energy day trading tips for beginners"
    profile_obj_b = interpret_custom_channel_profile(desc_b)
    shorts_plan_b = analyze_and_plan_shorts(
        video_info=video_info,
        num_shorts=1,
        profile_id="custom",
        channel_description=desc_b
    )
    short_b = shorts_plan_b[0]
    seo_b = format_shorts_seo_package(
        short_data=short_b,
        original_video_title=video_info["title"],
        profile=profile_obj_b
    )
    full_output_b = {
        "clip_index": short_b["clip_index"],
        "start_time": short_b["start_time"],
        "end_time": short_b["end_time"],
        "duration": short_b["duration"],
        "badge_text": short_b["badge_text"],
        "hook_headline": short_b["hook_headline"],
        "subtitle_teaser": short_b["subtitle_teaser"],
        "seo": seo_b
    }

    # ----------------------------------------------------
    # Verification & Assertions
    # ----------------------------------------------------
    # 1. Output (a) checks:
    # First hook line must carry sleep promise (fall asleep, drift off, bedtime)
    hook_a_lower = full_output_a["hook_headline"].lower()
    has_sleep_promise = any(p in hook_a_lower for p in ["fall asleep", "drift off", "bedtime"])
    assert has_sleep_promise, f"FAIL: Hook A does not carry sleep promise: {full_output_a['hook_headline']}"

    # Zero emoji anywhere in output a
    import re
    emoji_pattern = re.compile(r'[\U00010000-\U0010ffff\u2600-\u27bf\u2300-\u23ff]')
    full_text_a = json.dumps(full_output_a)
    assert not emoji_pattern.search(full_text_a), "FAIL: Output A contains emojis!"

    # Zero urgency phrases or exclamation marks
    urgency_terms = ["wait till the end", "watch till the end", "wait for it", "don't miss", "!", "urgent", "must watch"]
    for u in urgency_terms:
        assert u not in full_text_a.lower(), f"FAIL: Output A contains urgency term '{u}'"

    # Zero highlights/creator generic filler in Output A
    assert "highlights" not in full_text_a.lower(), "FAIL: Output A contains 'highlights'"
    assert "#creator" not in full_text_a.lower(), "FAIL: Output A contains '#creator'"
    assert "key moment from the episode" not in full_text_a.lower(), "FAIL: Output A contains 'Key Moment From the Episode'"
    assert "watch the highlights here" not in full_text_a.lower(), "FAIL: Output A contains 'Watch the highlights here'"

    # 2. Output (b) checks:
    full_text_b = json.dumps(full_output_b).lower()
    finance_terms = ["trading", "trade", "risk", "capital", "stocks", "market", "beginners"]
    assert any(ft in full_text_b for ft in finance_terms), "FAIL: Output B missing finance/trading terminology"
    assert "day trading" in full_output_b["badge_text"].lower() or "trading" in full_output_b["badge_text"].lower()
    assert "#daytrading" in [h.lower() for h in full_output_b["seo"]["hashtags"]]

    # Zero truncation in hashtags
    for h in full_output_a["seo"]["hashtags"] + full_output_b["seo"]["hashtags"]:
        assert not h.endswith("."), f"FAIL: Truncated hashtag {h}"
        assert not h.endswith("..."), f"FAIL: Truncated hashtag {h}"

    # Check non-resemblance
    assert full_output_a["hook_headline"] != full_output_b["hook_headline"]
    assert full_output_a["seo"]["title"] != full_output_b["seo"]["title"]
    assert full_output_a["seo"]["tags"] != full_output_b["seo"]["tags"]

    print("ALL ASSERTIONS PASSED SUCCESSFULLY!")
    print("\n" + "=" * 80)
    print("INTERPRETED PROFILE OBJECT (a) - Bedtime Stories")
    print("=" * 80)
    print(json.dumps(profile_obj_a, indent=2))

    print("\n" + "=" * 80)
    print("FULL GENERATED OUTPUT (a) - Bedtime Stories")
    print("=" * 80)
    print(json.dumps(full_output_a, indent=2))

    print("\n" + "=" * 80)
    print("INTERPRETED PROFILE OBJECT (b) - Day Trading Tips")
    print("=" * 80)
    print(json.dumps(profile_obj_b, indent=2))

    print("\n" + "=" * 80)
    print("FULL GENERATED OUTPUT (b) - Day Trading Tips")
    print("=" * 80)
    print(json.dumps(full_output_b, indent=2))

if __name__ == "__main__":
    run_acceptance_test()
