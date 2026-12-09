"""Cloud Readiness Verification Suite for Antigravity-hawadeet-studio.

Validates that the studio operates cleanly on Linux Cloud VMs:
- Cross-platform font, headless Chrome/Chromium, FFmpeg, and safe POSIX path resolution.
- Native RTL Arabic HTML5 rendering via headless Chrome + Playwright.
- Broadcast Apple ProRes 4444 alpha (.mov) and H.264 (.mp4) motion rendering.
- Mission Control telemetry dashboard data aggregation.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from agents.post_production import PostProductionAgent
from core.cloud_env import (
    find_browser_executable,
    find_font_path,
    install_bundled_fonts_to_user_fontconfig,
    is_windows_drive_path,
    load_pil_font,
    resolve_cloud_path,
)
from studio.motion.motion_renderer import render_motion_clip
from tools.mission_control import MissionControlHandler


def test_cloud_path_resolver_blocks_windows_drive_pollution_on_posix():
    """Ensure legacy C:\\... paths map cleanly to repo-relative POSIX paths on Linux."""
    assert is_windows_drive_path(r"C:\Users\YahyaGaberTAQAHoldin\OneDrive\Videos")
    assert is_windows_drive_path("C:/Windows/Fonts/segoeuib.ttf")

    resolved = resolve_cloud_path(
        r"C:\Users\YahyaGaberTAQAHoldin\OneDrive\Channel Videos",
        "media/raw_footage",
    )
    assert "C:" not in str(resolved)
    assert str(resolved).endswith("media/raw_footage")


def test_cloud_arabic_and_mono_font_discovery():
    """Verify legacy Windows font names map to valid Arabic Presentation Forms-B fonts on Linux."""
    install_bundled_fonts_to_user_fontconfig()

    ar_font_path = find_font_path("segoeuib.ttf", bold=True)
    assert ar_font_path is not None and ar_font_path.exists()

    mono_font_path = find_font_path("consolab.ttf", bold=True, mono=True)
    assert mono_font_path is not None and mono_font_path.exists()

    pil_font = load_pil_font(size=48, font_name="tahomabd.ttf", bold=True)
    # Verify Arabic Presentation Forms-B glyph (U+FEFB لا ligature) has real ink
    mask = pil_font.getmask("\ufefb")
    assert mask.size[0] > 0 and mask.size[1] > 0


def test_cloud_headless_browser_arabic_rtl_rendering(tmp_path: Path):
    """Verify headless Chrome/Chromium renders Arabic RTL typography via Playwright on Linux."""
    browser = find_browser_executable()
    assert browser is not None and browser.exists()

    out_png = tmp_path / "cloud_arabic_rtl.png"
    font_css = PostProductionAgent._build_cairo_font_css(Path("assets/fonts/Cairo-Black.ttf"))
    html_doc = (
        f"<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
        f"<style>{font_css} body{{margin:0;background:#050D0A;color:#FACC15;"
        f"font-family:'HawadeetCairo','Cairo',sans-serif;display:flex;"
        f"align-items:center;justify-content:center;height:100vh;font-size:64px;font-weight:900;}}</style>"
        f"</head><body>حواديت بيزنس — Antigravity-hawadeet-studio</body></html>"
    )
    rendered = PostProductionAgent._render_html_to_png(html_doc, out_png, width=1280, height=720)
    assert rendered is True
    assert out_png.exists() and out_png.stat().st_size > 2000
    with Image.open(out_png) as im:
        assert im.size == (1280, 720)


def test_cloud_prores_4444_alpha_and_h264_rendering(tmp_path: Path):
    """Verify Apple ProRes 4444 (alpha .mov) and H.264 (.mp4) motion rendering works in Cloud VM."""
    font = load_pil_font(size=36, bold=True)

    def frame_gen(progress: float):
        im = Image.new("RGBA", (320, 180), (5, 13, 10, int(200 * progress)))
        draw = ImageDraw.Draw(im)
        draw.rectangle([20, 110, 20 + int(240 * progress), 155], fill=(245, 158, 11, 255))
        draw.text((30, 115), "HAWADEET", fill=(5, 13, 10, 255), font=font)
        return im

    mov_file = tmp_path / "overlay_alpha.mov"
    mp4_file = tmp_path / "clip_master.mp4"

    render_motion_clip(frame_gen, mov_file, duration_seconds=0.3, fps=10, width=320, height=180, with_alpha=True)
    render_motion_clip(frame_gen, mp4_file, duration_seconds=0.3, fps=10, width=320, height=180, with_alpha=False)

    assert mov_file.exists() and mov_file.stat().st_size > 1000
    assert mp4_file.exists() and mp4_file.stat().st_size > 500


def test_cloud_mission_control_telemetry():
    """Verify Mission Control dashboard aggregates telemetry across all studio agents."""
    handler = MissionControlHandler.__new__(MissionControlHandler)
    data = handler.get_telemetry_data()
    assert "agents" in data
    assert len(data["agents"]) >= 8
    html = handler.render_dashboard_html()
    assert "Mission Control" in html or "حواديت" in html
