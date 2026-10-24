from typing import Dict, Any, List
from services.profiles import evaluate_profile_fit

def format_shorts_seo_package(
    short_data: Dict[str, Any],
    original_video_title: str,
    profile: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Enriches each short with channel-profile specific SEO fields,
    an HONEST Profile Fit rating computed as the strict percentage of active
    profile rules passed, and lists any rule that failed next to the score.
    """
    title = short_data.get("title", "")
    description = short_data.get("description", "")
    tags = short_data.get("tags", "")
    hashtags = short_data.get("hashtags", [])
    
    # Evaluate Profile Fit honestly against active profile rules
    eval_result = evaluate_profile_fit(short_data, profile)
    profile_fit_score = eval_result["score"]
    profile_fit_reasoning = eval_result["reasoning"]
    failed_rules = eval_result["failed_rules"]
    passed_rules = eval_result["passed_rules"]
    rule_checks = eval_result["rule_checks"]

    # Checklist strictly from the active profile
    posting_checklist = list(profile.get("checklist", [
        "Review clip for smooth pacing and clear audio levels.",
        "Add related video link back to the full-length video for subscriber funneling."
    ]))
    
    pinned_comment = profile.get(
        "pinned_comment",
        "What do you think about this? Share your thoughts below."
    )
    
    sound_rec = short_data.get(
        "sound_recommendation",
        profile.get("sound_recommendation", "Channel-appropriate audio.")
    )

    return {
        "title": title,
        "description": description,
        "tags": tags,
        "hashtags": hashtags,
        "profile_fit_score": profile_fit_score,
        "profile_fit_reasoning": profile_fit_reasoning,
        "failed_rules": failed_rules,
        "passed_rules": passed_rules,
        "rule_checks": rule_checks,
        "profile_name": profile.get("name", "Channel Profile"),
        "profile_goal": profile.get("goal", ""),
        "sound_recommendation": sound_rec,
        "pinned_comment_suggestion": pinned_comment,
        "posting_checklist": posting_checklist
    }
