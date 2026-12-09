"""Pure-Python Arabic Contextual Letter Reshaper & BiDi Reorderer.

Eliminates Arabic font fragmentation in Pillow and image rendering pipelines
by mapping characters to Unicode Arabic Presentation Forms-B (\uFE70 - \uFEFF)
and performing Bidirectional (BiDi) right-to-left line reversal.
"""

from __future__ import annotations

import re
from typing import List, Set

# [Isolated, Final, Initial, Medial]
ARABIC_FORMS = {
    "\u0621": ("\uFE80", "\uFE80", "\uFE80", "\uFE80"),  # Hamza
    "\u0622": ("\uFE81", "\uFE82", "\uFE81", "\uFE82"),  # Alef with Madda Above
    "\u0623": ("\uFE83", "\uFE84", "\uFE83", "\uFE84"),  # Alef with Hamza Above
    "\u0624": ("\uFE85", "\uFE86", "\uFE85", "\uFE86"),  # Waw with Hamza Above
    "\u0625": ("\uFE87", "\uFE88", "\uFE87", "\uFE88"),  # Alef with Hamza Below
    "\u0626": ("\uFE89", "\uFE8A", "\uFE8B", "\uFE8C"),  # Yeh with Hamza Above
    "\u0627": ("\uFE8D", "\uFE8E", "\uFE8D", "\uFE8E"),  # Alef
    "\u0628": ("\uFE8F", "\uFE90", "\uFE91", "\uFE92"),  # Beh
    "\u0629": ("\uFE93", "\uFE94", "\uFE93", "\uFE94"),  # Teh Marbuta
    "\u062A": ("\uFE95", "\uFE96", "\uFE97", "\uFE98"),  # Teh
    "\u062B": ("\uFE99", "\uFE9A", "\uFE9B", "\uFE9C"),  # Theh
    "\u062C": ("\uFE9D", "\uFE9E", "\uFE9F", "\uFEA0"),  # Jeem
    "\u062D": ("\uFEA1", "\uFEA2", "\uFEA3", "\uFEA4"),  # Hah
    "\u062E": ("\uFEA5", "\uFEA6", "\uFEA7", "\uFEA8"),  # Khah
    "\u062F": ("\uFEA9", "\uFEAA", "\uFEA9", "\uFEAA"),  # Dal
    "\u0630": ("\uFEAB", "\uFEAC", "\uFEAB", "\uFEAC"),  # Thal
    "\u0631": ("\uFEAD", "\uFEAE", "\uFEAD", "\uFEAE"),  # Reh
    "\u0632": ("\uFEAF", "\uFEB0", "\uFEAF", "\uFEB0"),  # Zain
    "\u0633": ("\uFEB1", "\uFEB2", "\uFEB3", "\uFEB4"),  # Seen
    "\u0634": ("\uFEB5", "\uFEB6", "\uFEB7", "\uFEB8"),  # Sheen
    "\u0635": ("\uFEB9", "\uFEBA", "\uFEBB", "\uFEBC"),  # Sad
    "\u0636": ("\uFEBD", "\uFEBE", "\uFEBF", "\uFEC0"),  # Dad
    "\u0637": ("\uFEC1", "\uFEC2", "\uFEC3", "\uFEC4"),  # Tah
    "\u0638": ("\uFEC5", "\uFEC6", "\uFEC7", "\uFEC8"),  # Zah
    "\u0639": ("\uFEC9", "\uFECA", "\uFECB", "\uFECC"),  # Ain
    "\u063A": ("\uFECD", "\uFECE", "\uFECF", "\uFED0"),  # Ghain
    "\u0641": ("\uFED1", "\uFED2", "\uFED3", "\uFED4"),  # Feh
    "\u0642": ("\uFED5", "\uFED6", "\uFED7", "\uFED8"),  # Qaf
    "\u0643": ("\uFED9", "\uFEDA", "\uFEDB", "\uFEDC"),  # Kaf
    "\u0644": ("\uFEDD", "\uFEDE", "\uFEDF", "\uFEE0"),  # Lam
    "\u0645": ("\uFEE1", "\uFEE2", "\uFEE3", "\uFEE4"),  # Meem
    "\u0646": ("\uFEE5", "\uFEE6", "\uFEE7", "\uFEE8"),  # Noon
    "\u0647": ("\uFEE9", "\uFEEA", "\uFEEB", "\uFEEC"),  # Heh
    "\u0648": ("\uFEED", "\uFEEE", "\uFEED", "\uFEEE"),  # Waw
    "\u0649": ("\uFEEF", "\uFEF0", "\uFEEF", "\uFEF0"),  # Alef Maksura
    "\u064A": ("\uFEF1", "\uFEF2", "\uFEF3", "\uFEF4"),  # Yeh
}

# Letters that connect from the right but never connect to the left
NON_CONNECTING_TO_LEFT: Set[str] = {
    "\u0621", "\u0622", "\u0623", "\u0624", "\u0625", "\u0627", "\u0629",
    "\u062F", "\u0630", "\u0631", "\u0632", "\u0648", "\u0649"
}

# Tashkeel / Harakat characters to strip for clean display typography
TASHKEEL = re.compile(r"[\u064B-\u0652\u0670]")


def is_arabic_char(c: str) -> bool:
    """Check if character is in Arabic Unicode block."""
    return "\u0600" <= c <= "\u06FF" or "\uFE70" <= c <= "\uFEFF"


def reshape_arabic_word(word: str) -> str:
    """Reshape a single Arabic word into connected Presentation Forms."""
    # Strip tashkeel for crisp display headlines
    word = TASHKEEL.sub("", word)

    # 1. Ligatures: Lam-Alef replacements
    word = word.replace("\u0644\u0622", "\uFEF5")  # Lam + Alef Madda
    word = word.replace("\u0644\u0623", "\uFEF7")  # Lam + Alef Hamza Above
    word = word.replace("\u0644\u0625", "\uFEF9")  # Lam + Alef Hamza Below
    word = word.replace("\u0644\u0627", "\uFEFB")  # Lam + Alef

    n = len(word)
    out: List[str] = []
    for i in range(n):
        c = word[i]
        if c not in ARABIC_FORMS:
            out.append(c)
            continue

        prev_connects = (i > 0 and word[i - 1] in ARABIC_FORMS and word[i - 1] not in NON_CONNECTING_TO_LEFT)
        next_connects = (i < n - 1 and word[i + 1] in ARABIC_FORMS and c not in NON_CONNECTING_TO_LEFT)

        forms = ARABIC_FORMS[c]
        if prev_connects and next_connects:
            out.append(forms[3])  # Medial
        elif prev_connects:
            out.append(forms[1])  # Final
        elif next_connects:
            out.append(forms[2])  # Initial
        else:
            out.append(forms[0])  # Isolated

    return "".join(out)


def reshape_for_pil(text: str) -> str:
    """Reshape Arabic text and reverse words for correct Right-To-Left rendering in Pillow."""
    if not text:
        return ""

    tokens = re.split(r"(\s+|[^\w\u0600-\u06FF]+)", text)
    processed_tokens: List[str] = []

    for token in tokens:
        if any(is_arabic_char(c) for c in token):
            reshaped = reshape_arabic_word(token)
            processed_tokens.append(reshaped[::-1])  # Reverse for RTL display
        else:
            processed_tokens.append(token)

    # Reverse overall token stream for natural right-to-left layout
    return "".join(reversed(processed_tokens))
