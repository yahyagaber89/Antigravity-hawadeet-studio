"""Egyptian Arabic dialect purity linter and street slang filter.

Guarantees that teleprompter scripts strictly adhere to smart, professional
entrepreneurial Egyptian Arabic (عامية المثقفين ورجال الأعمال) and forbids
heavy street slang or overly casual colloquialisms that undermine pedagogical authority.
"""

from typing import List, Tuple, Dict, Any
import re


# Blacklist of heavy Egyptian street slang and overly casual idioms forbidden on Hawadeet Business
FORBIDDEN_STREET_SLANG = [
    "يا أسطى", "يا اسطى", "سرسجي", "طحن", "روش", "نفض", "فكك", "هبد",
    "صباح الفل يا زميلي", "حوارات", "تظبيط", "بيشتغله", "مشتغلة", "سلكان",
    "حوار حمضان", "قشطة يا مان", "سكة ودغري", "سندال", "شبح", "جامد زحلقة",
    "على وضعك", "يا برنس", "يا كينج", "روقان", "بيفتي", "حلبسة", "كوسة"
]

# Recommended elevated entrepreneurial replacements
RECOMMENDED_REPLACEMENTS = {
    "يا أسطى": "يا صديقي / يا زميلي العزيز",
    "طحن": "بشكل مكثف / بصورة غير مسبوقة",
    "روش": "مبتكر / ذكي ومختلف",
    "فكك": "تجاهل هذا الأمر / ركّز في الأهم",
    "هبد": "ادعاءات غير موثقة / كلام غير دقيق",
    "بيشتغله": "يضلله استراتيجياً",
    "حوارات": "مماطلات وتعقيدات غير مبررة",
    "على وضعك": "مستمر في استراتيجيتك بثبات",
    "بيفتي": "يتحدث دون استناد لأرقام وتقارير رسمية",
}

# Canonical Egyptian "Boardroom Ammiya" (لغة القعدة التنفيذية) upgrades for stiff translated English
BOARDROOM_AMMIYA_REPLACEMENTS = {
    "الخطة فشلت فشل ذريع والميزانية نفدت": "الخطة لبست في الحيط، والكاش كان بيتحرق والعداد بيعد على الفاضي",
    "التمسك الأعمى بالخطة المسبقة": "عناد الإدارة لما تقفل دماغها على خطة مكتوبة على الورق في التكييف والواقع في الشارع بيقول عكس كده",
    "الاستراتيجية الناشئة من السوق": "الفرصة اللي بتطلعلك من قلب الزبون في الشارع وإنت مش عامل حسابها",
    "نقطة التحول الاستراتيجية": "اللحظة اللي قلبت الترابيزة وأنقذت الشركة من القفل",
    "استراتيجية التبني من أسفل لأعلى": "دخلوا للشركة من باب الموظفين الصغيرين لحد ما الإدارة لقت نفسها مضطرة تشتري",
}

STIFF_TRANSLATED_BUSINESS_PHRASES = (
    "فشل ذريع",
    "التمسك الأعمى بالخطة",
    "الاستراتيجية الناشئة من السوق",
    "نقطة التحول الاستراتيجية",
    "التبني من أسفل لأعلى",
)


class DialectLinter:
    def __init__(self, custom_blacklist: List[str] = None):
        self.blacklist = FORBIDDEN_STREET_SLANG.copy()
        if custom_blacklist:
            self.blacklist.extend(custom_blacklist)

    @staticmethod
    def upgrade_to_boardroom_ammiya(text: str) -> str:
        """Replace stiff translated Arabic business phrases with authentic Egyptian Boardroom Ammiya."""
        upgraded = text or ""
        for stiff, authentic in BOARDROOM_AMMIYA_REPLACEMENTS.items():
            upgraded = upgraded.replace(stiff, authentic)
        return upgraded

    def scan_text(self, text: str) -> List[Tuple[str, str]]:
        """Scans text for prohibited slang words.
        Returns list of (detected_word, suggested_replacement).
        """
        violations = []
        for phrase in self.blacklist:
            # Match word boundary or exact phrase in Arabic
            pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
            if re.search(pattern, text):
                replacement = RECOMMENDED_REPLACEMENTS.get(phrase, "استخدم صياغة أعمال راقية")
                violations.append((phrase, replacement))
        return violations

    def lint_script_blocks(self, script_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Lints an entire list of script blocks from production_script.json.
        Returns report with pass/fail status and violations per block_id.
        """
        block_violations = []
        for block in script_blocks:
            block_id = block.get("block_id")
            text = block.get("teleprompter_text_arabic", "")
            findings = self.scan_text(text)
            if findings:
                block_violations.append({
                    "block_id": block_id,
                    "findings": findings,
                    "preview": text[:100] + ("..." if len(text) > 100 else "")
                })

        return {
            "passed": len(block_violations) == 0,
            "total_blocks_scanned": len(script_blocks),
            "flagged_blocks_count": len(block_violations),
            "violations": block_violations
        }
