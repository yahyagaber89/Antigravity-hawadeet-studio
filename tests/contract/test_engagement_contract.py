"""Contract tests for Engagement Agent (CommunityPulse schema)."""

from studio.contracts.csuite import CommunityPulse
from studio.contracts.validator import SchemaValidator


def test_engagement_community_pulse_schema():
    validator = SchemaValidator()
    payload = {
        "reporting_window": "2026-W44",
        "sentiment_overview": {
            "inspired_percent": 45.0,
            "debating_percent": 30.0,
            "confused_percent": 18.0,
            "requesting_percent": 7.0,
            "dominant_community_topic": "فهم اقتصاديات الوحدة وهوامش الربح التشغيلية",
        },
        "drafted_replies": [
            {
                "comment_id": f"COMM-00{i}",
                "platform": "YouTube",
                "commenter_name": f"User_{i}",
                "commenter_text": "هو إزاي شركة زي سويفل تعمل كل المبيعات دي وتخسر كل الفلوس دي؟",
                "draft_reply_arabic": "سؤال ممتاز يا صديقي! الفكرة كلها في فخ التوسع قبل الأوان، حيث يزيد النمو من حجم الخسائر التشغيلية.",
                "approved": False,
            }
            for i in range(1, 6)
        ],
        "ideation_seeds": [
            {
                "seed_id": "SEED-01",
                "extracted_from_debate": "الخلط بين إجمالي حجم المعاملات (GMV) والإيرادات الحقيقية (Net Revenue)",
                "suggested_short_concept": "شورت 45 ثانية: إزاي تفرق بين المبيعات الوهمية والإيرادات الحقيقية في شركتك؟",
            },
            {
                "seed_id": "SEED-02",
                "extracted_from_debate": "متى يجب أن توقف حرق الكاش في شركتك الناشئة؟",
                "suggested_short_concept": "شورت 50 ثانية: قاعدة الـ 18 شهراً للنجاة من جفاف التمويل الاستثماري.",
            },
            {
                "seed_id": "SEED-03",
                "extracted_from_debate": "كيف تقرأ ميزانية شركة تطرح أسهمها في البورصة؟",
                "suggested_short_concept": "شورت 60 ثانية: 3 أرقام لازم تبص عليهم قبل ما تشتري سهم في أي اكتتاب.",
            },
        ],
    }
    is_valid, msg = validator.validate_community_pulse(payload)
    assert is_valid, f"Community pulse contract validation failed: {msg}"

    model = CommunityPulse.model_validate(payload)
    assert model.reporting_window == "2026-W44"
    assert model.sentiment_overview.inspired_percent == 45.0
    assert len(model.drafted_replies) == 5
    assert len(model.ideation_seeds) == 3
