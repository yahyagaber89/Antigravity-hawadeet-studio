"""End-to-End Pipeline Execution for Hawadeet Business Slack Masterclass.

Runs the Nano Banana Pro pipeline:
1. Generates YouTube Thumbnail Variant A (Pure Atheer Luxury) & Variant B (Executive Badge High-CTR).
2. Generates 5-slide LinkedIn Carousel (1080x1350 4:5 vertical portrait).
3. Dispatches preview images via Dida Telegram module (with offline fallback logs).
4. Copies final master assets to artifacts directory for direct user review.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import shutil
from agents.designer_agent import DesignerAgent
from agents.cmo import CMOAgent
from agents.dida import DidaAgent
from core.api_handler import GeminiAPIHandler

def main():
    print("=== Launching Hawadeet Business Nano Banana Pro Pipeline ===")
    handler = GeminiAPIHandler()
    dida = DidaAgent(api_handler=handler)
    designer = DesignerAgent(api_handler=handler, dida_agent=dida)
    cmo = CMOAgent(api_handler=handler, designer_agent=designer)

    # 1. Episode Metadata
    script_data = {
        "title": "مكنوش عارفين ان معاهم الحل",
        "subtitle": "حدوتة SLACK",
        "topic": "تشريح صعود واستحواذ سلاك بـ 27 مليار دولار",
    }

    # 2. Write and approve marketing calendar -> Triggers Designer Agent & Dida
    cal_path = "media/filmora_exports/marketing_calendar_slack.json"
    cmo.write_marketing_calendar(script_data, output_path=cal_path)
    print(f"Marketing calendar written to: {cal_path}")

    approval_res = cmo.approve_marketing_calendar(
        calendar_path=cal_path,
        script_data=script_data,
        notify_telegram=True,
    )

    print("\n--- Generation Completed Successfully ---")
    thumbs = approval_res["thumbnails"]
    print(f"Variant A (Pure Atheer): {thumbs.get('variant_a')}")
    print(f"Variant B (Executive Badge): {thumbs.get('variant_b')}")
    carousels = approval_res["carousel_slides"]
    print(f"LinkedIn Carousel ({len(carousels)} slides):")
    for i, slide in enumerate(carousels, start=1):
        print(f"  Slide {i}: {slide}")

    # Copy to artifacts directory
    artifact_dir = Path("C:/Users/YahyaGaberTAQAHoldin/.gemini/antigravity/brain/5ff435d0-0054-45b7-a7d5-8a2265e3cd1a")
    if artifact_dir.exists():
        shutil.copy(thumbs["variant_a"], artifact_dir / "slack_nanobanana_variant_a_atheer.jpg")
        shutil.copy(thumbs["variant_b"], artifact_dir / "slack_nanobanana_variant_b_badge.jpg")
        for i, slide in enumerate(carousels, start=1):
            shutil.copy(slide, artifact_dir / f"slack_linkedin_carousel_slide_{i}.png")
        print("\nAll assets copied to artifact directory for presentation.")

if __name__ == "__main__":
    main()
