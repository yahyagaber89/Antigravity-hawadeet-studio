"""Cross-platform Cloud & Linux Runtime Environment Resolver for Antigravity-hawadeet-studio.

Centralizes discovery of:
- Headless Chromium / Google Chrome / Microsoft Edge executables (Linux Cloud, macOS, Windows)
- FFmpeg binaries (PATH, imageio-ffmpeg wheel, Playwright bundle, or OS locations)
- Broadcast Arabic & Latin TrueType/OpenType fonts (bundled Cairo-Black/Cairo-Bold + Linux Noto/DejaVu/Liberation + Windows)
- Safe POSIX path resolution so legacy Windows paths (`C:\\Users\\...`) never create literal backslash directories on Linux VMs.
"""

from __future__ import annotations

import glob
import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, List, Optional, Union

logger = logging.getLogger("studio.core.cloud_env")

REPO_ROOT = Path(__file__).resolve().parent.parent


def is_windows_drive_path(path_value: Union[str, Path]) -> bool:
    """Return True if path_value looks like a Windows drive path (e.g. 'C:/...' or 'C:\\...')."""
    raw = str(path_value or "").strip()
    return len(raw) >= 3 and raw[0].isalpha() and raw[1] == ":" and raw[2] in ("/", "\\")


def resolve_cloud_path(
    legacy_or_custom_path: Optional[Union[str, Path]],
    fallback_rel: str,
    repo_root: Optional[Path] = None,
) -> Path:
    """Resolve a path safely across Linux Cloud and Windows workstations.

    On non-Windows hosts, any hardcoded `C:\\...` or `C:/...` path is mapped cleanly to
    `HAWADEET_ARTIFACT_DIR` (if set and fallback_rel starts with 'artifacts') or
    `<repo_root>/<fallback_rel>`.
    """
    base = Path(repo_root) if repo_root else REPO_ROOT
    if legacy_or_custom_path:
        raw = str(legacy_or_custom_path).strip()
        if os.name == "nt" or not is_windows_drive_path(raw):
            return Path(raw)

    env_art = os.environ.get("HAWADEET_ARTIFACT_DIR", "").strip()
    if env_art and fallback_rel.startswith("artifacts"):
        sub = fallback_rel[len("artifacts"):].lstrip("/\\")
        return Path(env_art) / sub if sub else Path(env_art)

    return base / fallback_rel


def install_bundled_fonts_to_user_fontconfig(repo_root: Optional[Path] = None) -> Optional[Path]:
    """Ensure bundled Arabic broadcast fonts (`assets/fonts/*.ttf`) are registered in ~/.local/share/fonts on Linux."""
    if os.name == "nt":
        return None
    base = Path(repo_root) if repo_root else REPO_ROOT
    src_dir = base / "assets" / "fonts"
    if not src_dir.exists():
        return None
    dst_dir = Path.home() / ".local" / "share" / "fonts" / "hawadeet"
    try:
        copied = False
        dst_dir.mkdir(parents=True, exist_ok=True)
        for ttf in src_dir.glob("*.ttf"):
            target = dst_dir / ttf.name
            if not target.exists() or target.stat().st_size != ttf.stat().st_size:
                shutil.copy2(ttf, target)
                copied = True
        if copied and shutil.which("fc-cache"):
            subprocess.run(["fc-cache", "-f", str(dst_dir)], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return dst_dir
    except Exception as exc:
        logger.debug("Skipping user fontconfig registration: %s", exc)
        return None


def find_browser_executable() -> Optional[Path]:
    """Locate headless Chrome / Chromium / Edge across Linux Cloud, macOS, and Windows."""
    for env_key in ("BROWSER_EXECUTABLE", "CHROME_BIN", "CHROMIUM_BIN", "PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"):
        env_val = os.environ.get(env_key, "").strip()
        if env_val and Path(env_val).exists():
            return Path(env_val)

    for cmd in (
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "microsoft-edge",
        "msedge",
    ):
        found = shutil.which(cmd)
        if found and Path(found).exists():
            return Path(found)

    linux_and_mac_candidates = [
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/google-chrome-stable"),
        Path("/usr/bin/chromium"),
        Path("/usr/bin/chromium-browser"),
        Path("/snap/bin/chromium"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]
    for cand in linux_and_mac_candidates:
        if cand.exists():
            return cand

    # Check preinstalled Playwright browser cache (/opt/ms-playwright or ~/.cache/ms-playwright)
    pw_roots = [
        os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""),
        "/opt/ms-playwright",
        str(Path.home() / ".cache" / "ms-playwright"),
    ]
    for root in pw_roots:
        if not root or not Path(root).exists():
            continue
        for pattern in (
            "chromium-*/chrome-linux*/chrome",
            "chromium_headless_shell-*/chrome-headless-shell-linux*/chrome-headless-shell",
            "chromium-*/chrome-win*/chrome.exe",
        ):
            for match in sorted(glob.glob(str(Path(root) / pattern)), reverse=True):
                if Path(match).exists():
                    return Path(match)

    if os.name == "nt":
        win_candidates = [
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        ]
        for cand in win_candidates:
            if cand.exists():
                return cand

    return None


def _ffmpeg_supports_encoder(ffmpeg_bin: str, encoder: str) -> bool:
    """Return True if ffmpeg_bin lists the given encoder (e.g., libx264 or prores_ks)."""
    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5,
            check=False,
        )
        return encoder in (proc.stdout or "")
    except Exception:
        return False


def find_ffmpeg_executable(require_broadcast_codecs: bool = False) -> Optional[str]:
    """Locate FFmpeg executable across env override, PATH, imageio_ffmpeg, and caches."""
    candidates: List[str] = []

    env_path = os.environ.get("FFMPEG_PATH", "").strip()
    if env_path and Path(env_path).exists():
        candidates.append(str(Path(env_path)))

    for name in ("ffmpeg", "ffmpeg.exe"):
        found = shutil.which(name)
        if found and Path(found).exists():
            candidates.append(found)

    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).exists():
            candidates.append(str(exe))
    except Exception:
        pass

    # Check Linux/macOS uv or pip caches for imageio_ffmpeg binaries
    cache_roots = [
        Path.home() / ".cache" / "uv",
        Path("/opt/ms-playwright"),
    ]
    if os.name == "nt":
        cache_roots.append(Path.home() / "AppData" / "Local" / "uv" / "cache")

    for c_root in cache_roots:
        if not c_root.exists():
            continue
        for pattern in (
            "**/imageio_ffmpeg/binaries/ffmpeg*",
            "ffmpeg-*/ffmpeg-linux",
        ):
            for m in sorted(c_root.glob(pattern), reverse=True):
                if m.is_file() and os.access(m, os.X_OK):
                    candidates.append(str(m))

    if os.name == "nt":
        for win_ff in (
            Path(r"C:\ffmpeg\bin\ffmpeg.exe"),
            Path(r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"),
        ):
            if win_ff.exists():
                candidates.append(str(win_ff))

    seen = set()
    for cand in candidates:
        if cand in seen:
            continue
        seen.add(cand)
        if not require_broadcast_codecs or _ffmpeg_supports_encoder(cand, "libx264"):
            return cand

    return None


def find_font_path(
    font_name: str = "Cairo-Black.ttf",
    bold: bool = True,
    mono: bool = False,
    fallback_fonts: Optional[Iterable[str]] = None,
    repo_root: Optional[Path] = None,
) -> Optional[Path]:
    """Locate an Arabic/Latin-capable TrueType/OpenType font across bundled assets, Linux, and Windows.

    Note: Deliberately excludes FreeSansBold.ttf which lacks Arabic Presentation Forms-B glyphs.
    """
    base = Path(repo_root) if repo_root else REPO_ROOT

    if mono:
        ordered_names = [
            font_name,
            "LiberationMono-Bold.ttf" if bold else "LiberationMono-Regular.ttf",
            "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf",
            "consolab.ttf" if bold else "consola.ttf",
            "courbd.ttf" if bold else "cour.ttf",
        ]
    else:
        win_to_cloud_map = {
            "segoeuib.ttf": "Cairo-Black.ttf",
            "majallab.ttf": "Cairo-Black.ttf",
            "ptbldhad.ttf": "Cairo-Black.ttf",
            "impact.ttf": "Cairo-Black.ttf",
            "tahomabd.ttf": "Cairo-Bold.ttf",
            "arialbd.ttf": "Cairo-Bold.ttf",
            "calibrib.ttf": "Cairo-Bold.ttf",
            "tahoma.ttf": "Cairo-Bold.ttf",
            "segoeui.ttf": "Cairo-Bold.ttf",
            "arial.ttf": "Cairo-Bold.ttf",
        }
        mapped = win_to_cloud_map.get((font_name or "").lower(), font_name or ("Cairo-Black.ttf" if bold else "Cairo-Bold.ttf"))
        ordered_names = [
            mapped,
            font_name,
            "Cairo-Black.ttf" if bold else "Cairo-Bold.ttf",
            "Cairo-Bold.ttf",
            "NotoSansArabic-Bold.ttf" if bold else "NotoSansArabic-Regular.ttf",
            "Amiri-Bold.ttf" if bold else "Amiri-Regular.ttf",
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
            "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf",
        ]
        if fallback_fonts:
            ordered_names.extend(list(fallback_fonts))
        if os.name == "nt":
            ordered_names.extend(
                ["segoeuib.ttf", "tahomabd.ttf", "arialbd.ttf", "majallab.ttf"]
                if bold
                else ["segoeui.ttf", "tahoma.ttf", "arial.ttf"]
            )

    search_dirs: List[Path] = [
        base / "assets" / "fonts",
        REPO_ROOT / "assets" / "fonts",
        Path.home() / ".local" / "share" / "fonts" / "hawadeet",
        Path.home() / ".local" / "share" / "fonts",
        Path("/usr/local/share/fonts"),
        Path("/usr/share/fonts/truetype/noto"),
        Path("/usr/share/fonts/truetype/hosny-amiri"),
        Path("/usr/share/fonts/truetype/amiri"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/liberation"),
    ]
    if os.name == "nt":
        search_dirs.append(Path("C:/Windows/Fonts"))

    for cand in ordered_names:
        if not cand:
            continue
        cand_path = Path(cand)
        if cand_path.is_absolute() and cand_path.exists():
            return cand_path
        for directory in search_dirs:
            fp = directory / cand_path.name
            if fp.exists():
                return fp

    return None


def load_pil_font(
    size: int = 48,
    font_name: str = "",
    bold: bool = True,
    mono: bool = False,
    fallback_fonts: Optional[Iterable[str]] = None,
    repo_root: Optional[Path] = None,
):
    """Return a PIL FreeTypeFont with full Arabic Presentation Forms-B coverage across Cloud & Windows."""
    from PIL import ImageFont

    fp = find_font_path(
        font_name=font_name or ("Cairo-Black.ttf" if bold else "Cairo-Bold.ttf"),
        bold=bold,
        mono=mono,
        fallback_fonts=fallback_fonts,
        repo_root=repo_root,
    )
    if fp is not None:
        try:
            return ImageFont.truetype(str(fp), size=size)
        except Exception as exc:
            logger.debug("Failed loading font %s: %s", fp, exc)
    return ImageFont.load_default()
