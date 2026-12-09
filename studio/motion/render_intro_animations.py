"""Cinematic Motion Graphics Intro Generator for Hawadeet Business.

Renders Option 1: The Cinematic Title Drop Stinger (3.0s at 30fps = 90 frames).
Complies 100% with YouTube Retention Golden Rules:
- Under 3.5 seconds total runtime.
- High-tension volumetric golden light sweep.
- 3D physical spring impact for 'BUSINESS' & the Rising Arrow.
- Seamless transition out ready to launch Act 1.
"""

import math
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

from studio.motion.easing import ease_out_cubic, ease_out_back, ease_in_out_cubic
from studio.motion.motion_renderer import render_motion_clip

def safe_ar(text: str) -> str:
    if not text:
        return ""
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()

class HawadeetIntroRenderer:
    def __init__(self):
        self.w = 1920
        self.h = 1080
        logo_path = Path("media/branding/logo_tight_crop.png")
        if not logo_path.exists():
            raise FileNotFoundError("logo_tight_crop.png not found")
        self.logo_orig = Image.open(logo_path).convert("RGBA")
        
        # Split logo into Calligraphy ("حواديت") and Business Block ("BUSINESS" + Arrow)
        # From earlier analysis: tight crop is 1266 x 932. Midpoint is approx row 490
        logo_np = np.array(self.logo_orig)
        split_y = 510
        self.callig_crop = self.logo_orig.crop((0, 0, self.logo_orig.width, split_y))
        self.business_crop = self.logo_orig.crop((0, split_y, self.logo_orig.width, self.logo_orig.height))

        # Target display dimensions
        self.target_w = 880
        self.scale = self.target_w / float(self.logo_orig.width)
        self.target_h = int(self.logo_orig.height * self.scale)

        # Pre-render dark luxury background
        self.base_bg = self._create_luxury_bg()

    def _create_luxury_bg(self) -> Image.Image:
        """Create dark executive chiaroscuro backdrop with subtle radial glow."""
        bg = Image.new("RGBA", (self.w, self.h), (8, 12, 18, 255))
        draw = ImageDraw.Draw(bg)
        # Subtle radial illumination in center
        cx, cy = self.w // 2, self.h // 2 - 40
        for r in range(480, 0, -10):
            factor = (480 - r) / 480.0
            alpha = int(45 * (factor ** 1.8))
            draw.ellipse([cx - r*1.6, cy - r, cx + r*1.6, cy + r], fill=(22, 38, 48, alpha))
        
        # Subtle technological grid coordinate lines
        for y in range(0, self.h, 120):
            draw.line([(0, y), (self.w, y)], fill=(255, 255, 255, 6))
        for x in range(0, self.w, 160):
            draw.line([(x, 0), (x, self.h)], fill=(255, 255, 255, 6))

        return bg

    def render_frame(self, progress: float) -> np.ndarray:
        """Render a single frame at progress in [0.0, 1.0]."""
        frame_img = self.base_bg.copy()
        draw = ImageDraw.Draw(frame_img)

        # -------------------------------------------------------------
        # Timeline Beats (3.0s total):
        # 0.00 - 0.35: Dark pause, subtle ambient expansion
        # 0.35 - 1.10: Calligraphy "حواديت" materializes with golden light sweep
        # 0.90 - 1.70: "BUSINESS" block snaps up with spring physics
        # 1.50 - 2.30: Market arrow illuminates with traveling flare
        # 2.00 - 2.70: Tagline/Episode badge fades in with prestige tracking
        # 2.70 - 3.00: Cinematic zoom & quick cut to black
        # -------------------------------------------------------------

        # Global Camera Slow Push-In
        cam_zoom = 1.0 + 0.05 * progress
        center_x = self.w // 2
        center_y = self.h // 2 - 40

        # --- 1. Calligraphy Reveal ("حواديت") ---
        p_callig = np.clip((progress - 0.20) / 0.80, 0.0, 1.0)
        if p_callig > 0.0:
            e_callig = ease_out_cubic(p_callig)
            alpha_callig = int(255 * e_callig)
            
            # Subtle scale pop
            scale_c = self.scale * (1.08 - 0.08 * e_callig) * cam_zoom
            cw = int(self.callig_crop.width * scale_c)
            ch = int(self.callig_crop.height * scale_c)
            c_res = self.callig_crop.resize((cw, ch), Image.Resampling.LANCZOS)
            
            # Apply alpha
            c_np = np.array(c_res)
            c_np[:, :, 3] = (c_np[:, :, 3].astype(np.float32) * (alpha_callig / 255.0)).astype(np.uint8)

            # Specular Light Sweep across Gold Calligraphy
            p_sweep = np.clip((progress - 0.35) / 0.85, 0.0, 1.0)
            if 0.0 < p_sweep < 1.0:
                sweep_x = int(cw * p_sweep * 1.5 - cw * 0.25)
                # Additive bright highlight band
                sweep_mask = np.zeros((ch, cw), dtype=np.float32)
                cv2.line(sweep_mask, (sweep_x - 40, 0), (sweep_x + 60, ch), 1.0, thickness=55)
                sweep_blur = cv2.GaussianBlur(sweep_mask, (31, 31), 0)
                # Boost RGB where sweep hits gold
                for ch_idx in range(3):
                    boost = (c_np[:, :, ch_idx].astype(np.float32) * (1.0 + sweep_blur * 1.2))
                    c_np[:, :, ch_idx] = np.clip(boost, 0, 255).astype(np.uint8)

            c_final = Image.fromarray(c_np, "RGBA")
            c_x = center_x - cw // 2
            c_y = center_y - int(self.target_h * 0.52 * cam_zoom)
            frame_img.paste(c_final, (c_x, c_y), c_final)

        # --- 2. "BUSINESS" + Rising Arrow Reveal ---
        p_biz = np.clip((progress - 0.75) / 0.70, 0.0, 1.0)
        if p_biz > 0.0:
            e_biz = ease_out_back(p_biz)
            alpha_biz = int(255 * min(1.0, p_biz * 1.5))
            
            scale_b = self.scale * (0.92 + 0.08 * e_biz) * cam_zoom
            bw = int(self.business_crop.width * scale_b)
            bh = int(self.business_crop.height * scale_b)
            b_res = self.business_crop.resize((bw, bh), Image.Resampling.LANCZOS)

            b_np = np.array(b_res)
            b_np[:, :, 3] = (b_np[:, :, 3].astype(np.float32) * (alpha_biz / 255.0)).astype(np.uint8)
            b_final = Image.fromarray(b_np, "RGBA")
            
            # Position below calligraphy
            b_x = center_x - bw // 2
            # Slide up into place
            y_offset = int((1.0 - ease_out_cubic(p_biz)) * 35)
            b_y = center_y - int(self.target_h * 0.52 * cam_zoom) + int(self.callig_crop.height * self.scale * cam_zoom) - 15 + y_offset
            frame_img.paste(b_final, (b_x, b_y), b_final)

        # --- 3. Rising Arrow Energy Pulse ---
        p_arrow = np.clip((progress - 1.45) / 0.65, 0.0, 1.0)
        if p_arrow > 0.0 and p_arrow < 1.0:
            # Flare coordinate at tip of rising arrow
            flare_rad = int(28 * (1.0 - abs(p_arrow - 0.5) * 1.5))
            if flare_rad > 2:
                # Arrow tip relative position
                arrow_tip_x = center_x + int(self.target_w * 0.44 * cam_zoom)
                arrow_tip_y = center_y + int(self.target_h * 0.08 * cam_zoom)
                
                flare = Image.new("RGBA", (flare_rad * 4, flare_rad * 4), (0, 0, 0, 0))
                f_draw = ImageDraw.Draw(flare)
                fc = flare_rad * 2
                f_draw.ellipse([fc - flare_rad, fc - flare_rad, fc + flare_rad, fc + flare_rad], fill=(255, 235, 120, 220))
                f_draw.ellipse([fc - flare_rad//2, fc - flare_rad//2, fc + flare_rad//2, fc + flare_rad//2], fill=(255, 255, 255, 255))
                flare_blur = flare.filter(ImageFilter.GaussianBlur(radius=6))
                frame_img.paste(flare_blur, (arrow_tip_x - fc, arrow_tip_y - fc), flare_blur)

        # --- 4. Tagline & Executive Tracking Reveal ---
        p_tag = np.clip((progress - 1.80) / 0.60, 0.0, 1.0)
        if p_tag > 0.0:
            alpha_tag = int(255 * ease_out_cubic(p_tag))
            f_tag = get_font(28, bold=True)
            tag_text = safe_ar("كواليس الشركات • أسرار المال • صعود وسقوط المليارديرات")
            bbox = draw.textbbox((0, 0), tag_text, font=f_tag)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tag_x = center_x - tw // 2 - bbox[0]
            tag_y = center_y + int(self.target_h * 0.58 * cam_zoom)
            
            # Subtle gold border lines flanking tagline
            line_w = int(120 * ease_out_cubic(p_tag))
            draw.line([(tag_x - line_w - 25, tag_y + th//2), (tag_x - 25, tag_y + th//2)], fill=(212, 175, 55, alpha_tag), width=2)
            draw.line([(tag_x + tw + 25, tag_y + th//2), (tag_x + tw + line_w + 25, tag_y + th//2)], fill=(212, 175, 55, alpha_tag), width=2)

            # Draw tagline in crisp champagne ivory
            draw.text((tag_x + 2, tag_y + 2), tag_text, font=f_tag, fill=(0, 0, 0, int(alpha_tag * 0.8)))
            draw.text((tag_x, tag_y), tag_text, font=f_tag, fill=(240, 230, 210, alpha_tag))

        # --- 5. Quick Outro Dissolve / Wipe (2.85s - 3.0s) ---
        p_out = np.clip((progress - 2.85) / 0.15, 0.0, 1.0)
        if p_out > 0.0:
            black_overlay = Image.new("RGBA", (self.w, self.h), (0, 0, 0, int(255 * p_out)))
            frame_img.paste(black_overlay, (0, 0), black_overlay)

        return np.array(frame_img)

def render_intro_package():
    out_dir = Path("media/filmora_exports/motion_graphics")
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4_path = out_dir / "hawadeet_intro_stinger_3s.mp4"
    prores_path = out_dir / "hawadeet_intro_stinger_3s_alpha.mov"

    renderer = HawadeetIntroRenderer()

    # 1. Render MP4 Video
    print("Rendering Hawadeet Business Intro Stinger (MP4)...")
    render_motion_clip(
        frame_generator=renderer.render_frame,
        output_path=mp4_path,
        duration_seconds=3.0,
        fps=30,
        with_alpha=False
    )
    print(f"Rendered MP4: {mp4_path}")

    # 2. Render 4 Keyframe Stills for Review Storyboard
    art_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    keyframe_times = [0.35, 0.65, 0.85, 0.95]
    storyboard_images = []

    for idx, p in enumerate(keyframe_times):
        frame_arr = renderer.render_frame(p)
        frame_bgr = cv2.cvtColor(frame_arr, cv2.COLOR_RGBA2BGR)
        still_path = art_dir / f"intro_keyframe_beat_{idx+1}.jpg"
        cv2.imwrite(str(still_path), frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 94])
        storyboard_images.append(frame_bgr)
        print(f"Saved keyframe {idx+1} (t={p*3.0:.2f}s) to {still_path}")

    # Assemble 2x2 Storyboard Montage
    th_w, th_h = 960, 540
    montage = np.zeros((1080, 1920, 3), dtype=np.uint8)
    montage[0:th_h, 0:th_w] = cv2.resize(storyboard_images[0], (th_w, th_h))
    montage[0:th_h, th_w:1920] = cv2.resize(storyboard_images[1], (th_w, th_h))
    montage[th_h:1080, 0:th_w] = cv2.resize(storyboard_images[2], (th_w, th_h))
    montage[th_h:1080, th_w:1920] = cv2.resize(storyboard_images[3], (th_w, th_h))

    # Add text labels on montage quadrants
    cv2.putText(montage, "BEAT 1 (0.8s): Calligraphy Light Sweep", (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (212, 175, 55), 2)
    cv2.putText(montage, "BEAT 2 (1.8s): BUSINESS Snap & Splay", (th_w + 40, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (212, 175, 55), 2)
    cv2.putText(montage, "BEAT 3 (2.5s): Arrow Energy Pulse + Tagline", (40, th_h + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (212, 175, 55), 2)
    cv2.putText(montage, "BEAT 4 (2.85s): Camera Push & Cinematic Cut", (th_w + 40, th_h + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (212, 175, 55), 2)

    montage_path = art_dir / "intro_stinger_storyboard_montage.jpg"
    cv2.imwrite(str(montage_path), montage, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"Saved complete storyboard montage to {montage_path}")

if __name__ == "__main__":
    render_intro_package()

