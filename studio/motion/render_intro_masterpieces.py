"""Render Master Creative Intro Variations for Hawadeet Business using the new official branding.

Implements two benchmark archetypes:
1. Direction 1: 'The Luxury Gold Foil & Letterpress' (Masterclass / HBO style on ivory vellum).
2. Direction 2: 'The Midnight Medallion & Shockwave' (Bloomberg / Al-Mokhber style on dark obsidian).

Both adhere 100% to YouTube retention golden rules:
- Runtime: Exactly 3.0 seconds (90 frames @ 30fps).
- Zero retention penalty (fast, impactful title drop after cold-open hook).
- 100% contrast & legibility for both gold calligraphy and emerald BUSINESS lettering.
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

# =============================================================================
# Direction 1: The Luxury Gold Foil & Letterpress (Ivory Vellum Edition)
# =============================================================================

class LuxuryVellumIntroRenderer:
    def __init__(self):
        self.w = 1920
        self.h = 1080
        full_logo_path = Path("media/branding/Final Logo.png")
        if not full_logo_path.exists():
            raise FileNotFoundError("Final Logo.png not found")
        raw_logo = Image.open(full_logo_path).convert("RGB")
        self.card_base = raw_logo.resize((self.w, self.h), Image.Resampling.LANCZOS)
        
        self.center_x = self.w // 2
        self.center_y = self.h // 2 - 25

    def render_frame(self, progress: float) -> np.ndarray:
        cam_scale = 1.0 + 0.04 * progress
        scaled_w = int(self.w * cam_scale)
        scaled_h = int(self.h * cam_scale)
        card_zoomed = self.card_base.resize((scaled_w, scaled_h), Image.Resampling.LANCZOS)
        
        crop_x0 = (scaled_w - self.w) // 2
        crop_y0 = (scaled_h - self.h) // 2
        frame = card_zoomed.crop((crop_x0, crop_y0, crop_x0 + self.w, crop_y0 + self.h)).convert("RGBA")

        # Vignette around edges to focus attention on central seal
        vignette = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        v_draw = ImageDraw.Draw(vignette)
        for r in range(120, 0, -10):
            alpha = int(95 * ((120 - r) / 120.0) ** 1.6)
            rx = int(self.w * 0.52 * (r / 120.0))
            ry = int(self.h * 0.52 * (r / 120.0))
            v_draw.rectangle([0, 0, self.w, self.h], fill=(10, 14, 18, alpha))
            v_draw.ellipse([self.center_x - rx, self.center_y - ry, self.center_x + rx, self.center_y + ry], fill=(0, 0, 0, 0))
        frame.paste(vignette, (0, 0), vignette)

        # Specular Golden Light Sweep (t = 0.4s to 1.8s)
        p_sweep = np.clip((progress - 0.15) / 0.55, 0.0, 1.0)
        if 0.0 < p_sweep < 1.0:
            sweep_img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            sw_draw = ImageDraw.Draw(sweep_img)
            sweep_x = int(self.w * p_sweep * 1.4 - self.w * 0.2)
            sw_draw.line([(sweep_x - 140, 0), (sweep_x + 180, self.h)], fill=(255, 245, 200, 110), width=90)
            sweep_blur = sweep_img.filter(ImageFilter.GaussianBlur(radius=28))
            frame = Image.alpha_composite(frame, sweep_blur)

        # Rising Trendline Arrow Flare (t = 1.6s to 2.3s)
        p_flare = np.clip((progress - 1.55) / 0.60, 0.0, 1.0)
        if 0.0 < p_flare < 1.0:
            arrow_x = self.center_x + 325
            arrow_y = self.center_y + 40
            flare_rad = int(24 * (1.0 - abs(p_flare - 0.5) * 1.6))
            if flare_rad > 3:
                flare = Image.new("RGBA", (flare_rad * 4, flare_rad * 4), (0, 0, 0, 0))
                f_draw = ImageDraw.Draw(flare)
                fc = flare_rad * 2
                f_draw.ellipse([fc - flare_rad, fc - flare_rad, fc + flare_rad, fc + flare_rad], fill=(212, 175, 55, 220))
                f_draw.ellipse([fc - flare_rad//2, fc - flare_rad//2, fc + flare_rad//2, fc + flare_rad//2], fill=(255, 255, 255, 255))
                flare_blur = flare.filter(ImageFilter.GaussianBlur(radius=6))
                frame.paste(flare_blur, (arrow_x - fc, arrow_y - fc), flare_blur)

        # Outro dissolve to black (t = 2.85s to 3.0s)
        p_out = np.clip((progress - 2.85) / 0.15, 0.0, 1.0)
        if p_out > 0.0:
            black = Image.new("RGBA", (self.w, self.h), (0, 0, 0, int(255 * p_out)))
            frame.paste(black, (0, 0), black)

        return np.array(frame)


# =============================================================================
# Direction 2: The Midnight Medallion & Shockwave (Bloomberg / Al-Mokhber Edition)
# =============================================================================

class MidnightMedallionIntroRenderer:
    def __init__(self):
        self.w = 1920
        self.h = 1080
        
        # Load clean transparent logo
        logo_path = Path("media/branding/logo_tight_crop.png")
        if not logo_path.exists():
            raise FileNotFoundError("logo_tight_crop.png not found")
        self.logo_clean = Image.open(logo_path).convert("RGBA")

        # Create master circular ivory medallion template (size 800x800)
        med_size = 800
        self.medallion_base = Image.new("RGBA", (med_size, med_size), (0, 0, 0, 0))
        m_draw = ImageDraw.Draw(self.medallion_base)
        
        # Ivory circular disk with bevel
        m_draw.ellipse([10, 10, med_size - 10, med_size - 10], fill=(244, 241, 234, 255), outline=(212, 175, 55, 255), width=8)
        # Inner subtle ring
        m_draw.ellipse([26, 26, med_size - 26, med_size - 26], outline=(225, 220, 205, 255), width=3)
        
        # Scale and paste clean logo into center of medallion
        # Logo width inside 800px medallion = 600px
        lw = 620
        l_scale = lw / float(self.logo_clean.width)
        lh = int(self.logo_clean.height * l_scale)
        logo_scaled = self.logo_clean.resize((lw, lh), Image.Resampling.LANCZOS)
        
        lx = (med_size - lw) // 2
        ly = (med_size - lh) // 2
        self.medallion_base.paste(logo_scaled, (lx, ly), logo_scaled)

        # Target display size on 1080p canvas: 640px diameter
        self.display_diam = 640
        self.dark_bg = self._create_dark_studio_bg()
        self.center_x = self.w // 2
        self.center_y = self.h // 2 - 35

    def _create_dark_studio_bg(self) -> Image.Image:
        bg = Image.new("RGBA", (self.w, self.h), (6, 10, 16, 255))
        draw = ImageDraw.Draw(bg)
        # Deep circular bokeh orbs in background
        orbs = [(380, 280, 170, (245, 158, 11, 35)), (1540, 240, 190, (56, 189, 248, 28)), (960, 820, 230, (16, 185, 129, 25))]
        for ox, oy, r, color in orbs:
            orb_img = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0))
            o_draw = ImageDraw.Draw(orb_img)
            oc = r * 2
            o_draw.ellipse([oc - r, oc - r, oc + r, oc + r], fill=color)
            orb_blur = orb_img.filter(ImageFilter.GaussianBlur(radius=r//2))
            bg.paste(orb_blur, (ox - oc, oy - oc), orb_blur)
        return bg

    def render_frame(self, progress: float) -> np.ndarray:
        frame = self.dark_bg.copy()
        draw = ImageDraw.Draw(frame)

        # Global Camera Push-In
        cam_zoom = 1.0 + 0.05 * progress

        # 1. Medallion Scale In with Spring Deceleration (t = 0.0s to 0.85s)
        p_seal = np.clip(progress / 0.70, 0.0, 1.0)
        e_seal = ease_out_back(p_seal)
        
        seal_scale = (0.70 + 0.30 * e_seal) * cam_zoom
        cur_diam = int(self.display_diam * seal_scale)
        cur_medallion = self.medallion_base.resize((cur_diam, cur_diam), Image.Resampling.LANCZOS)
        
        sx = self.center_x - cur_diam // 2
        sy = self.center_y - cur_diam // 2

        # 3D Drop Shadow behind Medallion
        shadow_img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sh_draw = ImageDraw.Draw(shadow_img)
        sh_draw.ellipse([sx + 15, sy + 25, sx + cur_diam + 15, sy + cur_diam + 25], fill=(0, 0, 0, 230))
        shadow_blur = shadow_img.filter(ImageFilter.GaussianBlur(radius=28))
        frame.paste(shadow_blur, (0, 0), shadow_blur)

        # Outer Gold Emitting Ring
        ring_pulse = 0.5 + 0.5 * math.sin(progress * math.pi * 3)
        draw.ellipse([sx - 12, sy - 12, sx + cur_diam + 12, sy + cur_diam + 12], outline=(212, 175, 55, int(180 + 75 * ring_pulse)), width=4)

        # Paste Medallion
        frame.paste(cur_medallion, (sx, sy), cur_medallion)

        # 2. Specular Light Sweep across Medallion (t = 0.8s to 1.9s)
        p_sweep = np.clip((progress - 0.25) / 0.60, 0.0, 1.0)
        if 0.0 < p_sweep < 1.0:
            sw_mask = Image.new("RGBA", (cur_diam, cur_diam), (0, 0, 0, 0))
            sw_draw = ImageDraw.Draw(sw_mask)
            sweep_x = int(cur_diam * p_sweep * 1.5 - cur_diam * 0.25)
            sw_draw.line([(sweep_x - 35, 0), (sweep_x + 55, cur_diam)], fill=(255, 255, 255, 160), width=50)
            sw_blur = sw_mask.filter(ImageFilter.GaussianBlur(radius=18))
            # Clip by circle mask
            circle_mask = Image.new("L", (cur_diam, cur_diam), 0)
            ImageDraw.Draw(circle_mask).ellipse([10, 10, cur_diam - 10, cur_diam - 10], fill=255)
            # Combine alpha of sweep with circle mask
            sw_alpha = np.array(sw_blur.split()[3])
            c_alpha = np.array(circle_mask)
            combined_alpha = Image.fromarray(np.minimum(sw_alpha, c_alpha))
            frame.paste(sw_blur, (sx, sy), combined_alpha)

        # 3. Channel Title Stinger Bar underneath (t = 1.4s to 2.6s)
        p_bar = np.clip((progress - 0.45) / 0.45, 0.0, 1.0)
        if p_bar > 0.0:
            e_bar = ease_out_cubic(p_bar)
            alpha_bar = int(255 * e_bar)
            
            bar_w = int(640 * e_bar)
            bar_h = 58
            bx0 = self.center_x - bar_w // 2
            by0 = sy + cur_diam + 42
            bx1 = bx0 + bar_w
            by1 = by0 + bar_h

            if bar_w > 50:
                draw.rounded_rectangle([bx0+6, by0+6, bx1+6, by1+6], radius=10, fill=(0, 0, 0, 210))
                draw.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=(12, 18, 28), outline=(212, 175, 55), width=2)
                
                f_bar = get_font(26, bold=True)
                bar_text = safe_ar("حواديت بيزنس | وثائقيات اقتصادية خاصة")
                bbox = draw.textbbox((0, 0), bar_text, font=f_bar)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                if tw < bar_w - 20:
                    draw.text((self.center_x - tw // 2 - bbox[0], by0 + (bar_h - th) // 2 - bbox[1]), bar_text, font=f_bar, fill=(245, 215, 120, alpha_bar))

        # 4. Outro cut (t = 2.85s to 3.0s)
        p_out = np.clip((progress - 2.85) / 0.15, 0.0, 1.0)
        if p_out > 0.0:
            black = Image.new("RGBA", (self.w, self.h), (0, 0, 0, int(255 * p_out)))
            frame.paste(black, (0, 0), black)

        return np.array(frame)


def render_all_variations():
    out_dir = Path("media/filmora_exports/motion_graphics")
    out_dir.mkdir(parents=True, exist_ok=True)
    art_dir = Path(r"C:\Users\YahyaGaberTAQAHoldin\.gemini\antigravity\brain\5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")

    # 1. Render Direction 1 (Luxury Vellum)
    print("--- Rendering Direction 1: Luxury Vellum & Gold Foil ---")
    d1 = LuxuryVellumIntroRenderer()
    d1_mp4 = out_dir / "intro_direction1_luxury_vellum_3s.mp4"
    render_motion_clip(frame_generator=d1.render_frame, output_path=d1_mp4, duration_seconds=3.0, fps=30, with_alpha=False)
    
    d1_still_arr = d1.render_frame(0.65)
    d1_still = art_dir / "intro_direction1_keyframe.jpg"
    cv2.imwrite(str(d1_still), cv2.cvtColor(d1_still_arr, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Direction 1 MP4: {d1_mp4}")

    # 2. Render Direction 2 (Midnight Medallion)
    print("--- Rendering Direction 2: Midnight Medallion & Shockwave ---")
    d2 = MidnightMedallionIntroRenderer()
    d2_mp4 = out_dir / "intro_direction2_midnight_medallion_3s.mp4"
    render_motion_clip(frame_generator=d2.render_frame, output_path=d2_mp4, duration_seconds=3.0, fps=30, with_alpha=False)
    
    d2_still_arr = d2.render_frame(0.70)
    d2_still = art_dir / "intro_direction2_keyframe.jpg"
    cv2.imwrite(str(d2_still), cv2.cvtColor(d2_still_arr, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Direction 2 MP4: {d2_mp4}")

    # 3. Create Side-by-Side Comparison (960x540 each, 16:9 preserved)
    comp = np.zeros((1080, 1920, 3), dtype=np.uint8)
    im1 = cv2.imread(str(d1_still))
    im2 = cv2.imread(str(d2_still))
    
    comp[0:540, 0:960] = cv2.resize(im1, (960, 540))
    comp[0:540, 960:1920] = cv2.resize(im2, (960, 540))
    
    comp[540:1080, 0:960] = cv2.resize(cv2.cvtColor(d1.render_frame(0.35), cv2.COLOR_RGBA2BGR), (960, 540))
    comp[540:1080, 960:1920] = cv2.resize(cv2.cvtColor(d2.render_frame(0.35), cv2.COLOR_RGBA2BGR), (960, 540))

    cv2.line(comp, (960, 0), (960, 1080), (212, 175, 55), 3)
    cv2.line(comp, (0, 540), (1920, 540), (212, 175, 55), 3)

    cv2.putText(comp, "DIRECTION 1: Luxury Vellum & Gold Foil (Masterclass)", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (12, 74, 45), 2)
    cv2.putText(comp, "DIRECTION 2: Midnight Medallion (Bloomberg/Al-Mokhber)", (990, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (245, 215, 120), 2)

    comp_path = art_dir / "intro_variations_comparison.jpg"
    cv2.imwrite(str(comp_path), comp, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"Saved side-by-side comparison to {comp_path}")

if __name__ == "__main__":
    render_all_variations()
