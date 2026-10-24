import os
import re
from typing import Dict, Any, List

# ==============================================================================
# PROFILES: ONE CLEARLY MARKED PROFILES BLOCK
# Channel Profiles defining goal, hook rules, tone, banned patterns, end card,
# badge text, seed tags, seed hashtags, and checklist items for each niche.
# ==============================================================================
PROFILES: Dict[str, Dict[str, Any]] = {
    "sleep_relaxation": {
        "id": "sleep_relaxation",
        "name": "Sleep & Relaxation",
        "goal": "Move the viewer to the full episode to listen while falling asleep",
        "hook_rules": (
            "First hook line must carry the sleep promise explicitly (fall asleep, drift off, bedtime). "
            "No urgency, no shock value, no loud questions."
        ),
        "tone": "Quiet, gentle, calming, and warm",
        "banned_patterns": [
            "!", "🔥", "🤯", "🛑", "⚡", "💡", "⏳", "❌", "😱", "😂",
            "wait till the end", "wait for it", "watch till the end",
            "don't miss", "subscribe", "smash like", "urgent", "must watch",
            "shocking", "insane", "crazy", "secret", "hurry", "quick",
            "highlights", "creator", "key moment"
        ],
        "end_card_style": "Quiet sign-off inviting the viewer to rest and listen to the full episode",
        "badge_text": "BEDTIME AUDIO • PART {part}",
        "seed_tags": [
            "sleep story", "fall asleep", "bedtime audio", "sleep relaxation",
            "sleep aid", "calm", "relaxing audio", "drift off", "bedtime story"
        ],
        "seed_hashtags": ["#sleep", "#fallasleep", "#bedtimestories", "#relaxation", "#shorts"],
        "hook_templates": [
            {"headline": "Fall asleep tonight with this gentle story", "teaser": "Close your eyes and breathe gently"},
            {"headline": "Drift off to sleep as the night settles", "teaser": "Listen softly as you rest"},
            {"headline": "Bedtime story to help you gently fall asleep", "teaser": "Find peace and comfort tonight"},
            {"headline": "Let your mind rest and drift off tonight", "teaser": "A soothing moment to unwind"}
        ],
        "title_pattern": "{clean_title} | Sleep Story for Bedtime (Part {part}) #shorts",
        "description_template": (
            "Let your mind unwind and drift off to sleep tonight.\n\n"
            "Listen to the full bedtime episode on the channel whenever you are ready to rest.\n\n"
            "Sleep well tonight.\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Ensure audio levels are smooth and normalized without sudden volume spikes.",
            "Do NOT use trending pop or high-tempo sounds; keep native ambient audio.",
            "Pin a gentle comment linking to the full bedtime episode for overnight listening.",
            "Choose a tranquil, low-contrast frame for the cover image."
        ],
        "pinned_comment": "Listen to the complete sleep story on the channel tonight whenever you are ready to drift off. Rest well.",
        "sound_recommendation": "Ambient soothing room sound or quiet nocturnal nature sounds.",
        "recommended_theme": "electric_blue",
        "default_overlay_style": "clean",
        "allows_emojis": False,
        "allows_exclamation": False
    },

    "finance_business": {
        "id": "finance_business",
        "name": "Finance & Business",
        "goal": "Educate viewers on financial strategies, market dynamics, and wealth creation to build professional authority",
        "hook_rules": (
            "Lead with numbers, return on investment, asymmetric risk, or counter-intuitive business principles. "
            "Professional yet direct."
        ),
        "tone": "Analytical, authoritative, pragmatic, and insightful",
        "banned_patterns": [
            "get rich quick", "free money", "1000x crypto", "to the moon",
            "guaranteed profits", "lmao", "bro", "insane prank", "highlights", "creator"
        ],
        "end_card_style": "Professional sign-off directing viewers to full strategic breakdown",
        "badge_text": "FINANCE BRIEF • PART {part}",
        "seed_tags": [
            "finance", "investing", "business strategy", "wealth building",
            "money management", "economics", "personal finance", "market analysis"
        ],
        "seed_hashtags": ["#finance", "#business", "#investing", "#money", "#shorts"],
        "hook_templates": [
            {"headline": "The Asset Allocation Rule Most Investors Overlook", "teaser": "What the balance sheet actually reveals"},
            {"headline": "How Capital Compounds Over Extended Cycles", "teaser": "The math behind sustainable returns"},
            {"headline": "The Real Risk Behind This Financial Move", "teaser": "How to protect your downside capital"},
            {"headline": "A Smarter Framework for Managing Cash Flow", "teaser": "Simple adjustments with compounding impact"}
        ],
        "title_pattern": "{clean_title}: Key Strategy (Part {part}) #shorts",
        "description_template": (
            "A breakdown of the core financial principles discussed in: {title}\n\n"
            "Understanding risk, allocation, and long-term execution is essential for sustainable growth. "
            "Explore the complete breakdown on our channel.\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Verify all financial figures and citations mentioned in the clip are accurate.",
            "Include standard educational disclaimer in the description where appropriate.",
            "Pin a comment directing viewers to the in-depth portfolio breakdown or full episode.",
            "Select a clear, data-driven or chart-focused thumbnail frame."
        ],
        "pinned_comment": "What is your perspective on this strategy? Share your thoughts below. Full analysis linked above.",
        "sound_recommendation": "Subtle, low-key background corporate lo-fi or no background music.",
        "recommended_theme": "electric_blue",
        "default_overlay_style": "clean",
        "allows_emojis": False,
        "allows_exclamation": True
    },

    "education_howto": {
        "id": "education_howto",
        "name": "Education & How-To",
        "goal": "Deliver a clear, actionable micro-lesson that solves a specific problem and guides the viewer to learn more",
        "hook_rules": "Focus on the skill, framework, or immediate takeaway. Clear, problem-oriented, no deceptive clickbait.",
        "tone": "Informative, approachable, encouraging, and structured",
        "banned_patterns": [
            "you won't believe", "mindblown", "shocking truth", "insane secret", "prank", "highlights", "creator"
        ],
        "end_card_style": "Next step call-to-action to try the method or watch full tutorial",
        "badge_text": "QUICK LESSON • PART {part}",
        "seed_tags": [
            "tutorial", "how to", "education", "tips and tricks", "learn",
            "step by step", "guide", "practical knowledge"
        ],
        "seed_hashtags": ["#howto", "#education", "#learn", "#tips", "#shorts"],
        "hook_templates": [
            {"headline": "How This Core Concept Actually Works", "teaser": "Here is the step-by-step breakdown"},
            {"headline": "The Most Common Mistake to Avoid Here", "teaser": "Try this simple adjustment instead"},
            {"headline": "A Clearer Way to Understand This Technique", "teaser": "Save this guide for your next project"},
            {"headline": "The Fundamental Principle Behind the Method", "teaser": "Why this single change makes the difference"}
        ],
        "title_pattern": "How To: {clean_title} (Part {part}) #shorts",
        "description_template": (
            "Here is a quick walkthrough from: {title}\n\n"
            "Apply this technique step-by-step. For the full comprehensive tutorial and resources, "
            "check out the complete video on our channel.\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Ensure key instructional points are legible on mobile screens.",
            "Pin a comment linking to referenced tools, code, or the full tutorial.",
            "Use high-contrast text styling for key takeaways.",
            "Add chapter or timestamp references if directing viewers to the full video."
        ],
        "pinned_comment": "Have questions on this technique? Drop them below and I will answer. Full tutorial on the channel.",
        "sound_recommendation": "Muted study beats or light acoustic rhythm.",
        "recommended_theme": "neon_yellow",
        "default_overlay_style": "clean",
        "allows_emojis": False,
        "allows_exclamation": True
    },

    "comedy_entertainment": {
        "id": "comedy_entertainment",
        "name": "Comedy & Entertainment",
        "goal": "Deliver immediate humor, relatable punchlines, or comedic twists that encourage sharing and rewatching",
        "hook_rules": "Set up the premise quickly or drop right into the comedic beat. Relatable situations and punchy timing.",
        "tone": "Humorous, witty, playful, and irreverent",
        "banned_patterns": [
            "boring", "academic analysis", "investing advice", "bedtime audio", "formal lecture", "highlights", "creator"
        ],
        "end_card_style": "Humorous punchline callback or funny reminder",
        "badge_text": "COMEDY CLIP • PART {part}",
        "seed_tags": [
            "comedy", "funny", "relatable", "humor", "jokes",
            "entertainment", "skit", "memes", "hilarious"
        ],
        "seed_hashtags": ["#comedy", "#funny", "#relatable", "#humor", "#shorts"],
        "hook_templates": [
            {"headline": "When This Happens Every Single Time 😂", "teaser": "Watch what happens next..."},
            {"headline": "The Most Relatable Situation Ever", "teaser": "Can anyone else relate to this?"},
            {"headline": "Nobody Prepared Me for This Outcome", "teaser": "It gets funnier every second"},
            {"headline": "I Did Not Expect That Twist 😂", "teaser": "Pure chaotic energy"}
        ],
        "title_pattern": "When {clean_title} Happens 😂 (Part {part}) #shorts",
        "description_template": (
            "You cannot make this up 😂\n\n"
            "Full hilarious episode from: {title} on the channel!\n\n"
            "Share this with someone who needs a laugh today.\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Time the cut to land precisely after the punchline for maximum rewatch loops.",
            "Add a comedic or trending audio sound bite if applicable.",
            "Pin a funny relatable comment to spur fan banter.",
            "Pick a funny reaction expression for the thumbnail frame."
        ],
        "pinned_comment": "Tell me you have been in this exact situation before 😂 Full video linked above!",
        "sound_recommendation": "Trending comedy sound bite or upbeat meme audio.",
        "recommended_theme": "fire_red",
        "default_overlay_style": "clean",
        "allows_emojis": True,
        "allows_exclamation": True
    },

    "high_energy_viral": {
        "id": "high_energy_viral",
        "name": "High-Energy Viral",
        "goal": "Maximize view count, retention percentage, and rapid social spread through intense curiosity gaps",
        "hook_rules": "Pattern interrupt within 1.5 seconds. Use bold urgency, contrasting statements, and high suspense.",
        "tone": "Intense, urgent, exciting, and fast-paced",
        "banned_patterns": ["slow", "monotone", "whispering", "dull academic definitions", "highlights", "creator"],
        "end_card_style": "Cliffhanger push to subscribe and watch next part",
        "badge_text": "⚡ SHORTS HIGHLIGHT • PART {part}",
        "seed_tags": [
            "shorts", "youtubeshorts", "viral", "trending",
            "must watch", "highlight", "epic", "insane"
        ],
        "seed_hashtags": ["#shorts", "#viral", "#trending", "#fyp"],
        "hook_templates": [
            {"headline": "WAIT TILL THE END! 🔥", "teaser": "Nobody saw this coming..."},
            {"headline": "THE #1 BIGGEST MISTAKE! 🛑", "teaser": "Are you doing this wrong?"},
            {"headline": "THIS CHANGED EVERYTHING 🤯", "teaser": "The secret most creators hide..."},
            {"headline": "YOU NEED TO TRY THIS! 💡", "teaser": "Instant game changer!"}
        ],
        "title_pattern": "{clean_title} (Part {part}) 🤯 #shorts",
        "description_template": (
            "Watch till the end for the reveal! 🔥\n\n"
            "From the full video: {title}\n\n"
            "👉 Subscribe for daily high-impact clips and insights!\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Add a trending background audio track from YouTube Shorts library at 5-10% volume.",
            "Pin the suggested engagement comment right after publishing.",
            "Select a high-energy frame as the thumbnail cover in the YouTube mobile app.",
            "Add related video link back to the full-length video for subscriber funneling."
        ],
        "pinned_comment": "💬 What do you think about this? Let me know below! 👇 (Subscribe for Part {next_part})",
        "sound_recommendation": "Trending high-energy electronic, hip-hop, or suspense riser.",
        "recommended_theme": "neon_yellow",
        "default_overlay_style": "banner",
        "allows_emojis": True,
        "allows_exclamation": True
    },

    "news_commentary": {
        "id": "news_commentary",
        "name": "News & Commentary",
        "goal": "Deliver timely updates, objective context, and thought-provoking perspective on current events",
        "hook_rules": "Lead with the development, key quote, or developing headline. Objective, crisp, and informative.",
        "tone": "Journalistic, measured, urgent yet grounded, and clear",
        "banned_patterns": ["fake news", "clickbait jokes", "bedtime story", "meme sound effects", "highlights", "creator"],
        "end_card_style": "Invitation to join discussion in comments and follow for ongoing updates",
        "badge_text": "NEWS UPDATE • PART {part}",
        "seed_tags": [
            "news", "current events", "commentary", "analysis",
            "breaking", "update", "politics", "world news", "report"
        ],
        "seed_hashtags": ["#news", "#commentary", "#update", "#currentaffairs", "#shorts"],
        "hook_templates": [
            {"headline": "What This New Decision Actually Means", "teaser": "Here are the confirmed details"},
            {"headline": "The Story Behind Today's Headlines", "teaser": "Why this development matters now"},
            {"headline": "Key Facts You Need to Know on This", "teaser": "Breaking down what officials stated"},
            {"headline": "Behind the Scenes of the Announcement", "teaser": "The immediate reaction and context"}
        ],
        "title_pattern": "Update: {clean_title} (Part {part}) #shorts",
        "description_template": (
            "A breakdown of the developing news story from: {title}\n\n"
            "Key context, statements, and timeline analysis. What are your thoughts on this development? "
            "Join the discussion below.\n\n"
            "{hashtags}"
        ),
        "checklist": [
            "Confirm date and factual accuracy before publishing timely commentary.",
            "Pin a comment inviting civil debate and viewer perspectives on the news.",
            "Ensure lower-third news strap text is clearly legible without obstruction.",
            "Link to verified sources or the full investigative piece in description."
        ],
        "pinned_comment": "What is your reaction to this latest development? Keep the discussion civil below.",
        "sound_recommendation": "Neutral broadcast news sting or subtle rhythmic documentary bed.",
        "recommended_theme": "fire_red",
        "default_overlay_style": "clean",
        "allows_emojis": False,
        "allows_exclamation": False
    },

    "custom": {
        "id": "custom",
        "name": "Custom Profile",
        "goal": "Custom creator goal",
        "hook_rules": "Derived from user channel description",
        "tone": "User specified tone",
        "banned_patterns": ["highlights", "creator"],
        "end_card_style": "Custom channel sign-off",
        "badge_text": "EPISODE BRIEF • PART {part}",
        "seed_tags": ["shorts", "spotlight"],
        "seed_hashtags": ["#shorts"],
        "hook_templates": [
            {"headline": "Core Insight from the Episode", "teaser": "The key principle explained simply"}
        ],
        "title_pattern": "{clean_title} (Part {part}) #shorts",
        "description_template": "From: {title}\n\nExplore the full episode on the channel.\n\n{hashtags}",
        "checklist": [
            "Review clip alignment with your unique audience expectations.",
            "Pin a community engagement question in comments."
        ],
        "pinned_comment": "What do you think of this moment? Let me know below!",
        "sound_recommendation": "Ambient audio matching channel style.",
        "recommended_theme": "neon_yellow",
        "default_overlay_style": "clean",
        "allows_emojis": True,
        "allows_exclamation": True
    }
}


def interpret_custom_channel_profile(description: str) -> Dict[str, Any]:
    """
    Interprets a free-form custom channel description into a complete, structured
    channel profile object conditioning all downstream generation.
    Bans generic filler: 'Key Moment From the Episode', 'Watch the highlights here', 'creator', 'highlights'.
    """
    text = (description or "").strip().lower()
    
    # 1. Check for Sleep / Bedtime / Calming intent
    if any(k in text for k in ["sleep", "bedtime", "boring", "relax", "calm", "insomnia", "soothing", "drift off", "whisper", "peaceful"]):
        return {
            "id": "custom",
            "name": "Custom: Sleep & Bedtime Audio",
            "interpreted_from": description,
            "goal": "Guide listeners into restful sleep with calm, soothing bedtime audio",
            "hook_rules": (
                "First hook line must carry the sleep promise explicitly (fall asleep, drift off, bedtime). "
                "No urgency, no loud questions, no cliffhangers."
            ),
            "tone": "Quiet, gentle, calming, and soothing",
            "banned_patterns": [
                "!", "🔥", "🤯", "🛑", "⚡", "💡", "⏳", "❌", "😱", "😂",
                "wait till the end", "wait for it", "watch till the end",
                "don't miss", "subscribe", "smash like", "urgent", "must watch",
                "shocking", "insane", "crazy", "secret", "hurry", "quick",
                "highlights", "creator", "key moment"
            ],
            "end_card_style": "Peaceful sign-off wishing the viewer restful sleep and directing them to full episode",
            "badge_text": "BEDTIME STORY • PART {part}",
            "seed_tags": [
                "bedtime stories", "fall asleep", "sleep story", "boring stories",
                "sleep relaxation", "sleep aid", "calm audio", "drift off"
            ],
            "seed_hashtags": ["#bedtimestories", "#fallasleep", "#sleepstory", "#sleep", "#shorts"],
            "hook_templates": [
                {"headline": "Fall asleep tonight with this gentle story", "teaser": "Close your eyes and breathe softly"},
                {"headline": "Drift off to sleep as the night settles", "teaser": "Listen quietly as you unwind"},
                {"headline": "Bedtime story to help you gently fall asleep", "teaser": "Rest your mind and find comfort tonight"}
            ],
            "title_pattern": "{clean_title} | Bedtime Story to Fall Asleep (Part {part}) #shorts",
            "description_template": (
                "Let your mind unwind and fall asleep to tonight's bedtime story.\n\n"
                "Listen to the full episode on the channel whenever you are ready to rest.\n\n"
                "Sleep well tonight.\n\n"
                "{hashtags}"
            ),
            "checklist": [
                "Normalize audio so volume remains quiet and steady with no sudden peaks.",
                "Do NOT use upbeat pop or trending audio; keep native calm ambient sound.",
                "Pin a quiet comment directing listeners to the full overnight episode.",
                "Select a soft, low-contrast nighttime frame for the cover."
            ],
            "pinned_comment": "Listen to the complete sleep story on the channel tonight whenever you are ready to drift off. Rest well.",
            "sound_recommendation": "Soft ambient room sound or nocturnal nature ambience.",
            "recommended_theme": "electric_blue",
            "default_overlay_style": "clean",
            "allows_emojis": False,
            "allows_exclamation": False
        }

    # 2. Check for Day Trading / Finance / Investing intent
    if any(k in text for k in ["trading", "day trade", "day trading", "stocks", "crypto", "forex", "investing", "market", "finance", "options", "shares"]):
        return {
            "id": "custom",
            "name": "Custom: Day Trading & Market Tactics",
            "interpreted_from": description,
            "goal": "Deliver high-impact, actionable day trading tactics and risk management rules for beginner traders",
            "hook_rules": (
                "Lead with trade setups, risk-reward ratios, stop loss discipline, or entry confirmation. "
                "Direct, high-energy, and analytical."
            ),
            "tone": "High-energy, tactical, focused, and disciplined",
            "banned_patterns": [
                "get rich quick", "free money", "1000x crypto", "guaranteed profits",
                "to the moon", "highlights", "creator", "key moment"
            ],
            "end_card_style": "Direct viewers to full chart breakdown with standard trading risk disclaimer",
            "badge_text": "DAY TRADING • PART {part}",
            "seed_tags": [
                "day trading", "trading tips", "beginners", "stock market",
                "technical analysis", "risk management", "price action", "chart setups"
            ],
            "seed_hashtags": ["#daytrading", "#tradingtips", "#beginnertrader", "#stocks", "#shorts"],
            "hook_templates": [
                {"headline": "The Day Trading Rule Every Beginner Needs", "teaser": "How to protect your capital on every trade"},
                {"headline": "How Top Day Traders Manage Risk First", "teaser": "The stop loss setup that saves your account"},
                {"headline": "Never Enter a Day Trade Without This Setup", "teaser": "Watch for this chart confirmation before executing"}
            ],
            "title_pattern": "{clean_title}: Day Trading Setup for Beginners (Part {part}) #shorts",
            "description_template": (
                "Essential day trading breakdown from: {title}\n\n"
                "Strict risk management and disciplined execution are the foundation of consistent trading. "
                "Check the full breakdown on the channel.\n\n"
                "DISCLAIMER: Educational content only, not financial advice.\n\n"
                "{hashtags}"
            ),
            "checklist": [
                "Verify all chart levels, tickers, and risk-reward ratios shown are clear.",
                "Include mandatory educational disclaimer in the description.",
                "Pin a comment prompting traders to share their strategy or entry rules.",
                "Choose a high-contrast chart or trade execution thumbnail frame."
            ],
            "pinned_comment": "What indicator or setup do you rely on most when trading? Drop it below! Full chart review linked above.",
            "sound_recommendation": "Focused, rhythmic electronic or upbeat lo-fi beat.",
            "recommended_theme": "neon_yellow",
            "default_overlay_style": "clean",
            "allows_emojis": True,
            "allows_exclamation": True
        }

    # 3. Dynamic Fallback for arbitrary custom niches (extracts meaningful keywords)
    words = [w for w in re.sub(r'[^a-zA-Z0-9\s]', '', text).split() if len(w) > 3 and w not in ["this", "that", "with", "from", "your", "have", "about"]]
    primary_topic = words[0].capitalize() if words else "Expert"
    secondary_topic = words[1].capitalize() if len(words) > 1 else "Insights"
    
    tag1 = f"{primary_topic.lower()}"
    tag2 = f"{primary_topic.lower()} tips"
    tag3 = f"{secondary_topic.lower()}"
    
    hash1 = f"#{primary_topic}"
    hash2 = f"#{primary_topic}{secondary_topic}"
    
    return {
        "id": "custom",
        "name": f"Custom: {primary_topic} Focus",
        "interpreted_from": description,
        "goal": f"Deliver clear, high-value {primary_topic.lower()} takeaways that motivate viewers to explore the full video",
        "hook_rules": f"Lead directly with a core {primary_topic.lower()} insight or practical lesson. No fluff.",
        "tone": "Engaging, authoritative, and direct",
        "banned_patterns": ["highlights", "creator", "key moment", "generic filler"],
        "end_card_style": f"Call to action to watch the full {primary_topic.lower()} breakdown on channel",
        "badge_text": f"{primary_topic.upper()} • PART {{part}}",
        "seed_tags": [tag1, tag2, tag3, "education", "tips", "strategy"],
        "seed_hashtags": ["#shorts", hash1, hash2],
        "hook_templates": [
            {"headline": f"The Core {primary_topic} Rule You Need", "teaser": f"How to master this {primary_topic.lower()} principle"},
            {"headline": f"Why Most People Get {primary_topic} Wrong", "teaser": f"The single adjustment that changes results"}
        ],
        "title_pattern": f"{{clean_title}}: {primary_topic} Guide (Part {{part}}) #shorts",
        "description_template": (
            f"Key {primary_topic.lower()} breakdown from: {{title}}\n\n"
            f"Apply this principle directly to your work. Watch the complete episode on our channel.\n\n"
            f"{{hashtags}}"
        ),
        "checklist": [
            f"Ensure the core {primary_topic.lower()} takeaway is clearly legible in the first 3 seconds.",
            "Pin a comment inviting audience discussion on this topic.",
            "Verify all terminology is accurate to your niche.",
            "Add link to the full video in comments or description."
        ],
        "pinned_comment": f"What is your biggest question about {primary_topic.lower()}? Let me know below!",
        "sound_recommendation": f"Subtle background audio fitting {primary_topic.lower()} style.",
        "recommended_theme": "neon_yellow",
        "default_overlay_style": "clean",
        "allows_emojis": True,
        "allows_exclamation": True
    }


def match_profile_from_description(description: str) -> str:
    """
    Examines a user's channel description and selects the closest matching profile.
    """
    text = (description or "").lower()
    
    if any(k in text for k in ["sleep", "bedtime", "relax", "calm", "meditation", "soothing", "whisper", "asmr", "insomnia", "peaceful", "drift off"]):
        return "sleep_relaxation"
        
    if any(k in text for k in ["finance", "money", "invest", "stock", "crypto", "business", "wealth", "real estate", "economic", "market", "capital", "entrepreneur", "trading"]):
        return "finance_business"
        
    if any(k in text for k in ["learn", "teach", "education", "tutorial", "how to", "howto", "coding", "course", "lesson", "guide", "diy", "science", "tips"]):
        return "education_howto"
        
    if any(k in text for k in ["comedy", "funny", "humor", "joke", "laugh", "meme", "parody", "hilarious", "skit", "entertainment", "satire"]):
        return "comedy_entertainment"
        
    if any(k in text for k in ["news", "politics", "commentary", "current events", "journalism", "breaking", "analysis", "report", "opinion"]):
        return "news_commentary"
        
    if any(k in text for k in ["viral", "mrbeast", "challenge", "crazy", "hype", "fast paced", "views", "algorithm", "intense"]):
        return "high_energy_viral"
        
    return "high_energy_viral"


def get_profile(profile_id: str, custom_description: str = None) -> Dict[str, Any]:
    """
    Retrieves the profile configuration. If 'custom' is selected or custom_description is provided,
    interprets the custom description into a full profile object conditioning all generation.
    """
    if profile_id == "custom" and custom_description:
        return interpret_custom_channel_profile(custom_description)
        
    if profile_id in PROFILES:
        return PROFILES[profile_id]
        
    if custom_description:
        return interpret_custom_channel_profile(custom_description)
        
    return PROFILES["high_energy_viral"]


def clean_hashtag_from_text(text: str, max_words: int = 3) -> str:
    """
    UNIVERSAL BUG FIX: Generates clean PascalCase hashtag without EVER truncating a word mid-word.
    Ex: 'The Lucky Horseshoe' -> '#TheLuckyHorseshoe'
    """
    if not text:
        return ""
    cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', text).strip()
    words = cleaned.split()
    if not words:
        return ""
    
    selected = [w.capitalize() for w in words[:max_words] if w]
    if not selected:
        return ""
    return "#" + "".join(selected)


def sanitize_text_for_profile(text: str, profile: Dict[str, Any]) -> str:
    """
    Enforces profile-specific rules:
    - Removes emojis if not allowed
    - Removes exclamation marks if not allowed
    - Replaces banned words/phrases
    - Cleans horizontal whitespace while preserving paragraph line breaks
    """
    if not text:
        return ""
        
    out = text
    
    # 1. Emoji removal if forbidden
    if not profile.get("allows_emojis", True):
        emoji_pattern = re.compile(
            "["
            "\U00010000-\U0010ffff"
            "\u2600-\u27bf"
            "\u2300-\u23ff"
            "\u2b50-\u2b55"
            "\u200d"
            "]+",
            flags=re.UNICODE
        )
        out = emoji_pattern.sub("", out)

    # 2. Exclamation mark removal if forbidden
    if not profile.get("allows_exclamation", True):
        out = out.replace("!", ".")
        out = re.sub(r'\.{2,}', '.', out)

    # 3. Banned phrase scrub
    for banned in profile.get("banned_patterns", []):
        if banned in ["!", "🔥", "🤯", "🛑", "⚡", "💡", "⏳", "❌", "😱", "😂"]:
            out = out.replace(banned, "")
        else:
            pattern = re.compile(r'\b' + re.escape(banned) + r'\b', re.IGNORECASE)
            out = pattern.sub("", out)

    # Clean horizontal whitespace while preserving line breaks
    lines = [re.sub(r'[^\S\r\n]+', ' ', line).strip() for line in out.splitlines()]
    out = "\n".join(lines).strip()
    return out


def evaluate_profile_fit(short_data: Dict[str, Any], profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    HONEST PROFILE FIT EVALUATION:
    Computes score as the strict percentage of active profile rules passed (e.g. 5/5 = 100%, 4/5 = 80%).
    Explicitly checks each rule and reports passed & failed rule items next to the score.
    """
    hook = short_data.get("hook_headline", "")
    title = short_data.get("title", "")
    desc = short_data.get("description", "")
    tags = short_data.get("tags", "")
    hashtags = short_data.get("hashtags", [])
    
    combined_text = f"{hook} {title} {desc} {tags} {' '.join(hashtags)}"
    combined_lower = combined_text.lower()
    
    rules = []
    
    # Rule 1: Hook Objective & Goal Adherence
    rule1_passed = True
    rule1_detail = "Hook aligns with channel profile goal."
    pid = profile.get("id", "")
    pname = profile.get("name", "").lower()
    
    if "sleep" in pname or pid == "sleep_relaxation":
        # Must carry explicit sleep promise
        if any(p in hook.lower() for p in ["fall asleep", "drift off", "bedtime", "sleep"]):
            rule1_passed = True
            rule1_detail = "Hook carries an explicit sleep promise ('fall asleep' / 'drift off')."
        else:
            rule1_passed = False
            rule1_detail = "Hook is missing an explicit sleep promise ('fall asleep', 'drift off', or 'bedtime')."
    elif "trading" in pname or "finance" in pname or pid == "finance_business":
        if any(f in combined_lower for f in ["trading", "trade", "risk", "capital", "invest", "stock", "setup", "allocation", "market"]):
            rule1_passed = True
            rule1_detail = "Hook and copy lead with actionable finance/trading concept."
        else:
            rule1_passed = False
            rule1_detail = "Hook is missing finance/trading core concepts (risk, capital, trade, allocation)."
    else:
        # General hook length & punchiness
        w_count = len(hook.split())
        if 2 <= w_count <= 10:
            rule1_passed = True
            rule1_detail = f"Hook length is optimal ({w_count} words)."
        else:
            rule1_passed = False
            rule1_detail = f"Hook length is non-optimal ({w_count} words)."
            
    rules.append({
        "name": "Hook Objective Adherence",
        "passed": rule1_passed,
        "detail": rule1_detail
    })
    
    # Rule 2: Zero Banned Patterns
    rule2_passed = True
    violated_banned = []
    for b in profile.get("banned_patterns", []):
        if b in ["!", "🔥", "🤯", "🛑", "⚡", "💡", "⏳", "❌", "😱", "😂"]:
            if b in combined_text:
                violated_banned.append(b)
        else:
            if re.search(r'\b' + re.escape(b) + r'\b', combined_lower):
                violated_banned.append(b)
                
    if violated_banned:
        rule2_passed = False
        rule2_detail = f"Contains banned patterns: {', '.join(violated_banned[:3])}"
    else:
        rule2_passed = True
        rule2_detail = "Zero banned words or forbidden urgency phrases found."
        
    rules.append({
        "name": "Banned Pattern Enforcement",
        "passed": rule2_passed,
        "detail": rule2_detail
    })
    
    # Rule 3: Punctuation & Emoji Constraints
    rule3_passed = True
    emoji_pattern = re.compile(r'[\U00010000-\U0010ffff\u2600-\u27bf\u2300-\u23ff]')
    has_emoji = bool(emoji_pattern.search(hook) or emoji_pattern.search(title))
    has_exclamation = ("!" in hook or "!" in title)
    
    if not profile.get("allows_emojis", True) and has_emoji:
        rule3_passed = False
        rule3_detail = "Emojis detected in title or hook (forbidden for this profile)."
    elif not profile.get("allows_exclamation", True) and has_exclamation:
        rule3_passed = False
        rule3_detail = "Exclamation mark detected (forbidden for quiet/measured tone)."
    else:
        rule3_passed = True
        rule3_detail = "Punctuation and formatting strictly match profile tone constraints."
        
    rules.append({
        "name": "Tone & Punctuation Guardrails",
        "passed": rule3_passed,
        "detail": rule3_detail
    })
    
    # Rule 4: Tag & Hashtag Quality (No Generic Filler / No Truncation)
    rule4_passed = True
    truncated_tags = [h for h in hashtags if h.endswith(".")]
    filler_tags = [h for h in hashtags if h.lower() in ["#creator", "#highlights", "#keymoment"]]
    
    if truncated_tags:
        rule4_passed = False
        rule4_detail = f"Truncated hashtag detected: {truncated_tags[0]}"
    elif filler_tags:
        rule4_passed = False
        rule4_detail = f"Generic filler hashtag detected: {filler_tags[0]}"
    elif len(hashtags) < 2:
        rule4_passed = False
        rule4_detail = "Fewer than 2 hashtags provided."
    else:
        rule4_passed = True
        rule4_detail = f"Clean, untruncated hashtags with zero generic filler ({len(hashtags)} tags)."
        
    rules.append({
        "name": "Hashtag & Tag Quality",
        "passed": rule4_passed,
        "detail": rule4_detail
    })
    
    # Rule 5: YouTube Shorts Format & Length Compliance
    rule5_passed = True
    if len(title) > 80:
        rule5_passed = False
        rule5_detail = f"Title too long ({len(title)} chars, max 80)."
    elif "#shorts" not in title.lower():
        rule5_passed = False
        rule5_detail = "Title missing #shorts identifier."
    elif len(desc) < 25:
        rule5_passed = False
        rule5_detail = "Description too short."
    else:
        rule5_passed = True
        rule5_detail = f"Title ({len(title)} chars) and description perfectly formatted for YouTube Shorts."
        
    rules.append({
        "name": "Shorts Format Compliance",
        "passed": rule5_passed,
        "detail": rule5_detail
    })
    
    # Calculate Honest Score
    passed_count = sum(1 for r in rules if r["passed"])
    total_count = len(rules)
    honest_score = int(round((passed_count / total_count) * 100))
    
    failed_items = [f"{r['name']} ({r['detail']})" for r in rules if not r["passed"]]
    passed_items = [r["name"] for r in rules if r["passed"]]
    
    if failed_items:
        summary_reasoning = f"Passed {passed_count}/{total_count} profile rules ({honest_score}% compliance). Issues: {'; '.join(failed_items)}"
    else:
        summary_reasoning = f"Passed {passed_count}/{total_count} profile rules (100% full rule compliance with {profile['name']})."
        
    return {
        "score": honest_score,
        "passed_count": passed_count,
        "total_count": total_count,
        "failed_rules": failed_items,
        "passed_rules": passed_items,
        "reasoning": summary_reasoning,
        "rule_checks": rules
    }
