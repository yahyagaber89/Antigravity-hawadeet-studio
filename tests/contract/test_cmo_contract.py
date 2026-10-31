"""Contract tests for CMO Agent (MarketingCalendar schema)."""

from studio.contracts.csuite import MarketingCalendar
from studio.contracts.validator import SchemaValidator


def test_cmo_marketing_calendar_schema():
    validator = SchemaValidator()
    payload = {
        "campaign_week": "2026-W44",
        "main_episode_title": "كواليس صدمة بورصة ناسداك | حواديت بيزنس",
        "social_campaigns": [
            {
                "platform": "LinkedIn",
                "post_format": "5_Slide_Carousel",
                "content_copy": "خريطة فخ اقتصاديات الوحدة: لماذا تفشل أسرع الشركات نمواً عندما تتجاهل هوامش الربحية التشغيلية؟",
                "hashtags": ["#إدارة_أعمال", "#ريادة_أعمال", "#حواديت_بيزنس"],
                "scheduled_timestamp": "2026-11-02T13:00:00Z",
                "related_short_id": "SHORT_2",
            },
            {
                "platform": "X_Twitter",
                "post_format": "Thread",
                "content_copy": "ثريد استراتيجي: كيف تحولت شركة بمليار دولار إلى أزمة سيولة في 8 أشهر فقط؟ إليك التشريح بالأرقام:",
                "hashtags": ["#بيزنس", "#اقتصاد", "#حواديت_بيزنس"],
                "scheduled_timestamp": "2026-11-02T13:00:00Z",
                "related_short_id": "SHORT_2",
            },
            {
                "platform": "Facebook",
                "post_format": "Video_Teaser",
                "content_copy": "الدرس الإداري الحاسم لكل رائد أعمال عربي: متتخدعش بأرقام النمو السريعة قبل ما تحسب تكلفة الوحدة!",
                "hashtags": ["#حواديت_بيزنس", "#يحيى"],
                "scheduled_timestamp": "2026-11-03T13:00:00Z",
                "related_short_id": "SHORT_3",
            },
            {
                "platform": "Newsletter",
                "post_format": "Deep_Dive_Essay",
                "content_copy": "الرسالة الأسبوعية: قراءة نقدية في تقارير الإفصاح المالي ونماذج التوسع الجغرافي للمنصات الرقمية.",
                "hashtags": [],
                "scheduled_timestamp": "2026-11-05T08:00:00Z",
                "related_short_id": "None",
            },
        ],
    }
    is_valid, msg = validator.validate_marketing_calendar(payload)
    assert is_valid, f"Marketing calendar validation failed: {msg}"

    model = MarketingCalendar.model_validate(payload)
    assert model.campaign_week == "2026-W44"
    assert len(model.social_campaigns) == 4
