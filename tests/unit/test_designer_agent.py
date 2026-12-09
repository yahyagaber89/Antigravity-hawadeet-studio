"""Unit and Integration Tests for Designer Agent & Design Studio (Nano Banana Pro Pipeline)."""

from pathlib import Path
import pytest
from PIL import Image
import numpy as np

from agents.cmo import CMOAgent
from agents.designer_agent import DesignerAgent
from agents.dida import DidaAgent
from core.api_handler import GeminiAPIHandler
from tools.design_studio import (
    apply_finishing_touches,
    nanobanana_generate,
    nanobanana_reference_edit,
    render_arabic_typography,
    safe_arabic_text,
)


@pytest.fixture
def test_handler():
    return GeminiAPIHandler(test_mode=True)


def test_nanobanana_generate_4k_and_carousel(tmp_path, test_handler):
    """Test Stage 1: nanobanana_generate for both 16:9 Pro and 4:5 Flash carousel drafts."""
    # 1. 16:9 Nano Banana Pro scene
    out_16_9 = tmp_path / "test_scene_16_9.png"
    res_1 = nanobanana_generate(
        prompt="Cinematic luxury corporate set for Slack NYSE, dark moody lighting",
        model="gemini-3-pro-image",
        width=1920,
        height=1080,
        output_path=str(out_16_9),
        api_handler=test_handler,
    )
    assert Path(res_1).exists()
    img_1 = Image.open(res_1)
    assert img_1.size == (1920, 1080)

    # 2. 4:5 Nano Banana 2 Carousel draft
    out_4_5 = tmp_path / "test_carousel_4_5.png"
    res_2 = nanobanana_generate(
        prompt="LinkedIn carousel slide 1, executive dark slate background",
        model="gemini-3.1-flash-image",
        width=1080,
        height=1350,
        output_path=str(out_4_5),
        api_handler=test_handler,
    )
    assert Path(res_2).exists()
    img_2 = Image.open(res_2)
    assert img_2.size == (1080, 1350)


def test_nanobanana_reference_edit_and_compositing(tmp_path, test_handler):
    """Test Stage 2: Character-consistent relighting & compositing from assets/yahya_portraits/."""
    # Create base plate
    base_file = tmp_path / "base_plate.png"
    base_img = Image.new("RGBA", (1920, 1080), (15, 23, 42, 255))
    base_img.save(base_file)

    out_comp = tmp_path / "founder_composite.png"
    res = nanobanana_reference_edit(
        base_image=str(base_file),
        reference_portrait_path="assets/yahya_portraits/dr_yahya_clean_cutout.png",
        lighting_prompt="Executive chiaroscuro, 5600K key light, subtle amber rim",
        output_path=str(out_comp),
        host_position="right",
        api_handler=test_handler,
    )
    assert Path(res).exists()
    comp_img = Image.open(res)
    assert comp_img.size == (1920, 1080)


def test_render_arabic_typography(tmp_path):
    """Test Stage 3: Arabic typography vector layer with drop shadows and proper shaping."""
    out_typo = tmp_path / "arabic_typo.png"
    typo_img = render_arabic_typography(
        title="مكنوش عارفين ان معاهم الحل",
        subtitle="حدوتة SLACK",
        badge_text="أثير الأعمـال | ATHEER",
        canvas_size=(1920, 1080),
        font_title="segoeuib.ttf",
        font_subtitle="tahomabd.ttf",
        output_path=str(out_typo),
    )
    assert Path(out_typo).exists()
    assert typo_img.size == (1920, 1080)
    assert typo_img.mode == "RGBA"

    # Verify Arabic shaping helper
    reshaped = safe_arabic_text("حواديت بيزنس")
    assert len(reshaped) > 0


def test_apply_finishing_touches(tmp_path):
    """Test Stage 4: 1px alpha choke, filmic S-curve contrast, Teal/Gold, and 1.5% grain."""
    base = Image.new("RGBA", (1920, 1080), (20, 30, 50, 255))
    # Create a test subject layer with transparent edge
    sub = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    sub_arr = np.zeros((1080, 1920, 4), dtype=np.uint8)
    sub_arr[200:800, 1000:1600] = [200, 180, 160, 255]
    sub = Image.fromarray(sub_arr)

    out_master = tmp_path / "master_test_grade.jpg"
    res = apply_finishing_touches(
        base_layer=base,
        subject_layer=sub,
        choke_pixels=1,
        apply_s_curve=True,
        apply_teal_gold=True,
        noise_intensity=0.015,
        output_path=str(out_master),
    )
    assert Path(res).exists()
    master_img = Image.open(res)
    assert master_img.size == (1920, 1080)


def test_designer_agent_youtube_and_linkedin(tmp_path, test_handler):
    """Test DesignerAgent generating YouTube A/B variants and 5-slide LinkedIn carousel."""
    agent = DesignerAgent(api_handler=test_handler)

    # 1. YouTube Thumbnails A/B
    out_thumbs = tmp_path / "thumbnails"
    thumbs = agent.generate_youtube_thumbnails(
        topic="حدوتة SLACK",
        script_data={
            "title": "مكنوش عارفين ان معاهم الحل",
            "subtitle": "حدوتة SLACK",
        },
        output_dir=str(out_thumbs),
    )
    assert "variant_a" in thumbs
    assert "variant_b" in thumbs
    assert Path(thumbs["variant_a"]).exists()
    assert Path(thumbs["variant_b"]).exists()

    # 2. LinkedIn Carousel (7-Slide English Executive Strategy Playbook)
    out_carousel = tmp_path / "carousel"
    slides = agent.generate_linkedin_carousel(
        topic="فخ اقتصاديات الوحدة",
        output_dir=str(out_carousel),
    )
    assert len(slides) == 7
    for s_path in slides:
        assert Path(s_path).exists()
        img = Image.open(s_path)
        assert img.size == (1080, 1350)  # 4:5 ratio

    # 3. Dispatch previews to CEO via Dida
    dispatch_res = agent.dispatch_previews_to_ceo(
        thumbnail_paths=thumbs,
        carousel_paths=slides,
        topic="حدوتة SLACK",
    )
    assert "thumbnails" in dispatch_res
    assert "carousel" in dispatch_res


def test_cmo_linkage_and_dida_approval(tmp_path, test_handler):
    """Test requirement 3: Linking CMOAgent approval to DesignerAgent and Dida dispatch."""
    dida = DidaAgent(api_handler=test_handler)
    designer = DesignerAgent(api_handler=test_handler, dida_agent=dida)
    cmo = CMOAgent(api_handler=test_handler, designer_agent=designer)

    # 1. Write marketing calendar
    cal_file = tmp_path / "marketing_calendar.json"
    mock_script = {
        "title": "مكنوش عارفين ان معاهم الحل | حدوتة SLACK",
        "blocks": [{"block_id": 1, "text": "تحليل صفقة الاستحواذ التاريخية"}],
    }
    cmo.write_marketing_calendar(mock_script, output_path=str(cal_file))
    assert cal_file.exists()

    # 2. Approve marketing calendar -> Automatically triggers DesignerAgent
    approval_result = cmo.approve_marketing_calendar(
        calendar_path=str(cal_file),
        script_data=mock_script,
        notify_telegram=True,
    )
    assert approval_result["status"] == "approved"
    assert "variant_a" in approval_result["thumbnails"]
    assert "variant_b" in approval_result["thumbnails"]
    assert len(approval_result["carousel_slides"]) == 7

    # 3. Test natural language approval command parsing in Dida
    cmd = dida.parse_natural_language_command("يا ديدا اعتمد خطة التسويق والكالندر")
    assert cmd.target_agent == "CMO"
    assert cmd.action == "TRIGGER_PIPELINE"
    assert cmd.payload_parameters.get("pipeline") == "APPROVE_MARKETING_CALENDAR"

    # 4. Test execution dispatch
    success, reply = dida.execute_routing_command(cmd)
    assert success is True
    assert "تم اعتماد الخطة التسويقية" in reply



def test_render_benchmark_concept_thumbnail_brand_locked(tmp_path):
    """Verify strict brand palette and (1920, 1080) output across all 3 Golden-Ratio banner geometries."""
    from PIL import Image
    from tools.design_studio import render_benchmark_concept_thumbnail

    # Create lightweight transparent RGBA portrait & logo fixture
    portrait_p = tmp_path / "cutout.png"
    p_im = Image.new("RGBA", (320, 640), (0, 0, 0, 0))
    for y in range(60, 640):
        for x in range(40, 280):
            p_im.putpixel((x, y), (45, 55, 65, 255))
    p_im.save(portrait_p, "PNG")

    logo_p = tmp_path / "logo.png"
    Image.new("RGBA", (240, 80), (212, 175, 55, 255)).save(logo_p, "PNG")

    concepts = [
        {
            "archetype_id": 2,
            "layout_geometry": "forensic_metric_banner",
            "midground_element": {
                "hero_text": "$250K",
                "sublabel": "HONDA NEAR-BANKRUPTCY BUDGET",
                "entities": ["HONDA", "50% SHARE"],
                "left_status": "FAILED",
                "right_status": "50% MARKET",
                "trend_dir": "crash_to_rally",
            },
            "hook_arabic": "صدفة أنقذت هوندا!",
            "highlight_word": "أنقذت",
        },
        {
            "archetype_id": 7,
            "layout_geometry": "split_comparison_arena",
            "midground_element": {
                "hero_text": "DELIBERATE VS EMERGENT",
                "sublabel": "PLAN VS REALITY",
                "entities": ["DELIBERATE PLAN (305cc)", "EMERGENT PIVOT (50cc)"],
                "left_status": "FAILED",
                "right_status": "50% MARKET",
                "trend_dir": "crash_to_rally",
            },
            "hook_arabic": "وهم الخطة المثالية",
            "highlight_word": "المثالية",
        },
        {
            "archetype_id": 9,
            "layout_geometry": "crisis_turnaround_banner",
            "midground_element": {
                "hero_text": "1959 vs 1975",
                "sublabel": "NEAR BANKRUPTCY TO 50% SHARE",
                "entities": ["NEAR CRASH", "GLOBAL #1"],
                "left_status": "CRASH",
                "right_status": "50% MARKET",
                "trend_dir": "crash_to_rally",
            },
            "hook_arabic": "غلطة بمليارات!",
            "highlight_word": "بمليارات!",
        },
    ]

    for idx, concept in enumerate(concepts, 1):
        out_jpg = tmp_path / f"concept_{idx}.jpg"
        rendered = render_benchmark_concept_thumbnail(
            concept=concept,
            portrait_pointing_path=str(portrait_p),
            portrait_direct_path=str(portrait_p),
            output_path=str(out_jpg),
            logo_path=str(logo_p),
        )
        assert Path(rendered).exists()
        with Image.open(rendered) as im:
            assert im.size == (1920, 1080)
            # Bottom-left corner stays inside dark Obsidian/Emerald studio range (no cyan/orange casts)
            r, g, b = im.getpixel((12, 1068))
            assert r < 45 and b < 45 and g >= r


def test_playwright_thumbnail_html_enforces_44px_minimum():
    """Verify Playwright HTML5 4-Z-Plane Compositor enforces typography hierarchy & Z0-Z3 markers across Treatments A/B/C."""
    import re
    from tools.design_studio import (
        _build_benchmark_thumbnail_html,
        _compact_arena_label,
        _compact_hero_metric,
    )

    assert _compact_hero_metric("$250,000", "forensic_metric_banner") == "$250K"
    assert _compact_hero_metric("1959 vs 1975", "crisis_turnaround_banner") == "1959 → 1975"
    assert _compact_arena_label("DELIBERATE PLAN (305cc)", "PLAN") == "305cc PLAN"
    assert _compact_arena_label("EMERGENT PIVOT (50cc)", "PIVOT") == "50cc PIVOT"

    specs = [
        ("forensic_metric_banner", "A", "$250K", "HONDA 1959", ["HONDA", "50% MARKET"], "بـ 250 ألف دولار", "دولار"),
        ("split_comparison_arena", "B", "305cc", "PLAN VS PIVOT", ["DELIBERATE PLAN (305cc)", "EMERGENT PIVOT (50cc)"], "خطة بالمليارات..", "بالمليارات.."),
        ("crisis_turnaround_banner", "C", "1959", "CLASSIFIED // 1959", ["NEAR CRASH", "GLOBAL #1"], "السر المخفي", "المخفي"),
    ]
    for geom, trt, h_txt, sub_txt, ents, hook, hl in specs:
        html_doc = _build_benchmark_thumbnail_html(
            geom=geom,
            concept={
                "episode_topic": "Honda 1959",
                "typography_treatment": trt,
                "tracking_subtitle": "TOKYO 1959 // THE IMPOSSIBLE PIVOT",
                "badge_text": "305cc FAILED BET",
                "z_plane_layout": {"z1_midground_text": h_txt},
            },
            hero_text=h_txt,
            sublabel=sub_txt,
            entities=ents,
            right_status="50% US MARKET",
            hook_ar=hook,
            highlight_word=hl,
            cutout_uri="",
            cutout_x=1120,
            cutout_w=600,
            cutout_h=1015,
            logo_uri="",
            font_black_uri="",
            font_bold_uri="",
            style_overrides={"midground_offset_x": -140, "midground_offset_y": -20},
        )
        # Validate Z0-Z3 architectural markers
        assert "z0-subject-photo" in html_doc
        assert "z1-midground" in html_doc
        assert "z2-bottom-vignette" in html_doc
        assert "story-metric-pill" not in html_doc
        assert "fluted-glass-pill" not in html_doc
        m_z1_left = re.search(r"\.z1-midground\s*\{[^}]*left\s*:\s*(-?\d+)px", html_doc)
        assert m_z1_left and 480 <= int(m_z1_left.group(1)) <= 820, (
            f"Z1 left offset out of [480, 820]px band: {m_z1_left and m_z1_left.group(1)}"
        )
        if trt == "A":
            assert "tracking-subtitle" in html_doc
            assert "letter-spacing: 10px" in html_doc
        elif trt == "B":
            assert "skewed-ribbon" in html_doc
            m_rib_fs = re.search(r'ar-row ar-row-clean"\s+style="font-size:(\d+)px;', html_doc)
            assert m_rib_fs and 96 <= int(m_rib_fs.group(1)) <= 156, (
                f"Expected direct 96-156px font override on ar-row-clean ribbon row, got {m_rib_fs}"
            )
        elif trt == "C":
            assert "archival-slab" in html_doc
            assert "archival-slab-wrap" in html_doc
            assert "slab-paper-noise" in html_doc
            assert "paper-roughness" in html_doc

        # Validate CSS font-size bounds: .tracking-subtitle is 30px; all other text elements are >= 48px
        sans_tracking = re.sub(r"\.tracking-subtitle\s*\{[^}]*\}", "", html_doc)
        sizes = [int(s) for s in re.findall(r"font-size\s*:\s*(\d+)px", sans_tracking)]
        assert sizes and min(sizes) >= 48, f"Found sub-48px non-subtitle font size in {geom} ({trt}): {sizes}"
        assert max(sizes) >= 160
        if trt == "A":
            m_sub = re.search(r"\.tracking-subtitle\s*\{[^}]*font-size\s*:\s*(\d+)px", html_doc)
            assert m_sub and int(m_sub.group(1)) >= 28


def test_art_director_brain_ideate_visual_concepts(test_handler):
    """Verify ArtDirectorBrain generates 3 laterally divergent Z-depth concepts covering Treatments A, B, and C."""
    from tools.creative_studio.art_director_brain import ArtDirectorBrain

    brain = ArtDirectorBrain(api_handler=test_handler)
    concepts = brain.ideate_visual_concepts(
        topic="Honda 1959 US Motorcycle Entry",
        script_summary="Soichiro Honda entered the US with $250K aiming big bikes, then pivoted to 50cc Super Cub.",
    )
    assert len(concepts) == 3
    treatments = {str(c.get("typography_treatment")).upper() for c in concepts}
    assert treatments == {"TREATMENT_A", "TREATMENT_B", "TREATMENT_C"}
    for c in concepts:
        assert c.get("visual_metaphor")
        assert isinstance(c.get("wikimedia_photo_queries"), list) and len(c["wikimedia_photo_queries"]) >= 1
        assert c.get("z_plane_layout", {}).get("z1_midground_text")
        assert c.get("hook_arabic")


def test_asset_hunter_fetch_high_res_subject_photos():
    """Verify AssetHunter returns >= 900px valid raster subject photo fallback paths cleanly under offline tests."""
    from tools.creative_studio.asset_hunter import AssetHunter

    assert AssetHunter._is_relevant_subject_title("File:Sepilok Sabah Bornean Sun Bear Conservation.jpg", "Honda", "Honda Super Cub") is False
    assert AssetHunter._is_relevant_subject_title("File:Honda Super Cub C100.jpg", "Honda", "Honda Super Cub") is True

    hunter = AssetHunter()
    photos = hunter.fetch_high_res_subject_photos(
        queries=["Honda CB72 Dream", "Honda Super Cub 50"],
        topic="Honda 1959",
        min_width=900,
        max_photos=3,
    )
    assert len(photos) >= 1
    for p in photos:
        fp = Path(p)
        assert fp.exists()
        with Image.open(fp) as im:
            assert im.size[0] >= 900
            assert im.size[1] >= 500


def test_five_agent_creative_agency_pipeline_no_rembg(tmp_path, test_handler, monkeypatch):
    """Verify the 5-Agent Creative Agency renders 3 full-bleed 1920x1080 thumbnails without invoking rembg."""
    import sys
    import numpy as np

    # Enforce hard ban on rembg during the 5-agent agency pipeline
    monkeypatch.setitem(sys.modules, "rembg", None)

    archival_dir = Path("assets/archival")
    before_cutouts = set(archival_dir.glob("*_cutout.png")) if archival_dir.exists() else set()

    designer = DesignerAgent(api_handler=test_handler)
    blueprint = {
        "episode_topic": "كيف غزت هوندا أمريكا سنة ١٩٥٩",
        "script_summary": "قصة دخول هوندا السوق الأمريكي 1959 وصدمة الدراجة 50cc",
    }
    out_dir = tmp_path / "agency_out"
    rendered = designer.render_benchmark_concepts(
        blueprint=blueprint,
        output_dir=str(out_dir),
    )

    assert len(rendered) == 3
    for geom_key in ("forensic_metric_banner", "split_comparison_arena", "crisis_turnaround_banner"):
        assert geom_key in rendered
        thumb_path = Path(rendered[geom_key])
        assert thumb_path.exists()
        assert thumb_path.stat().st_size > 20000
        with Image.open(thumb_path) as im:
            assert im.size == (1920, 1080)
            arr = np.asarray(im.convert("RGB"), dtype=np.float32)
            left_half = arr[:, :1050, :]
            assert float(left_half.std()) > 18.0

    concepts = blueprint.get("thumbnail_concepts") or []
    assert len(concepts) == 3
    for idx, c in enumerate(concepts):
        assert (out_dir / f"flux_scene_{idx + 1}.jpg").exists()
        assert c.get("z0_source")
        assert c.get("subject_photo_path") and Path(c["subject_photo_path"]).exists()
        assert c.get("color_palette", {}).get("bg") == "#06150F"
        reflexion = c.get("art_director_reflexion") or {}
        assert reflexion.get("verdict") in ("PASS", "FAIL")
        assert reflexion.get("is_floating_sticker") is False
        assert float(reflexion.get("average_score", 0.0)) >= 1.0

    # Ensure temporary compositor intermediates are cleaned up
    assert list(out_dir.glob(".draft_comp_*.png")) == []

    # Ensure zero new rembg cutouts were emitted into assets/archival/
    after_cutouts = set(archival_dir.glob("*_cutout.png")) if archival_dir.exists() else set()
    assert after_cutouts == before_cutouts


def test_phase3_narrative_conflict_no_overcrop_and_critic_gates(tmp_path, test_handler):
    """Verify Phase 3 story-conflict prompts (ban plain walls/macro), <=1.05x/<=90px gentle pan, and critic bounds."""
    import numpy as np
    from PIL import ImageDraw
    from studio.creative_agency import (
        AgencyArtCriticAgent,
        CreativeDirectorAgent,
        OpticalCompositorAgent,
        ScenePainterAgent,
    )
    from tools.package_season0_episode import build_7day_launch_calendar

    # 1) CreativeDirectorAgent enforces unmanned wide story conflict across Honda, Nokia, Southwest, Slack
    cd = CreativeDirectorAgent(api_handler=test_handler)
    for topic_str in (
        "كيف غزت هوندا أمريكا سنة ١٩٥٩",
        "Nokia collapse 2007 smartphone strategy",
        "Southwest Airlines 10 minute turnaround 1971",
        "Slack pivot from failed video game $27.7B",
    ):
        concepts = cd.direct_concepts(topic_str)
        assert len(concepts) == 3
        for c in concepts:
            prompt_low = str(c.get("scene_environment_prompt") or "").lower()
            assert "unmanned" in prompt_low
            assert "no people" in prompt_low
            assert "medium-wide" in prompt_low or "movie poster" in prompt_low
            assert "macro hero shot" not in prompt_low
            assert "plain wall" not in prompt_low
            assert "empty garage" not in prompt_low
            assert "wooden door" not in prompt_low
            assert cd._is_valid_full_bleed_prompt(str(c.get("scene_environment_prompt") or "")) is True

    # Prompt validator rejects riders AND boring wall/macro snapshots
    assert cd._is_valid_full_bleed_prompt("Cinematic 35mm movie still of a helmeted rider on a red motorcycle in Los Angeles street at night") is False
    assert cd._is_valid_full_bleed_prompt("Close-up macro hero shot of an unmanned red moped parked against a wooden door in an empty garage") is False
    assert cd._is_valid_full_bleed_prompt("Medium-wide 35mm cinematic movie poster scene showing a dramatic visual story conflict on a rainy neon boulevard, unmanned, no people") is True

    # 2) ScenePainterAgent keeps wide cinematic scene intact (zoom <= 1.05, vertical pan <= 90px)
    raw_plate = Image.new("RGB", (1920, 1080), (14, 18, 15))
    draw = ImageDraw.Draw(raw_plate)
    draw.rectangle([260, 660, 780, 990], fill=(215, 38, 28), outline=(250, 200, 120), width=6)
    raw_path = tmp_path / "low_hero_wide_plate.jpg"
    raw_plate.save(raw_path, format="JPEG", quality=94)

    _, auto_meta = ScenePainterAgent._reframe_hero_to_upper_left(raw_plate)
    assert auto_meta["reframed"] is True
    assert auto_meta["zoom"] <= 1.05
    assert auto_meta["shift_up"] <= 90
    assert auto_meta["shift_left"] == 0

    _, clamped_meta = ScenePainterAgent._reframe_hero_to_upper_left(
        raw_plate,
        shift_up_px=280,
        shift_left_px=240,
        zoom_factor=1.35,
    )
    assert clamped_meta["shift_up"] <= 90
    assert clamped_meta["shift_left"] <= 60
    assert clamped_meta["zoom"] <= 1.05

    # Normal upper/mid-left story framing (cy <= 640) leaves the full wide frame 100% untouched
    mid_plate = Image.new("RGB", (1920, 1080), (14, 18, 15))
    ImageDraw.Draw(mid_plate).rectangle([260, 320, 780, 680], fill=(215, 38, 28), outline=(250, 200, 120), width=6)
    _, untouched_meta = ScenePainterAgent._reframe_hero_to_upper_left(mid_plate)
    assert untouched_meta["reframed"] is False
    assert untouched_meta["zoom"] == 1.0

    # 3) AgencyArtCriticAgent catches empty upper-left / low hero while respecting <= 1.05x / <= 90px bounds
    verdict = AgencyArtCriticAgent._local_structural_audit(raw_path, scene_plate_path=raw_path)
    assert verdict["verdict"] == "FAIL"
    assert verdict["average_score"] < 8.5
    comp_adj = verdict.get("compositor_adjustments") or {}
    assert 0 < comp_adj.get("reframe_shift_up_px", 0) <= 90
    assert 1.0 <= comp_adj.get("zoom_factor", 1.0) <= 1.05

    # 4) OpticalCompositorAgent applies gentle pan cleanly & outputs 1920x1080
    comp_out = tmp_path / "phase3_comp.png"
    OpticalCompositorAgent().composite_scene_and_host(
        scene_path=raw_path,
        host_cutout_path=None,
        output_path=comp_out,
        scene_grade_params=comp_adj,
    )
    assert comp_out.exists()
    with Image.open(comp_out) as out_im:
        assert out_im.size == (1920, 1080)

    # 5) Verify 7-Day Multi-Platform Launch Calendar generator
    cal = build_7day_launch_calendar(
        {"topic_hint": "Nokia"},
        {"episode_topic": "Nokia", "youtube_titles": ["انهيار نوكيا"], "shorts_extraction_plan": []},
    )
    assert len(cal) == 7
    assert cal[0]["platform"].startswith("YouTube")


def test_autonomous_director_harvester_stylizer_and_mobile_squint(tmp_path, monkeypatch, test_handler):
    """Verify zero-hardcoding 3-stage creative director, FrameHarvesterAgent, PortraitStylizerAgent HDR relight,
    Optical Block Justification typography, and 168x94 Mobile Squint Critic checks."""
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw
    from studio.creative_agency import (
        AgencyArtCriticAgent,
        ArabicTypographerAgent,
        CreativeDirectorAgent,
        FrameHarvesterAgent,
        PortraitStylizerAgent,
    )

    # 1) CreativeDirectorAgent works autonomously on completely novel, unseen episode topics
    cd = CreativeDirectorAgent(api_handler=test_handler)
    novel_concepts = cd.design_concepts(
        episode_topic="Airbnb 2008 Election Cereal Box Pivot — $40K Debt Rescue",
        script_summary="Founders pivoted from selling breakfast cereal boxes to raise $40k during the financial crash.",
    )
    assert len(novel_concepts) == 3
    lenses = [c.get("visual_lens") for c in novel_concepts]
    assert lenses == [
        "scale_power_inversion",
        "forensic_point_of_failure",
        "empire_transformation",
    ]
    for c in novel_concepts:
        p_low = str(c.get("scene_environment_prompt") or "").lower()
        assert "left 52%" in p_low
        assert "right 45%" in p_low and "#050d0a" in p_low
        assert "honda" not in p_low and "nokia" not in p_low and "slack" not in p_low
        retouch = c.get("portrait_retouch_directive") or {}
        assert len(retouch.get("key_light_rgb") or []) == 3
        assert len(retouch.get("rim_light_rgb") or []) == 3
        assert 0.60 <= float(retouch.get("hdr_drama_strength") or 0.0) <= 0.95
        assert retouch.get("expression_archetype") in (
            "shock_paradox",
            "forensic_point",
            "authority_direct",
        )

    # 2) FrameHarvesterAgent discovery handles missing/permission-blocked dirs & empty videos gracefully with fallback
    harvester = FrameHarvesterAgent(channel_videos_dir=tmp_path / "nonexistent_videos")
    res_fb = harvester.harvest_top_poses(output_dir=tmp_path / "out_fb", episode_topic="Novel Startup")
    assert len(res_fb.get("pose_list") or []) == 3
    assert set(res_fb["poses"].keys()) == {"shock_paradox", "forensic_point", "authority_direct"}

    # Build a synthetic transparent portrait PNG + Left-52%-lit scene plate for PortraitStylizerAgent
    cutout_path = tmp_path / "host_cutout.png"
    rgba = np.zeros((420, 320, 4), dtype=np.uint8)
    # Torso (y >= 245, lower black shirt) + Head/Face oval (y=50..235)
    cv2.ellipse(rgba, (160, 145), (68, 86), 0, 0, 360, (148, 175, 205, 255), -1)  # BGR + alpha=255
    cv2.rectangle(rgba, (72, 240), (248, 415), (28, 30, 32, 255), -1)
    # Eyes + brow detail
    cv2.circle(rgba, (135, 130), 10, (45, 50, 55, 255), -1)
    cv2.circle(rgba, (185, 130), 10, (45, 50, 55, 255), -1)
    cv2.circle(rgba, (135, 130), 3, (235, 235, 235, 255), -1)
    cv2.circle(rgba, (185, 130), 3, (235, 235, 235, 255), -1)
    cv2.imwrite(str(cutout_path), rgba)

    plate_path = tmp_path / "scene_plate.jpg"
    plate_bgr = np.zeros((1080, 1920, 3), dtype=np.uint8)
    plate_bgr[:, :980] = (50, 180, 250)  # warm amber-gold dramatic left 52% lighting
    plate_bgr[:, 1060:] = (10, 13, 5)    # #050D0A dark right 45%
    cv2.imwrite(str(plate_path), plate_bgr)

    stylized_out = tmp_path / "stylized_hosts" / "stylized_pose_1.png"
    stylizer = PortraitStylizerAgent()
    ret_path = stylizer.stylize_and_relight_portrait(
        cutout_rgba_path=cutout_path,
        retouch_directive=novel_concepts[0]["portrait_retouch_directive"],
        scene_plate_path=plate_path,
        out_path=stylized_out,
    )
    assert Path(ret_path).exists()
    out_bgra = cv2.imread(str(stylized_out), cv2.IMREAD_UNCHANGED)
    assert out_bgra is not None and out_bgra.shape == (420, 320, 4)
    # Verify exterior alpha stays transparent and left-illuminated face side is brighter than far-right shadow side
    assert int(out_bgra[10, 10, 3]) == 0
    left_face_mean = float(out_bgra[120:175, 105:130, :3].mean())
    right_face_mean = float(out_bgra[120:175, 190:215, :3].mean())
    assert left_face_mean > right_face_mean

    # 3) Optical Block Justification calibrates Line 1 and Line 2 inside [145, 205]px
    row_html, row_sizes = ArabicTypographerAgent.compute_optical_block_justification(
        hook_ar="فشل الخطة والمفاجأة الكبرى",
        highlight_word="المفاجأة",
        target_block_width_px=860,
        min_px=145,
        max_px=205,
    )
    assert "opt-block-row" in row_html
    assert len(row_sizes) >= 1
    assert all(145 <= sz <= 205 for sz in row_sizes)

    # 4) AgencyArtCriticAgent 168x94 mobile squint check passes high contrast & flags dark muted text
    crisp_thumb = tmp_path / "crisp_thumb.png"
    im = Image.new("RGB", (1920, 1080), (5, 13, 10))
    d = ImageDraw.Draw(im)
    # Dramatic left 52% scene texture
    for gx in range(40, 940, 95):
        d.rectangle([gx, 120, gx + 55, 520], fill=(235, 175, 58), outline=(255, 240, 190), width=4)
    # High contrast mobile legible block at bottom-left y=620..980
    d.rectangle([70, 620, 900, 980], fill=(6, 10, 8))
    d.rectangle([120, 660, 840, 920], fill=(255, 255, 255))
    # Bright expressive host bust on right
    d.ellipse([1300, 180, 1720, 680], fill=(225, 185, 155), outline=(255, 210, 140), width=6)
    im.save(crisp_thumb)
    squint_ok = AgencyArtCriticAgent._local_structural_audit(crisp_thumb, stylized_portrait_path=stylized_out)
    assert float(squint_ok.get("mobile_typo_contrast", 0.0)) >= 8.5
    assert squint_ok["verdict"] == "PASS"

    muted_thumb = tmp_path / "muted_thumb.png"
    im_muted = im.copy()
    dm = ImageDraw.Draw(im_muted)
    dm.rectangle([70, 600, 960, 1020], fill=(18, 22, 20))
    dm.rectangle([140, 680, 820, 880], fill=(34, 38, 36))  # low contrast dark gray text on dark gray bg
    im_muted.save(muted_thumb)
    squint_low = AgencyArtCriticAgent._local_structural_audit(muted_thumb, stylized_portrait_path=stylized_out)
    assert float(squint_low.get("mobile_typo_contrast", 99.0)) < 8.5
    assert squint_low["verdict"] == "FAIL"







def test_creative_director_bans_standalone_vehicles_and_devices():
    from studio.creative_agency.creative_director import CreativeDirectorAgent

    assert CreativeDirectorAgent._is_valid_full_bleed_prompt(
        "Medium-wide 35mm shot of a red motorcycle parked outside a brick warehouse, unmanned, no people"
    ) is False
    assert CreativeDirectorAgent._is_valid_full_bleed_prompt(
        "Medium-wide 35mm shot of a parked sports car outside an office building, unmanned, no people"
    ) is False
    assert CreativeDirectorAgent._is_valid_full_bleed_prompt(
        "Medium-wide 35mm shot of an airplane parked on rainy tarmac, unmanned, no people"
    ) is False
    assert CreativeDirectorAgent._is_valid_full_bleed_prompt(
        "Medium-wide 35mm shot of a cracked smartphone lying on a marble desk, unmanned, no people"
    ) is False
    assert CreativeDirectorAgent._is_valid_full_bleed_prompt(
        "Medium-wide 35mm documentary darkroom investigation desk covered with declassified 1959 corporate memos, shredded financial ledgers, silver-gelatin archival newspaper clippings connected by crimson investigation yarn, moody chiaroscuro tungsten spotlight, unmanned, no people"
    ) is True

    director = CreativeDirectorAgent()
    concepts = director.design_concepts(
        "Honda Secret 1959 Los Angeles Gamble",
        "In 1959 Honda executives arrived in Los Angeles with almost zero cash while Detroit automakers laughed off every memo.",
    )
    assert isinstance(concepts, list) and len(concepts) >= 3
    for concept in concepts[:3]:
        prompt = concept.get("scene_environment_prompt") or concept.get("nano_banana_pro_prompt") or ""
        assert prompt
        assert CreativeDirectorAgent._has_banned_standalone_vehicle_or_device(prompt) is False
        assert CreativeDirectorAgent._is_valid_full_bleed_prompt(prompt) is True


def test_portrait_stylizer_green_despill_superres_and_hybrid_retouch(tmp_path):
    import cv2
    import numpy as np
    from studio.creative_agency.portrait_stylizer import PortraitStylizerAgent

    # Build a synthetic low-res RGBA cutout (220x180) with heavy bright-green outer halo
    cutout = np.zeros((220, 180, 4), dtype=np.uint8)
    cv2.ellipse(cutout, (90, 95), (52, 72), 0, 0, 360, (20, 245, 25, 230), -1)  # Green spill rim
    cv2.ellipse(cutout, (90, 95), (46, 66), 0, 0, 360, (145, 180, 220, 255), -1)  # Skin/torso interior
    cv2.circle(cutout, (90, 62), (24), (155, 190, 230, 255), -1)
    cutout_path = tmp_path / "lowres_cutout.png"
    cv2.imwrite(str(cutout_path), cutout)

    stylizer = PortraitStylizerAgent()
    out_superres = tmp_path / "stylized_superres.png"
    res_path = stylizer.stylize_and_relight_portrait(
        cutout_rgba_path=str(cutout_path),
        retouch_directive={"rim_light_rgb": [255, 200, 120]},
        scene_plate_path=None,
        out_path=str(out_superres),
        pose_archetype="shock_paradox",
        force_superres=True,
    )
    assert Path(res_path).exists()
    out_img = cv2.imread(str(out_superres), cv2.IMREAD_UNCHANGED)
    assert out_img is not None and out_img.shape[2] == 4
    # Must upscale low-res portrait beyond input dimensions
    assert out_img.shape[0] > 220 and out_img.shape[1] > 180

    # Verify outer 6px edge has green channel clamped <= max(R, B) + 8
    alpha = out_img[:, :, 3]
    fg_mask = (alpha > 16).astype(np.uint8)
    dist = cv2.distanceTransform(fg_mask, cv2.DIST_L2, 5)
    rim_band = (fg_mask > 0) & (dist <= 5.5)
    assert np.any(rim_band)
    b, g, r = out_img[:, :, 0][rim_band], out_img[:, :, 1][rim_band], out_img[:, :, 2][rim_band]
    assert int(np.max(g.astype(np.int16) - np.maximum(r, b).astype(np.int16))) <= 8

    out_hybrid = tmp_path / "stylized_hybrid.png"
    hybrid_out = stylizer.hybrid_studio_retouch(
        pose_archetype="forensic_point",
        retouch_directive={"rim_light_rgb": [255, 210, 140]},
        scene_plate_path=None,
        out_path=str(out_hybrid),
        harvested_cutout_path=str(cutout_path),
    )
    assert Path(hybrid_out).exists()
    hyb_img = cv2.imread(str(out_hybrid), cv2.IMREAD_UNCHANGED)
    assert hyb_img is not None and hyb_img.shape[0] >= 500 and hyb_img.shape[2] == 4


def test_scene_painter_documentary_mystery_collage_and_critic_gate(tmp_path):
    import cv2
    import numpy as np
    from studio.creative_agency.art_critic import AgencyArtCriticAgent
    from studio.creative_agency.scene_painter import ScenePainterAgent

    inserts_dir = tmp_path / "E99 inserts"
    inserts_dir.mkdir(parents=True, exist_ok=True)
    filenames = [
        "Founding_Team_1959.jpg",
        "Boardroom_Memo_Confidential.jpg",
        "Wall_Street_News_Headline.jpg",
    ]
    sample_paths = []
    for idx, fname in enumerate(filenames):
        card = np.full((520, 740, 3), 210 - idx * 15, dtype=np.uint8)
        cv2.rectangle(card, (40, 40), (700, 480), (45, 50, 55), 4)
        cv2.putText(card, f"EXHIBIT {idx + 1}", (80, 260), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (25, 25, 30), 4)
        fpath = inserts_dir / fname
        cv2.imwrite(str(fpath), card)
        sample_paths.append(str(fpath))

    backdrop = np.full((1080, 1920, 3), (12, 16, 10), dtype=np.uint8)
    backdrop_path = tmp_path / "backdrop.jpg"
    cv2.imwrite(str(backdrop_path), backdrop)

    out_scene = tmp_path / "mystery_scene.jpg"
    concept = {
        "concept_id": 2,
        "style_mode": "BLOOMBERG_CONFIDENTIAL",
        "episode_topic": "Honda Secret 1959 Los Angeles Gamble",
        "archival_photo_focus": "Founding_Team_1959 & Boardroom_Memo_Confidential",
        "forensic_stamp_text": "CONFIDENTIAL",
        "scene_environment_prompt": "Medium-wide 35mm documentary darkroom corkboard with declassified 1959 corporate memos, vintage archival newspaper headlines, crimson investigation strings, moody tungsten spotlight, unmanned, no people",
    }
    painter = ScenePainterAgent()
    res = painter.build_documentary_mystery_scene(
        concept=concept,
        episode_inserts_dir=str(inserts_dir),
        out_path=str(out_scene),
        base_backdrop_path=backdrop_path,
        concept_index=2,
        archival_files=sample_paths,
    )
    assert out_scene.exists()
    assert res.get("z0_source") == "documentary_mystery_collage"
    scene_img = cv2.imread(str(out_scene))
    assert scene_img is not None and scene_img.shape == (1080, 1920, 3)

    # Local art critic must reject non-mystery standalone vehicle scenes
    bad_thumb = tmp_path / "bad_vehicle_thumb.jpg"
    cv2.imwrite(str(bad_thumb), scene_img)
    audit_fail = AgencyArtCriticAgent._local_structural_audit(
        str(bad_thumb),
        concept={
            "z0_source": "ai_flux_plate",
            "scene_environment_prompt": "A vintage motorcycle parked on rainy asphalt beside a concrete wall, unmanned",
            "nano_banana_pro_prompt": "A vintage motorcycle parked on rainy asphalt beside a concrete wall, unmanned",
        },
    )
    assert audit_fail["verdict"] == "FAIL"
    assert audit_fail.get("is_literal_vehicle_or_product") is True


def test_split_arabic_rows_avoids_dangling_prefix():
    from tools.design_studio import _split_arabic_rows

    rows_1959, _ = _split_arabic_rows("خطة الـ 1959 الممنوعة")
    flat_tokens = [tok for row in rows_1959 for tok in row]
    assert "الـ" not in flat_tokens

    rows_conn, _ = _split_arabic_rows("كارثة في السوق الأمريكي")
    assert len(rows_conn) == 2
    assert rows_conn[0][-1] != "في"


def test_frame_harvester_rejects_sepia_grid_transition_and_painter_dedups_crops(tmp_path):
    import cv2
    import numpy as np
    from studio.creative_agency.frame_harvester import FrameHarvesterAgent
    from studio.creative_agency.scene_painter import ScenePainterAgent

    harvester = FrameHarvesterAgent()
    # Synthetic 1280x720 studio frame matching face + jet-black shirt vs sepia grid overlay
    clean = np.full((720, 1280, 3), (35, 190, 45), dtype=np.uint8)
    # Jet black shirt torso
    cv2.rectangle(clean, (470, 360), (810, 720), (8, 8, 8), -1)
    # Face + brows + eyes + mouth
    cv2.ellipse(clean, (640, 210), (95, 125), 0, 0, 360, (145, 180, 220), -1)
    cv2.rectangle(clean, (585, 165), (620, 180), (20, 20, 20), -1)
    cv2.rectangle(clean, (660, 165), (695, 180), (20, 20, 20), -1)
    cv2.rectangle(clean, (615, 255), (665, 275), (70, 80, 140), -1)

    polluted = clean.copy()
    # Overlay translucent sepia brown tint + graph paper grid across frame (like Ep2 transition)
    sepia_layer = np.full_like(polluted, (62, 95, 108))
    polluted = cv2.addWeighted(polluted, 0.25, sepia_layer, 0.75, 0)
    for gx in range(0, 1280, 40):
        cv2.line(polluted, (gx, 0), (gx, 720), (140, 150, 160), 1)
    for gy in range(0, 720, 40):
        cv2.line(polluted, (0, gy), (1280, gy), (140, 150, 160), 1)

    # Monkeypatch _detect_primary_face so test does not depend on synthetic oval YuNet threshold
    det = (545, 85, 190, 250, None)
    harvester._detect_primary_face = lambda _f: det  # type: ignore[method-assign]
    assert harvester._score_frame(clean, 100, 1000) is not None
    assert harvester._score_frame(polluted, 101, 1000) is None

    # Verify ScenePainterAgent deduplicates _crop variants before pairing Concept 2 inserts
    ins_dir = tmp_path / "E88 inserts"
    ins_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for name in (
        "Alpha_Lead.jpg",
        "Beta_Memo.jpg",
        "Jorma_Ollila.png",
        "Jorma_Ollila_crop.png",
        "Gamma_Headline.png",
    ):
        img = np.full((420, 600, 3), 185, dtype=np.uint8)
        cv2.rectangle(img, (25, 25), (575, 395), (30, 35, 45), 3)
        fp = ins_dir / name
        cv2.imwrite(str(fp), img)
        files.append(str(fp))

    out_c2 = tmp_path / "c2_dedup.jpg"
    res = ScenePainterAgent().build_documentary_mystery_scene(
        concept={"concept_id": 2, "episode_topic": "Nokia", "style_mode": "BLOOMBERG_CONFIDENTIAL"},
        episode_inserts_dir=str(ins_dir),
        out_path=str(out_c2),
        concept_index=2,
        archival_files=files,
    )
    used = res.get("used_inserts", [])
    assert len(used) == 2
    assert not ("Jorma_Ollila.png" in used and "Jorma_Ollila_crop.png" in used)


def test_unified_poster_custom_plates_typography_only_and_hooks(tmp_path):
    """Verify HITL custom_plates/plate_{1..3} trigger unified typography-only pipeline preserving right half."""
    import numpy as np
    from PIL import Image
    from agents.cmo import CMOAgent
    from agents.designer_agent import DesignerAgent
    from agents.ideation import IdeationAgent

    ep_dir = tmp_path / "ep_honda_unified"
    custom_dir = ep_dir / "custom_plates"
    custom_dir.mkdir(parents=True, exist_ok=True)

    plate_arrays = []
    for idx in range(1, 4):
        arr = np.zeros((1080, 1920, 3), dtype=np.uint8)
        # Left upper story glow (#264234) & dark bottom-left typography pocket
        arr[0:520, 0:980] = (38, 66, 52)
        arr[520:1080, 0:980] = (14, 34, 26)
        # Distinct bright Dr. Yahya + rim pattern on RIGHT side (x=1040..1890)
        arr[:, 980:1920] = (16, 48, 38)
        arr[140:960, 1080:1860] = (195, 165, 118)
        arr[180:460, 1280:1660] = (232, 188, 124)
        ext = "png" if idx != 2 else "jpg"
        plate_path = custom_dir / f"plate_{idx}.{ext}"
        Image.fromarray(arr, mode="RGB").save(plate_path)
        plate_arrays.append(arr)

    blueprint = CMOAgent().generate_episode_packaging_blueprint(
        episode_topic="Honda Super Cub",
        transcript_or_script="1959 Los Angeles Honda 305cc breakdown and 50cc Super Cub accidental dominance.",
        duration_sec=920.0,
    )
    concepts = blueprint["thumbnail_concepts"]
    assert len(concepts) == 3
    for c in concepts:
        assert not IdeationAgent.is_banned_textbook_hook(c["hook_arabic"])
        assert c["hook_arabic"] == c["hook_ar"]
        assert c["focal_word"] == c["highlight_word"]
        assert c["focal_word"].strip("!؟?.,،:؛") in c["hook_arabic"]
        assert c["typography_style"] in ("cinematic_glow", "crimson_trapezoid", "archival_newspaper")

    designer = DesignerAgent()
    # Ensure unified poster pipeline completely skips CreativeDirector, FrameHarvester, and PortraitStylizer
    designer.creative_director.design_concepts = lambda **_kw: (_ for _ in ()).throw(
        AssertionError("CreativeDirectorAgent must not run when unified plates exist!")
    )  # type: ignore[method-assign]
    designer.frame_harvester.harvest_top_poses = lambda **_kw: (_ for _ in ()).throw(
        AssertionError("FrameHarvesterAgent must not run when unified plates exist!")
    )  # type: ignore[method-assign]
    designer.portrait_stylizer.stylize_and_relight_portrait = lambda **_kw: (_ for _ in ()).throw(
        AssertionError("PortraitStylizerAgent must not run when unified plates exist!")
    )  # type: ignore[method-assign]

    rendered = designer.render_benchmark_concepts(blueprint=blueprint, output_dir=str(ep_dir))
    assert len(rendered) == 3
    assert blueprint.get("harvester_mode") == "skipped_unified_poster"

    for idx, (_key, out_path) in enumerate(rendered.items()):
        c = blueprint["thumbnail_concepts"][idx]
        assert c.get("is_unified_poster") is True
        assert c.get("z0_source") == "nano_banana_custom_plate"
        audit = c.get("art_director_reflexion") or {}
        assert audit.get("verdict") == "PASS"
        assert audit.get("source") == "local_unified_poster_audit"
        assert audit.get("regenerate_scene") is False

        with Image.open(out_path) as im:
            assert im.size == (1920, 1080)
            out_arr = np.asarray(im.convert("RGB"), dtype=np.int16)

        # Right side Dr. Yahya zone (x=1050..1860, y=140..950) must stay intact (only tiny grain <= 4 levels)
        right_diff = np.abs(out_arr[140:950, 1050:1860] - plate_arrays[idx][140:950, 1050:1860].astype(np.int16))
        assert float(right_diff.mean()) < 4.5, f"Concept {idx + 1} right-side subject modified (mean diff={right_diff.mean():.2f})"


def test_package_episode_auto_triggers_typography_only_for_custom_plates(tmp_path):
    """Verify package_episode auto-enables typography_only mode when custom_plates/plate_1 exists."""
    from PIL import Image
    from tools.package_season0_episode import package_episode

    ready_dir = tmp_path / "Ready"
    ready_dir.mkdir(parents=True, exist_ok=True)
    vid = ready_dir / "E01_Honda_Final.mp4"
    vid.write_bytes(b"\x00\x00\x00\x20ftypmp42" + b"\x00" * 2048)
    script = ready_dir / "Honda.txt"
    script.write_text("Honda 1959 Los Angeles secret Super Cub turnaround story.", encoding="utf-8")

    out_root = tmp_path / "out"
    # Derive exact episode slug generated by scan_ready_for_upload
    from tools.asset_engine import scan_ready_for_upload

    inv = scan_ready_for_upload(str(ready_dir))
    slug = inv["episodes"][0]["episode_slug"]
    custom_dir = out_root / slug / "custom_plates"
    custom_dir.mkdir(parents=True, exist_ok=True)
    for i in (1, 2, 3):
        Image.new("RGB", (1920, 1080), (16, 48, 36)).save(custom_dir / f"plate_{i}.png")

    payload = package_episode(
        episode_index=0,
        ready_dir=str(ready_dir),
        output_root=str(out_root),
        render_carousel=True,
        typography_only=False,
    )
    assert payload["blueprint"]["typography_only"] is True
    assert payload["blueprint"]["has_custom_plates"] is True
    assert len(payload["rendered_thumbnails"]) == 3
    assert payload["rendered_carousel_slides"] == []


def test_v2_typography_preserves_v1_and_rotates_diverse_presets(tmp_path):
    """Verify V2 typography keeps V1 files intact, isolates outputs to v2/, enlarges wraps, and rotates presets/positions across episodes."""
    import numpy as np
    from PIL import Image
    from agents.designer_agent import DesignerAgent
    from studio.creative_agency.arabic_typographer_v2 import (
        compute_equal_optical_padding,
        prepare_v2_rows_and_sizes,
        select_v2_preset,
    )

    # 1) Episode-to-episode diversity: consecutive episodes use non-overlapping preset trios
    trio_ep4 = [select_v2_preset(4, i)["preset_id"] for i in range(3)]
    trio_ep5 = [select_v2_preset(5, i)["preset_id"] for i in range(3)]
    trio_ep6 = [select_v2_preset(6, i)["preset_id"] for i in range(3)]
    assert len(set(trio_ep4)) == 3
    assert len(set(trio_ep5)) == 3
    assert len(set(trio_ep6)) == 3
    assert set(trio_ep4).isdisjoint(set(trio_ep5))
    assert set(trio_ep5).isdisjoint(set(trio_ep6))

    # 2) Long 5-word Arabic line wraps cleanly for larger font instead of crushing onto 1 tiny row
    rows, sizes, _gids = prepare_v2_rows_and_sizes(
        hook_ar="مكنوش يعرفوا ان الكنز الحقيقي بين ايديهم",
        line_1_raw="مكنوش يعرفوا",
        line_2_raw="ان الكنز الحقيقي بين ايديهم",
        max_inner_w=780,
        min_font_px=112,
        max_font_px=184,
    )
    assert len(rows) == 3
    assert min(sizes) >= 88 and max(sizes) >= 130

    # 3) Equal optical padding keeps symmetric left/right and positive top/bottom
    pad = compute_equal_optical_padding(["أداة شات داخلية"], [140], target_pad_v=24, target_pad_h=36)
    assert pad["left"] == pad["right"] == 36
    assert pad["top"] >= 4 and pad["bottom"] >= 16

    # 4) V2 rendering writes into ep_dir/v2/ and leaves V1 Sentinel untouched
    ep_dir = tmp_path / "ep4_v2_check"
    custom_dir = ep_dir / "custom_plates"
    custom_dir.mkdir(parents=True, exist_ok=True)
    for i in (1, 2, 3):
        arr = np.zeros((1080, 1920, 3), dtype=np.uint8)
        arr[:, :980] = (14, 28, 22)
        arr[:, 980:] = (20, 48, 38)
        Image.fromarray(arr, mode="RGB").save(custom_dir / f"plate_{i}.jpg")

    v1_sentinel = ep_dir / "concept_1_forensic_banner.jpg"
    v1_sentinel.write_bytes(b"V1_ORIGINAL_BYTES")

    blueprint = {
        "episode_number": 4,
        "episode_topic": "Slack",
        "typography_only": True,
        "typography_version": "v2",
        "thumbnail_concepts": [
            {
                "layout_geometry": "forensic_metric_banner",
                "typography_style": "cinematic_glow",
                "line_1": "مكنوش يعرفوا",
                "line_2": "ان الكنز الحقيقي بين ايديهم",
                "hook_arabic": "مكنوش يعرفوا ان الكنز الحقيقي بين ايديهم",
                "highlight_word": "الكنز الحقيقي",
                "tracking_subtitle": "THE LEARNING SCHOOL // HOW SLACK WAS BORN",
            },
            {
                "layout_geometry": "split_comparison_arena",
                "typography_style": "crimson_trapezoid",
                "line_1": "أداة شات داخلية",
                "line_2": "صنعت إمبراطورية!",
                "hook_arabic": "أداة شات داخلية صنعت إمبراطورية!",
                "highlight_word": "صنعت إمبراطورية!",
            },
            {
                "layout_geometry": "crisis_turnaround_banner",
                "typography_style": "archival_newspaper",
                "line_1": "رموا خطتهم الأصلية",
                "line_2": "فنجحت الشركة!",
                "hook_arabic": "رموا خطتهم الأصلية فنجحت الشركة!",
                "highlight_word": "فنجحت الشركة!",
                "verdict_stamp": "MINTZBERG // LEARNING SCHOOL",
            },
        ],
    }

    rendered_v2 = DesignerAgent().render_benchmark_concepts(blueprint=blueprint, output_dir=str(ep_dir))
    assert len(rendered_v2) == 3
    assert v1_sentinel.read_bytes() == b"V1_ORIGINAL_BYTES"
    for p_str in rendered_v2.values():
        p = Path(p_str)
        assert p.parent.name == "v2"
        assert p.exists() and p.stat().st_size > 15000
    for c in blueprint["thumbnail_concepts"]:
        audit = c.get("art_director_reflexion") or {}
        assert audit.get("verdict") == "PASS"
        assert audit.get("right_safezone_leak_ratio", 1.0) <= 0.02


def test_frame_harvester_enforces_open_eyes_non_talking_and_banner_free():
    import cv2
    import numpy as np
    from studio.creative_agency.frame_harvester import FrameHarvesterAgent

    harvester = FrameHarvesterAgent()

    # Build a synthetic 1280x720 clean studio portrait with crisp open eyes + white sclera + closed lips
    clean = np.full((720, 1280, 3), (12, 18, 14), dtype=np.uint8)
    cv2.rectangle(clean, (470, 360), (810, 720), (10, 10, 10), -1)  # black shirt
    cv2.ellipse(clean, (640, 210), (95, 125), 0, 0, 360, (145, 180, 220), -1)  # warm skin oval
    # Open left & right eyes: white sclera + dark circular iris center
    for ex in (595, 685):
        cv2.ellipse(clean, (ex, 180), (18, 10), 0, 0, 360, (235, 235, 235), -1)
        cv2.circle(clean, (ex, 180), 7, (25, 25, 25), -1)
    # Closed mouth horizontal lip line (no dark open cavity)
    cv2.line(clean, (615, 275), (665, 275), (85, 95, 140), 3)
    # Textured eyebrows above eyes so face sharpness > 18
    cv2.rectangle(clean, (575, 145), (615, 155), (30, 30, 30), -1)
    cv2.rectangle(clean, (665, 145), (705, 155), (30, 30, 30), -1)

    lm = np.array([595.0, 180.0, 685.0, 180.0, 640.0, 225.0, 615.0, 275.0, 665.0, 275.0], dtype=np.float32)
    det = (545, 85, 190, 250, lm)
    harvester._detect_primary_face = lambda _f: det  # type: ignore[method-assign]

    # 1) Clean open-eye, closed-mouth, banner-free frame must pass
    assert harvester._score_frame(clean, 100, 1000) is not None

    # 2) Half-blinking / closed eyes (uniform skin color across eye openings) must be rejected
    blink = clean.copy()
    cv2.ellipse(blink, (595, 180), (20, 14), 0, 0, 360, (145, 180, 220), -1)
    cv2.line(blink, (580, 180), (610, 180), (35, 40, 45), 2)
    assert harvester._score_frame(blink, 101, 1000) is None

    # 3) Dark open talking oral cavity must be rejected
    talking = clean.copy()
    cv2.ellipse(talking, (640, 275), (22, 16), 0, 0, 360, (8, 8, 10), -1)
    assert harvester._score_frame(talking, 102, 1000) is None

    # 4) Lower-third graphic banner covering torso must be rejected
    bannered = clean.copy()
    cv2.rectangle(bannered, (180, 520), (980, 680), (238, 236, 224), -1)
    assert harvester._score_frame(bannered, 103, 1000) is None
