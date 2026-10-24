import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import get_system_font, OUTPUT_DIR, get_ffmpeg_binary, get_ffprobe_binary

# Safe zone constants (Canvas 1080x1920)
# YouTube Shorts UI reserves the bottom 22% and the right-side ~140px on mobile screens
CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1920
SAFE_X_MIN = 140
SAFE_X_MAX = 940  # Symmetrical 140px margin, protecting the right-side button rail
SAFE_WIDTH = SAFE_X_MAX - SAFE_X_MIN  # 800px max width
SAFE_BOTTOM_LIMIT = int(CANVAS_HEIGHT * 0.78)  # 1497px: bottom 22% starts here

def wrap_text_to_max_lines(text: str, font: ImageFont.ImageFont, max_width: int, max_lines: int = 2) -> list:
    """Wraps text into at most max_lines within max_width without word breaks."""
    words = text.strip().split()
    if not words:
        return []
    
    # Check if single line fits
    single_line = " ".join(words)
    dummy_img = Image.new("RGBA", (1, 1))
    dummy_draw = ImageDraw.Draw(dummy_img)
    bbox = dummy_draw.textbbox((0, 0), single_line, font=font)
    if (bbox[2] - bbox[0]) <= max_width:
        return [single_line]
        
    # Split into 2 balanced lines
    best_mid = len(words) // 2
    # Fine-tune split point for visual balance
    line1 = " ".join(words[:best_mid])
    line2 = " ".join(words[best_mid:])
    
    bbox1 = dummy_draw.textbbox((0, 0), line1, font=font)
    bbox2 = dummy_draw.textbbox((0, 0), line2, font=font)
    
    # If still too wide, try 3-line collapse to 2
    if (bbox1[2] - bbox1[0]) > max_width or (bbox2[2] - bbox2[0]) > max_width:
        # Greedily pack line 1 up to max_width
        l1_words = []
        l2_words = list(words)
        while l2_words:
            test_line = " ".join(l1_words + [l2_words[0]])
            b = dummy_draw.textbbox((0, 0), test_line, font=font)
            if (b[2] - b[0]) <= max_width or not l1_words:
                l1_words.append(l2_words.pop(0))
            else:
                break
        line1 = " ".join(l1_words)
        line2 = " ".join(l2_words)
        
    return [line1, line2] if line2 else [line1]

def create_graphic_overlay(
    output_png_path: str,
    hook_headline: str,
    subtitle_teaser: str,
    part_number: int = 1,
    theme: str = "neon_yellow",
    badge_text: str = None,
    overlay_style: str = "clean",        # "clean" | "banner" | "minimal"
    hook_position: str = "upper_third",  # "top" | "upper_third" | "center"
    show_eyebrow: bool = True,
    show_lower_third: bool = True,
    font_size_scale: float = 1.0,        # 0.8 to 1.2
    outline_strength: int = 3            # 1 to 5
):
    """
    Creates a 1080x1920 RGBA transparent overlay image strictly conforming to:
    - Style presets: 'clean' (no box, bold sans-serif with soft dark outline & shadow),
                     'banner' (boxed container),
                     'minimal' (clean smaller hook only, no lower-third pill).
    - Hard Safe Zones:
      * Bottom 22% (y >= 1498) is strictly empty. Lower-third sits strictly above at y <= 1470.
      * Right-side button rail (x >= 940) is strictly protected.
    - Upper-third positioning keeps text strictly in the upper letterbox (y=420-540),
      never overlapping the 16:9 video focal content (doorway / horseshoe at y=656-1264).
    """
    img = Image.new("RGBA", (CANVAS_WIDTH, CANVAS_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Normalize parameters
    font_size_scale = max(0.8, min(1.2, float(font_size_scale or 1.0)))
    outline_strength = max(1, min(5, int(outline_strength or 3)))
    style = (overlay_style or "clean").lower()
    pos = (hook_position or "upper_third").lower()

    # Minimal style enforces: smaller size, hook only, no lower third
    if style == "minimal":
        hook_font_pt = int(40 * font_size_scale)
        eye_font_pt = int(22 * font_size_scale)
        sub_font_pt = int(28 * font_size_scale)
        effective_show_lower_third = False
    elif style == "clean":
        hook_font_pt = int(50 * font_size_scale)
        eye_font_pt = int(24 * font_size_scale)
        sub_font_pt = int(32 * font_size_scale)
        effective_show_lower_third = show_lower_third
    else: # banner
        hook_font_pt = int(48 * font_size_scale)
        eye_font_pt = int(24 * font_size_scale)
        sub_font_pt = int(32 * font_size_scale)
        effective_show_lower_third = show_lower_third

    font_hook = get_system_font(hook_font_pt, bold=True)
    font_badge = get_system_font(eye_font_pt, bold=True)
    font_sub = get_system_font(sub_font_pt, bold=False)

    # Outline & Shadow configuration
    stroke_w = outline_strength
    shadow_offset = max(2, outline_strength)
    shadow_alpha = min(220, 140 + outline_strength * 18)

    # Theme accent colors
    if theme == "fire_red":
        accent_color = (255, 45, 85, 255)
    elif theme == "electric_blue":
        accent_color = (0, 180, 255, 255)
    else: # neon_yellow
        accent_color = (255, 220, 0, 255)

    # Calculate Vertical Coordinates based on position dropdown
    # Note: 16:9 video content in blurred mirror occupies y=656 to y=1264
    if pos == "top":
        eyebrow_y = 160
        hook_y_center = 240 if show_eyebrow else 210
    elif pos == "center":
        eyebrow_y = 860
        hook_y_center = 940 if show_eyebrow else 910
    else: # "upper_third" (DEFAULT): perfectly situated above the 16:9 video frame
        eyebrow_y = 405
        hook_y_center = 485 if show_eyebrow else 460

    center_x = 540

    # 1. EYEBROW LABEL ("BEDTIME AUDIO • PART 1")
    final_badge_text = badge_text if badge_text else f"PART {part_number}"
    if show_eyebrow and final_badge_text:
        if style == "banner":
            # Boxed pill for banner style
            draw.rounded_rectangle(
                [(340, eyebrow_y - 20), (740, eyebrow_y + 20)],
                radius=14, fill=(18, 20, 26, 230),
                outline=(255, 255, 255, 120), width=2
            )
            draw.text((center_x, eyebrow_y), final_badge_text, fill=(255, 255, 255, 240), font=font_badge, anchor="mm")
        else:
            # Clean & Minimal: Text directly on video with soft dark outline & drop shadow (NO BOX)
            draw.text(
                (center_x + 2, eyebrow_y + 2), final_badge_text,
                fill=(0, 0, 0, shadow_alpha), font=font_badge, anchor="mm"
            )
            draw.text(
                (center_x, eyebrow_y), final_badge_text,
                fill=(225, 232, 245, 240), font=font_badge,
                stroke_width=max(1, stroke_w - 1), stroke_fill=(0, 0, 0, 210),
                anchor="mm"
            )

    # 2. HOOK HEADLINE
    lines = wrap_text_to_max_lines(hook_headline, font_hook, max_width=SAFE_WIDTH, max_lines=2)
    line_spacing = int(hook_font_pt * 1.25)
    
    if len(lines) == 1:
        line_ys = [hook_y_center]
    else:
        line_ys = [hook_y_center - (line_spacing // 2), hook_y_center + (line_spacing // 2)]

    if style == "banner":
        # Boxed card banner container
        banner_half_h = (len(lines) * line_spacing) // 2 + 35
        card_y1 = hook_y_center - banner_half_h
        card_y2 = hook_y_center + banner_half_h
        # Draw shadow + card
        draw.rounded_rectangle([(SAFE_X_MIN + 5, card_y1 + 5), (SAFE_X_MAX + 5, card_y2 + 5)], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([(SAFE_X_MIN, card_y1), (SAFE_X_MAX, card_y2)], radius=24, fill=(16, 18, 24, 235), outline=accent_color, width=4)
        for idx, line in enumerate(lines):
            fill_c = "white" if idx == 0 else accent_color
            draw.text((center_x, line_ys[idx]), line, fill=fill_c, font=font_hook, anchor="mm")
    else:
        # Clean & Minimal: Bold sans-serif directly on video, soft dark outline and subtle shadow (NO BOX)
        for idx, line in enumerate(lines):
            # Drop shadow
            draw.text(
                (center_x + shadow_offset, line_ys[idx] + shadow_offset),
                line, fill=(0, 0, 0, shadow_alpha), font=font_hook, anchor="mm"
            )
            # Crisp main text with soft dark outline
            draw.text(
                (center_x, line_ys[idx]),
                line, fill=(255, 255, 255, 255), font=font_hook,
                stroke_width=stroke_w, stroke_fill=(0, 0, 0, 230),
                anchor="mm"
            )

    # 3. LOWER-THIRD SUBTITLE PILL
    # Hard safe zone rule: MUST sit strictly above the bottom 22% (SAFE_BOTTOM_LIMIT = 1497px)
    # Positioning at y=1435 gives y1=1405, y2=1465, comfortably >30px above bottom 22%!
    lower_y = 1435
    if effective_show_lower_third and subtitle_teaser:
        sub_text = subtitle_teaser.strip()
        if len(sub_text) > 48:
            sub_text = sub_text[:46] + "..."

        if style == "banner":
            # Boxed pill within safe width [SAFE_X_MIN, SAFE_X_MAX]
            pill_y1 = lower_y - 28
            pill_y2 = lower_y + 28
            draw.rounded_rectangle([(SAFE_X_MIN + 10, pill_y1 + 4), (SAFE_X_MAX - 10, pill_y2 + 4)], radius=22, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([(SAFE_X_MIN + 10, pill_y1), (SAFE_X_MAX - 10, pill_y2)], radius=22, fill=(14, 16, 22, 230), outline=(255, 255, 255, 140), width=3)
            # Accent bar
            draw.rounded_rectangle([(SAFE_X_MIN + 30, lower_y - 14), (SAFE_X_MIN + 38, lower_y + 14)], radius=3, fill=accent_color)
            draw.text((center_x, lower_y), sub_text, fill=(255, 245, 210, 255), font=font_sub, anchor="mm")
        else:
            # Clean style: Direct typography with soft dark outline & shadow (NO BOX)
            draw.text(
                (center_x + 2, lower_y + 2), sub_text,
                fill=(0, 0, 0, shadow_alpha), font=font_sub, anchor="mm"
            )
            draw.text(
                (center_x, lower_y), sub_text,
                fill=(245, 245, 240, 240), font=font_sub,
                stroke_width=max(1, stroke_w - 1), stroke_fill=(0, 0, 0, 210),
                anchor="mm"
            )

    img.save(output_png_path, "PNG")
    return output_png_path

def render_short_video(
    source_video_path: str,
    output_video_path: str,
    start_time: int,
    duration: int,
    overlay_png_path: str,
    layout_mode: str = "blurred_mirror"
) -> bool:
    """
    Cuts video segment and renders to 1080x1920 (9:16) with FFmpeg.
    """
    if os.path.exists(output_video_path):
        os.remove(output_video_path)

    if layout_mode == "smart_crop":
        filter_complex = (
            "[0:v]scale=-1:1920,crop=1080:1920[cropped];"
            "[cropped][1:v]overlay=0:0[v]"
        )
    else:
        filter_complex = (
            "[0:v]split=2[bg_in][fg_in];"
            "[bg_in]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg];"
            "[fg_in]scale=1080:608[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2[base];"
            "[base][1:v]overlay=0:0[v]"
        )

    cmd = [
        get_ffmpeg_binary(), "-y",
        "-ss", str(start_time),
        "-t", str(duration),
        "-i", source_video_path,
        "-i", overlay_png_path,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "faster",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_video_path
    ]

    print(f"[RENDER] Running FFmpeg for {duration}s clip from {start_time}s...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(output_video_path):
        print(f"[RENDER SUCCESS] Saved short: {output_video_path} ({os.path.getsize(output_video_path)} bytes)")
        return True
    else:
        print(f"[RENDER ERROR] Return code {res.returncode}")
        print(res.stderr[-600:])
        return False
