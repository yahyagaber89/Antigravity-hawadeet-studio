"""Contract tests for ProductionScript schema compliance, narrative phases, and 5 shorts."""

from studio.contracts.validator import SchemaValidator


def test_valid_production_script_against_json_schema():
    validator = SchemaValidator()
    valid_script = {
        "schema_version": "1.0",
        "channel": "Hawadeet Business",
        "episode_metadata": {
            "pitch_id": "PITCH-2026-NOKIA-01",
            "working_title_arabic": "سقوط إمبراطورية نوكيا: درس عملي في معضلة المبتكر",
            "target_duration_minutes": 28
        },
        "virtual_director_setup": {
            "lighting_schematic": "Dual COOPIC speedlite flash umbrellas on tripod stands at 45 degree angle key and 30 degree fill bounce",
            "wardrobe_suggestion": "Dark navy tailored blazer, crisp white shirt, no tie, analytical high-status academic posture",
            "global_pacing_notes": "Authoritative educational Egyptian Arabic delivery, deliberate pauses around financial numbers, dynamic punch-ins at key conflicts"
        },
        "script_blocks": [
            {
                "block_id": 1,
                "narrative_phase": "The Hook",
                "teleprompter_text_arabic": "سنة 2007، كانت شركة نوكيا بتسيطر على أكتر من 49% من سوق التليفونات الذكية في العالم كله، وبتحقق أكتر من تسعين في المية من أرباح القطاع بالكامل.",
                "performance_cue": "انظر مباشرة لعدسة الكاميرا بنظرة هادئة وجادة، ثم وقفة صامتة لثانيتين",
                "visual_asset_prompt": {
                    "asset_type": "On-Screen Text",
                    "generation_instruction": "Bold white Arabic text on dark vignette: 'حصة نوكيا 2007: 49.4%'"
                },
                "shorts_extraction_marker": "SHORT_1_START"
            },
            {
                "block_id": 2,
                "narrative_phase": "The Hook",
                "teleprompter_text_arabic": "السؤال اللي بيحير أي رائد أعمال: إزاي شركة بالحجم ده، وبخزينة مليانة مليارات ومراكز أبحاث عملاقة، تفقد تسعين في المية من قيمتها وتتباع كخردة في أقل من خمس سنين؟",
                "performance_cue": "ميل خفيف إلى الأمام باتجاه الكاميرا مع خفض نبرة الصوت لزيادة الفضول",
                "visual_asset_prompt": {
                    "asset_type": "Chart",
                    "generation_instruction": "Line chart showing Nokia market cap crashing from 110 billion to 7 billion dollars between 2007 and 2013"
                },
                "shorts_extraction_marker": "SHORT_1_END"
            },
            {
                "block_id": 3,
                "narrative_phase": "The Genesis",
                "teleprompter_text_arabic": "عشان نفهم القصة الحقيقية، لازم نرجع بالزمن لورا، ونشوف عقلية المهندسين الفنلنديين اللي بنوا هذه الإمبراطورية العظيمة.",
                "performance_cue": "حركة يد توضيحية لليسار تدل على استرجاع التاريخ",
                "visual_asset_prompt": {
                    "asset_type": "B-Roll",
                    "generation_instruction": "Vintage historical footage of Nokia Finnish headquarters and early mobile phone prototypes"
                },
                "shorts_extraction_marker": "None"
            },
            {
                "block_id": 4,
                "narrative_phase": "The Genesis",
                "teleprompter_text_arabic": "نوكيا ما كانتش مجرد شركة بتعمل تليفونات؛ نوكيا كانت دولة تكنولوجية بتحدد معايير الاتصال في كل بيت في الوطن العربي والعالم.",
                "performance_cue": "نبرة تقديرية تعكس عظمة الشركة في بداياتها",
                "visual_asset_prompt": {
                    "asset_type": "None",
                    "generation_instruction": "None"
                },
                "shorts_extraction_marker": "None"
            },
            {
                "block_id": 5,
                "narrative_phase": "The Core Arc",
                "teleprompter_text_arabic": "وفي يناير 2007، طلع ستيف جوبز على المسرح وقدم أول آيفون، ورد فعل قيادات نوكيا كان هو البداية الحقيقية للكارثة.",
                "performance_cue": "تعبير استنكاري مدروس مع رفع الحاجب الأيمن",
                "visual_asset_prompt": {
                    "asset_type": "B-Roll",
                    "generation_instruction": "Steve Jobs on stage unveiling the original iPhone in 2007"
                },
                "shorts_extraction_marker": "SHORT_2_START"
            },
            {
                "block_id": 6,
                "narrative_phase": "The Core Arc",
                "teleprompter_text_arabic": "رموا الجهاز على الأرض الخرسانية في معمل الأبحاث عشان يثبتوا إنه هش وما يستحملش، وتجاهلوا تماماً إن المعركة اتنقلت من متانة الهيكل إلى عبقرية نظام التشغيل والمتجر البرمجي.",
                "performance_cue": "ضربة خفيفة باليد على الطاولة للتعبير عن الصدمة والخطأ الفادح",
                "visual_asset_prompt": {
                    "asset_type": "On-Screen Text",
                    "generation_instruction": "Red warning graphic: 'الخطأ الاستراتيجي القاتل: الهاردوير مقابل السوفتوير'"
                },
                "shorts_extraction_marker": "SHORT_2_END"
            },
            {
                "block_id": 7,
                "narrative_phase": "The Resolution",
                "teleprompter_text_arabic": "وبحلول عام 2011، كتب الرئيس التنفيذي الجديد ستيفن إيلوب مذكرته الشهيرة 'المنصة المحترقة'، واعترف إن الشركة بتقف على منصة نفط مشتعلة في وسط المحيط.",
                "performance_cue": "صوت منخفض وهادئ يعكس لحظة الاعتراف بالهزيمة",
                "visual_asset_prompt": {
                    "asset_type": "Framework Graphic",
                    "generation_instruction": "Burning Platform conceptual graphic with corporate statistics"
                },
                "shorts_extraction_marker": "None"
            },
            {
                "block_id": 8,
                "narrative_phase": "The Resolution",
                "teleprompter_text_arabic": "وانتهت الرحلة بالاستحواذ المأساوي من مايكروسوفت على قطاع الهواتف، وخروج الشركة تماماً من المنافسة.",
                "performance_cue": "وقفة تأملية حاسمة",
                "visual_asset_prompt": {
                    "asset_type": "None",
                    "generation_instruction": "None"
                },
                "shorts_extraction_marker": "None"
            },
            {
                "block_id": 9,
                "narrative_phase": "The Masterclass",
                "teleprompter_text_arabic": "وهنا بنوصل لدرس الماستركلاس الاستراتيجي: معضلة المبتكر للأستاذ كلايتون كريستنسن. نوكيا ما فشلتش لأنها كانت غبية؛ نوكيا فشلت لأنها عملت كل حاجة صح لعملائها الحاليين، وتجاهلت المستقبل تماماً.",
                "performance_cue": "استخدام اليدين لتقسيم المساحة لشرح المفهوم الأكاديمي بوضوح معلم الإدارة",
                "visual_asset_prompt": {
                    "asset_type": "Framework Graphic",
                    "generation_instruction": "Christensen Disruptive Innovation graph showing sustaining vs disruptive trajectories"
                },
                "shorts_extraction_marker": "SHORT_3_START"
            },
            {
                "block_id": 10,
                "narrative_phase": "The Masterclass",
                "teleprompter_text_arabic": "نصيحتي لكل مدير تنفيذي ورائد أعمال عربي: متقيسش أمان شركتك برضا عميلك النهاردة؛ راقب التحولات غير المتوقعة في منصات السوفتوير والذكاء الاصطناعي حواليك كل سنة.",
                "performance_cue": "تواصل بصري مباشر ودافئ مع الجمهور، تلخيص الدرس الاستراتيجي بثقة تامة",
                "visual_asset_prompt": {
                    "asset_type": "On-Screen Text",
                    "generation_instruction": "Quote graphic: 'نجاحك الحالي قد يكون أكبر فخ يمنعك من رؤية مستقبلك'"
                },
                "shorts_extraction_marker": "SHORT_3_END"
            }
        ],
        "seo_and_publishing_payload": {
            "youtube_chapters": [
                { "timestamp_marker": "00:00", "chapter_title_arabic": "المقدمة واللغز المالي" },
                { "timestamp_marker": "02:15", "chapter_title_arabic": "نشأة عملاق الاتصالات" },
                { "timestamp_marker": "08:30", "chapter_title_arabic": "الصدمة والخطأ القاتل" },
                { "timestamp_marker": "22:10", "chapter_title_arabic": "الانهيار والبيع المأساوي" },
                { "timestamp_marker": "26:00", "chapter_title_arabic": "ماستركلاس: معضلة المبتكر" }
            ],
            "suggested_video_tags": [
                "حواديت بيزنس",
                "يحيى جابر",
                "سقوط نوكيا",
                "معضلة المبتكر",
                "إدارة استراتيجية",
                "ريادة أعمال"
            ]
        }
    }
    is_valid, msg = validator.validate_script(valid_script)
    assert is_valid, f"Expected valid script, got error: {msg}"
