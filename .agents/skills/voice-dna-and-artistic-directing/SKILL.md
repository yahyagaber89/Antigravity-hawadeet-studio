---
name: "voice-dna-and-artistic-directing"
description: "Captures Dr. Yahya's verbatim Egyptian Arabic analogies and emotional triggers from .ogg voice notes (02b_yahya_voice_dna.json) and directs sequential post-Guardian camera framing, punch-in cues, and 2.5D tear-sheet pacing."
---

# Voice DNA & Artistic Directing Playbook

## 1. Gate 2 Voice DNA Extraction (`02b_yahya_voice_dna.json`)
After reviewing the 5-bullet Arabic research summary, Dr. Yahya records a 2–3 minute `.ogg` voice note via Telegram/WhatsApp. `DidaAgent` transcribes and extracts **without sanitizing or rewriting into generic MSA**:

- `verbatim_egyptian_metaphor`: Exact street-smart-meets-professorial (*عامية المثقفين*) analogies coined by Yahya.
- `emotional_trigger`: The specific frustration, irony, admiration, or disbelief in Yahya's delivery that drives the episode's tone.
- `verbatim_punchlines`: Exact spoken phrases and rhetorical questions to anchor Act I (First 30s), Act IV (Plot Twist reveal), and Act V (Masterclass takeaway).

**Golden Rule:** `ScriptwriterAgent` MUST weave these verbatim phrases into the 5-Act script rather than paraphrasing them away.

---

## 2. Sequential Artistic & Virtual Directing (`STATE_3`)
`VirtualDirectorAgent` runs **strictly sequentially AFTER** `GuardianAgent` approves (`approved=True`) the Arabic script, so visual direction locks onto exact spoken lines:

1. **Camera Punch-In Cues (`1.0x` vs. `1.15x`):**
   - `1.0x` Master Framing: Genesis context, timeline narration, calm analytical setup.
   - `1.15x` Dramatic Punch-In: Opening Paradox Hook, quantitative shock reveals, Plot Twist climax, and final executive verdict.
2. **2.5D Forensic Tear-Sheet Triggers:**
   - Attach explicit `tear_sheet_trigger` markers whenever the script cites an SEC 10-K/S-1, court docket, HBR diagram, or stock valuation plunge.
3. **Physical Studio Hardware Blueprint:**
   - **Lighting:** COOPIC speedlite umbrella ratios (2:1 analytical vs. 4:1 dramatic boardroom tension).
   - **Audio:** JOUNIVO dual-channel lapel mic (18cm below chin + `-6dB` waist safety backup).
   - **Cadence:** 120–130 WPM *عامية المثقفين* with 2-second deliberate pauses before major numbers.
