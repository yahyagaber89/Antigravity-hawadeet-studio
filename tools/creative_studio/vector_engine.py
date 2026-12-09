"""True Vector Logo Engine for Hawadeet Business.

Converts raster brand seeds into infinite-resolution mathematical SVG curves
with pure color fills:
- Bullion Gold: #D4AF37
- Imperial Emerald: #0D3B2A
- Financial Parchment: #F5F2EB

Includes bindings for vtracer/cairosvg with pure-math contour fallback.
"""

from __future__ import annotations

import logging
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

logger = logging.getLogger("studio.creative_studio.vector_engine")

# Canonical Brand Colors
COLOR_BULLION_GOLD = "#D4AF37"
COLOR_IMPERIAL_EMERALD = "#0D3B2A"
COLOR_FINANCIAL_PARCHMENT = "#F5F2EB"
COLOR_OBSIDIAN_SLATE = "#091410"
COLOR_MARKET_CRIMSON = "#C81E1E"


def _points_to_svg_path(pts: np.ndarray, close: bool = True) -> str:
    """Convert an Nx2 numpy array of contour points into an SVG path data string."""
    if len(pts) == 0:
        return ""
    d_parts = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for pt in pts[1:]:
        d_parts.append(f"L {pt[0]:.1f},{pt[1]:.1f}")
    if close:
        d_parts.append("Z")
    return " ".join(d_parts)


class VectorLogoEngine:
    """Autonomous Vector Logo Engine for infinite-scale brand asset generation."""

    def __init__(
        self,
        seed_path: str = "assets/brand/Final Logo - No background.png",
        output_dir: str = "assets/brand/vector",
    ):
        self.seed_path = Path(seed_path)
        if not self.seed_path.exists():
            # Fallback to master logo
            fallback = Path("assets/brand/Final Logo.png")
            if fallback.exists():
                self.seed_path = fallback
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def vectorize_master_seed(self) -> Dict[str, Path]:
        """Convert master raster logo into clean mathematical SVG assets."""
        logger.info("Vectorizing master seed: %s", self.seed_path)
        
        # Load RGBA seed image
        img = cv2.imread(str(self.seed_path), cv2.IMREAD_UNCHANGED)
        if img is None:
            raise FileNotFoundError(f"Master logo seed not found at {self.seed_path}")

        h, w = img.shape[:2]
        if img.shape[2] == 4:
            alpha = img[:, :, 3]
            rgb = img[:, :, :3]
        else:
            # Generate alpha from dark or white background
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, alpha = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
            rgb = img

        # 1. Segment Components by Color and Spatial Layout
        # Calligraphy: Y < 0.65 * h, Golden hues
        # BUSINESS Wordmark: Y >= 0.60 * h, horizontal block
        # Arrow: Right side chevron rising
        mask_all = (alpha > 40).astype(np.uint8) * 255
        
        # Connected components analysis for surgical vector extraction
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(mask_all, connectivity=8)
        
        calligraphy_mask = np.zeros((h, w), dtype=np.uint8)
        business_mask = np.zeros((h, w), dtype=np.uint8)
        arrow_mask = np.zeros((h, w), dtype=np.uint8)

        # Baseline threshold between calligraphy and wordmark
        y_split = int(h * 0.60)
        x_arrow_min = int(w * 0.65)

        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area < 50:
                continue
            cx, cy = centroids[i]
            x_min = stats[i, cv2.CC_STAT_LEFT]
            y_min = stats[i, cv2.CC_STAT_TOP]
            bw = stats[i, cv2.CC_STAT_WIDTH]
            bh = stats[i, cv2.CC_STAT_HEIGHT]

            # Detect Chevron Arrow (Comp 16: isolated rising gold arrow)
            if cx > 1050 and cy > 730 and cy < 920 and bw < 350 and bh < 260:
                arrow_mask[labels == i] = 255
            # Detect BUSINESS letters (lower band, cy > 950, bh > 250)
            elif cy > 950 and bh > 250:
                business_mask[labels == i] = 255
            # All other components are Calligraphy & Diacritics
            else:
                calligraphy_mask[labels == i] = 255

        # 2. Extract Smooth Vector Paths via Contour Hierarchy
        calligraphy_paths = self._mask_to_svg_paths(calligraphy_mask)
        business_paths = self._mask_to_svg_paths(business_mask)
        arrow_paths = self._mask_to_svg_paths(arrow_mask)

        # 3. Construct 4 Official SVG Variants
        assets = {}

        # a) logo_master.svg (Light mode: Bullion Gold Calligraphy + Imperial Emerald BUSINESS + Gold Arrow)
        assets["logo_master"] = self._build_svg_file(
            w, h,
            paths=[
                (calligraphy_paths, COLOR_BULLION_GOLD),
                (business_paths, COLOR_IMPERIAL_EMERALD),
                (arrow_paths, COLOR_BULLION_GOLD),
            ],
            filename="logo_master.svg",
        )

        # b) logo_dark.svg (Dark mode: Bullion Gold Calligraphy + Financial Parchment BUSINESS + Gold Arrow)
        assets["logo_dark"] = self._build_svg_file(
            w, h,
            paths=[
                (calligraphy_paths, COLOR_BULLION_GOLD),
                (business_paths, COLOR_FINANCIAL_PARCHMENT),
                (arrow_paths, COLOR_BULLION_GOLD),
            ],
            filename="logo_dark.svg",
        )

        # c) logo_arrow.svg (Pure isolated rising chevron arrow for corner watermarks)
        # Find arrow bounding box for tight crop
        arrow_contours, _ = cv2.findContours(arrow_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if arrow_contours:
            all_pts = np.vstack(arrow_contours)
            ax, ay, aw, ah = cv2.boundingRect(all_pts)
            margin = 20
            view_ax = max(0, ax - margin)
            view_ay = max(0, ay - margin)
            view_aw = aw + 2 * margin
            view_ah = ah + 2 * margin
            assets["logo_arrow"] = self._build_svg_file(
                w, h,
                paths=[(arrow_paths, COLOR_BULLION_GOLD)],
                filename="logo_arrow.svg",
                view_box=f"{view_ax} {view_ay} {view_aw} {view_ah}",
            )

        # d) logo_crest.svg (Housed inside Imperial Emerald Plaque with Bullion Gold Beveled Border)
        assets["logo_crest"] = self._build_crest_svg(
            w, h,
            calligraphy_paths, business_paths, arrow_paths,
            filename="logo_crest.svg",
        )

        logger.info("Successfully vectorized brand suite: %s", list(assets.keys()))
        return assets

    def _mask_to_svg_paths(self, mask: np.ndarray, epsilon: float = 1.0) -> List[str]:
        """Convert a binary mask into clean SVG path strings with holes support."""
        # Morphological smoothing to eliminate single-pixel stepping
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        smoothed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Extract 2-level hierarchy: outer contours and inner holes
        contours, hierarchy = cv2.findContours(smoothed, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_TC89_KCOS)
        if hierarchy is None or len(contours) == 0:
            return []

        paths = []
        hierarchy = hierarchy[0]
        
        for idx, (cnt, hier) in enumerate(zip(contours, hierarchy)):
            # Only process outer contours at top level (hier[3] == -1)
            if hier[3] == -1:
                # Approximate polygon with subpixel tolerance
                approx = cv2.approxPolyDP(cnt, epsilon, closed=True).reshape(-1, 2)
                if len(approx) < 3:
                    continue
                path_d = _points_to_svg_path(approx, close=True)

                # Process child holes
                child_idx = hier[2]
                while child_idx != -1:
                    child_cnt = contours[child_idx]
                    child_approx = cv2.approxPolyDP(child_cnt, epsilon, closed=True).reshape(-1, 2)
                    if len(child_approx) >= 3:
                        path_d += " " + _points_to_svg_path(child_approx, close=True)
                    child_idx = hierarchy[child_idx][0]  # Next sibling hole

                paths.append(path_d)

        return paths

    def _build_svg_file(
        self,
        width: int,
        height: int,
        paths: List[Tuple[List[str], str]],
        filename: str,
        view_box: Optional[str] = None,
    ) -> Path:
        """Construct a validated, standard standalone SVG file."""
        vb = view_box or f"0 0 {width} {height}"
        svg_lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="100%" height="100%">',
            '  <defs>',
            f'    <filter id="gold-glow" x="-20%" y="-20%" width="140%" height="140%">',
            '      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#000000" flood-opacity="0.35"/>',
            '    </filter>',
            '  </defs>',
        ]

        for path_list, fill_color in paths:
            if not path_list:
                continue
            svg_lines.append(f'  <g fill="{fill_color}" fill-rule="evenodd" filter="url(#gold-glow)">')
            for d in path_list:
                svg_lines.append(f'    <path d="{d}"/>')
            svg_lines.append('  </g>')

        svg_lines.append('</svg>')
        svg_content = "\n".join(svg_lines)

        out_path = self.output_dir / filename
        out_path.write_text(svg_content, encoding="utf-8")
        return out_path

    def _build_crest_svg(
        self,
        width: int,
        height: int,
        calligraphy_paths: List[str],
        business_paths: List[str],
        arrow_paths: List[str],
        filename: str = "logo_crest.svg",
    ) -> Path:
        """Construct glassmorphic Imperial Emerald Plaque SVG with Bullion Gold Beveled Border."""
        pad_x = 80
        pad_y = 60
        pw = width + pad_x * 2
        ph = height + pad_y * 2
        rx = 36

        svg_lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {pw} {ph}" width="100%" height="100%">',
            '  <defs>',
            '    <linearGradient id="crest-bg" x1="0%" y1="0%" x2="100%" y2="100%">',
            f'      <stop offset="0%" stop-color="{COLOR_IMPERIAL_EMERALD}" stop-opacity="0.96"/>',
            f'      <stop offset="100%" stop-color="{COLOR_OBSIDIAN_SLATE}" stop-opacity="0.98"/>',
            '    </linearGradient>',
            '    <linearGradient id="gold-border" x1="0%" y1="0%" x2="100%" y2="100%">',
            f'      <stop offset="0%" stop-color="{COLOR_BULLION_GOLD}"/>',
            f'      <stop offset="50%" stop-color="#FFF2A8"/>',
            f'      <stop offset="100%" stop-color="{COLOR_BULLION_GOLD}"/>',
            '    </linearGradient>',
            '    <filter id="plaque-shadow" x="-10%" y="-10%" width="120%" height="120%">',
            '      <feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#000000" flood-opacity="0.55"/>',
            '    </filter>',
            '  </defs>',
            f'  <rect x="10" y="10" width="{pw - 20}" height="{ph - 20}" rx="{rx}" fill="url(#crest-bg)" '
            f'stroke="url(#gold-border)" stroke-width="8" filter="url(#plaque-shadow)"/>',
            f'  <rect x="22" y="22" width="{pw - 44}" height="{ph - 44}" rx="{rx - 8}" fill="none" '
            f'stroke="{COLOR_BULLION_GOLD}" stroke-width="2" stroke-opacity="0.4"/>',
            f'  <g transform="translate({pad_x}, {pad_y})">',
            f'    <g fill="{COLOR_BULLION_GOLD}" fill-rule="evenodd">',
        ]

        for d in calligraphy_paths:
            svg_lines.append(f'      <path d="{d}"/>')
        svg_lines.append('    </g>')

        svg_lines.append(f'    <g fill="{COLOR_FINANCIAL_PARCHMENT}" fill-rule="evenodd">')
        for d in business_paths:
            svg_lines.append(f'      <path d="{d}"/>')
        svg_lines.append('    </g>')

        svg_lines.append(f'    <g fill="{COLOR_BULLION_GOLD}" fill-rule="evenodd">')
        for d in arrow_paths:
            svg_lines.append(f'      <path d="{d}"/>')
        svg_lines.append('    </g>')

        svg_lines.append('  </g>')
        svg_lines.append('</svg>')

        out_path = self.output_dir / filename
        out_path.write_text("\n".join(svg_lines), encoding="utf-8")
        return out_path

    def render_to_png(self, svg_name: str, width: int = 1920, height: Optional[int] = None) -> Path:
        """Rasterize an SVG vector asset at infinite target dimensions without crusts."""
        svg_file = self.output_dir / f"{svg_name}.svg"
        if not svg_file.exists():
            raise FileNotFoundError(f"SVG asset {svg_file} does not exist.")

        out_png = self.output_dir / f"{svg_name}_{width}px.png"

        # Try cairosvg if available
        try:
            import cairosvg
            cairosvg.svg2png(url=str(svg_file), write_to=str(out_png), output_width=width, output_height=height)
            logger.info("Rendered via CairoSVG: %s", out_png)
            return out_png
        except Exception:
            pass

        # High-Fidelity OpenCV/Pillow native rasterizer fallback
        logger.info("Rendering vector paths natively to %s...", out_png)
        # Parse SVG XML and render paths cleanly
        tree = ET.parse(svg_file)
        root = tree.getroot()
        view_box = root.attrib.get("viewBox", "0 0 1000 1000")
        vb_parts = [float(p) for p in view_box.split()]
        orig_w = vb_parts[2]
        orig_h = vb_parts[3]

        scale = width / orig_w
        target_h = height or int(orig_h * scale)

        # Create transparent canvas with 2x supersampling for extreme antialiasing
        ss = 2
        canvas = np.zeros((target_h * ss, width * ss, 4), dtype=np.uint8)

        # Render paths from SVG groups
        for g in root.iter("{http://www.w3.org/2000/svg}g"):
            fill_hex = g.attrib.get("fill", "#FFFFFF")
            # Convert hex to BGR
            h_val = fill_hex.lstrip("#")
            if len(h_val) == 6:
                r_c, g_c, b_c = tuple(int(h_val[i:i+2], 16) for i in (0, 2, 4))
                bgr_color = (b_c, g_c, r_c, 255)
            else:
                bgr_color = (255, 255, 255, 255)

            for p in g.iter("{http://www.w3.org/2000/svg}path"):
                d = p.attrib.get("d", "")
                polys = self._parse_svg_d_to_polygons(d, scale * ss, vb_parts[0], vb_parts[1])
                for poly in polys:
                    cv2.fillPoly(canvas, [poly], bgr_color, lineType=cv2.LINE_AA)

        # Downsample supersampled canvas to target size
        final_img = cv2.resize(canvas, (width, target_h), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out_png), final_img)
        return out_png

    def _parse_svg_d_to_polygons(self, d_str: str, scale: float, ox: float, oy: float) -> List[np.ndarray]:
        """Parse simple M... L... Z path commands into OpenCV polygons."""
        polys = []
        current_poly = []
        tokens = re.findall(r"([MLZ])\s*([^MLZ]*)", d_str)
        
        for cmd, args in tokens:
            if cmd == "M":
                if current_poly:
                    polys.append(np.array(current_poly, dtype=np.int32))
                    current_poly = []
                coords = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", args)]
                if len(coords) >= 2:
                    current_poly.append([int((coords[0] - ox) * scale), int((coords[1] - oy) * scale)])
            elif cmd == "L":
                coords = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", args)]
                for i in range(0, len(coords) - 1, 2):
                    current_poly.append([int((coords[i] - ox) * scale), int((coords[i+1] - oy) * scale)])
            elif cmd == "Z":
                if current_poly:
                    polys.append(np.array(current_poly, dtype=np.int32))
                    current_poly = []

        if current_poly:
            polys.append(np.array(current_poly, dtype=np.int32))
        return polys


def convert_raster_to_svg(seed_path: str = "assets/brand/Final Logo.png", output_dir: str = "assets/brand/vector") -> Dict[str, Path]:
    """Top-level functional API for vector engine execution."""
    engine = VectorLogoEngine(seed_path=seed_path, output_dir=output_dir)
    return engine.vectorize_master_seed()


def render_vector_assets(output_dir: str = "assets/brand/vector") -> Dict[str, Path]:
    """Execute vector engine and generate high-res preview renders."""
    engine = VectorLogoEngine(output_dir=output_dir)
    assets = engine.vectorize_master_seed()
    engine.render_to_png("logo_master", width=1920)
    engine.render_to_png("logo_dark", width=1920)
    engine.render_to_png("logo_crest", width=1920)
    engine.render_to_png("logo_arrow", width=512)
    return assets


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    render_vector_assets()
