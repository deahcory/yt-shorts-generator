import sys
import os
import json
import re

# Set UTF-8 encoding for standard output
sys.stdout.reconfigure(encoding='utf-8')

from services.profiles import PROFILES, get_profile, match_profile_from_description
from services.analyzer import plan_shorts_heuristic
from services.metadata_optimizer import format_shorts_seo_package

sample_video = {
    "title": "The Lucky Horseshoe And Wealth Creation Strategies",
    "description": "An in-depth exploration of the history of the lucky horseshoe and principles of modern wealth accumulation and focus.",
    "duration": 300,
    "uploader": "Test Channel"
}

print("=" * 70)
print("RUNNING ACCEPTANCE TEST: SLEEP & RELAXATION VS FINANCE & BUSINESS")
print("=" * 70)

# --- 1. SLEEP & RELAXATION ---
sleep_profile = get_profile("sleep_relaxation")
sleep_shorts = plan_shorts_heuristic(sample_video, num_shorts=1, profile=sleep_profile)
sleep_seo = format_shorts_seo_package(sleep_shorts[0], sample_video["title"], sleep_profile)

# Acceptance checks for Sleep & Relaxation
first_hook = sleep_shorts[0]["hook_headline"]
has_sleep_promise = any(p in first_hook.lower() for p in ["fall asleep", "drift off", "bedtime"])
assert has_sleep_promise, f"FAIL: First hook '{first_hook}' does not contain explicit sleep promise!"

# Emoji check
emoji_pattern = re.compile(r'[\U00010000-\U0010ffff\u2600-\u27bf\u2300-\u23ff]')
assert not emoji_pattern.search(first_hook), f"FAIL: Emoji found in sleep hook: {first_hook}"
assert not emoji_pattern.search(sleep_seo["title"]), f"FAIL: Emoji found in sleep title: {sleep_seo['title']}"
assert not emoji_pattern.search(sleep_seo["description"]), f"FAIL: Emoji found in sleep description"

# Exclamation check
assert "!" not in first_hook, f"FAIL: Exclamation mark found in sleep hook: {first_hook}"
assert "!" not in sleep_seo["title"], f"FAIL: Exclamation mark found in sleep title: {sleep_seo['title']}"
assert "!" not in sleep_seo["description"], f"FAIL: Exclamation mark found in sleep description"

# Urgency phrase check
for banned in sleep_profile["banned_patterns"]:
    assert banned.lower() not in first_hook.lower(), f"FAIL: Banned urgency phrase '{banned}' in hook!"
    assert banned.lower() not in sleep_seo["title"].lower(), f"FAIL: Banned urgency phrase '{banned}' in title!"
    assert banned.lower() not in sleep_seo["description"].lower(), f"FAIL: Banned urgency phrase '{banned}' in desc!"

# Hashtag truncation check
for h in sleep_seo["hashtags"]:
    assert not h.endswith("."), f"FAIL: Truncated hashtag found: {h}"
    assert "Horshesh" not in h, f"FAIL: Truncated word found: {h}"

print("[PASS] Sleep & Relaxation output passed all strict acceptance gates!")

# --- 2. FINANCE & BUSINESS ---
finance_profile = get_profile("finance_business")
finance_shorts = plan_shorts_heuristic(sample_video, num_shorts=1, profile=finance_profile)
finance_seo = format_shorts_seo_package(finance_shorts[0], sample_video["title"], finance_profile)

# Acceptance checks for Finance & Business
finance_hook = finance_shorts[0]["hook_headline"]
finance_tags = finance_seo["tags"].lower()
assert any(f in finance_tags for f in ["finance", "investing", "business strategy"]), "FAIL: Finance tags missing!"

for h in finance_seo["hashtags"]:
    assert not h.endswith("."), f"FAIL: Truncated hashtag found: {h}"
    assert "Horshesh" not in h, f"FAIL: Truncated word found: {h}"

print("[PASS] Finance & Business output passed all strict acceptance gates!")

output_summary = {
    "source_video": sample_video["title"],
    "sleep_relaxation_output": {
        "badge_text": sleep_shorts[0]["badge_text"],
        "hook_headline": sleep_shorts[0]["hook_headline"],
        "subtitle_teaser": sleep_shorts[0]["subtitle_teaser"],
        "title": sleep_seo["title"],
        "description": sleep_seo["description"],
        "tags": sleep_seo["tags"],
        "hashtags": sleep_seo["hashtags"],
        "profile_fit_score": sleep_seo["profile_fit_score"],
        "profile_fit_reasoning": sleep_seo["profile_fit_reasoning"],
        "posting_checklist": sleep_seo["posting_checklist"],
        "pinned_comment": sleep_seo["pinned_comment_suggestion"]
    },
    "finance_business_output": {
        "badge_text": finance_shorts[0]["badge_text"],
        "hook_headline": finance_shorts[0]["hook_headline"],
        "subtitle_teaser": finance_shorts[0]["subtitle_teaser"],
        "title": finance_seo["title"],
        "description": finance_seo["description"],
        "tags": finance_seo["tags"],
        "hashtags": finance_seo["hashtags"],
        "profile_fit_score": finance_seo["profile_fit_score"],
        "profile_fit_reasoning": finance_seo["profile_fit_reasoning"],
        "posting_checklist": finance_seo["posting_checklist"],
        "pinned_comment": finance_seo["pinned_comment_suggestion"]
    }
}

output_path = os.path.join(os.path.dirname(__file__), "acceptance_output.json")
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(output_summary, f, indent=2, ensure_ascii=False)

print("\n>>> ALL ACCEPTANCE TESTS PASSED SUCCESSFULLY! EXIT CODE 0 <<<")
sys.exit(0)
