"""Unit tests for Egyptian Arabic dialect linter and street slang filter."""

from studio.utils.dialect_linter import DialectLinter


def test_clean_professional_egyptian_arabic_passes():
    linter = DialectLinter()
    clean_text = (
        "سنة 2007، كانت شركة نوكيا بتسيطر على أكتر من تسعين في المية من أرباح القطاع بالكامل، "
        "لكن مع ظهور الآيفون وتغير قواعد المنافسة، واجهت الإدارة تحدي استراتيجي حقيقي."
    )
    violations = linter.scan_text(clean_text)
    assert len(violations) == 0


def test_street_slang_detected_with_suggestion():
    linter = DialectLinter()
    dirty_text = "يا أسطى الشركة كانت شغالة طحن بس الإدارة قعدت تهبد وتعمل حوارات."
    violations = linter.scan_text(dirty_text)
    detected_words = [v[0] for v in violations]
    assert "يا أسطى" in detected_words
    assert "طحن" in detected_words
    assert "تهبد" not in detected_words or "حوارات" in detected_words


def test_script_blocks_linting():
    linter = DialectLinter()
    blocks = [
        {
            "block_id": 1,
            "teleprompter_text_arabic": "صباح الفل يا برنس، النهاردة هنتكلم عن سقوط إمبراطورية نوكيا."
        },
        {
            "block_id": 2,
            "teleprompter_text_arabic": "الدرس الحقيقي هنا هو معضلة المبتكر للأستاذ كلايتون كريستنسن."
        }
    ]
    report = linter.lint_script_blocks(blocks)
    assert not report["passed"]
    assert report["flagged_blocks_count"] == 1
    assert report["violations"][0]["block_id"] == 1
