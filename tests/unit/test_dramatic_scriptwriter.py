"""Unit tests for the Dramatic Scriptwriting, Mystery Docuseries, and Plot Twist Suite."""

from unittest.mock import MagicMock
import pytest

from agents.scriptwriter import ScriptwriterAgent
from core.api_handler import ModelTier
from studio.storytelling.causality_linter import CausalityLinter
from studio.storytelling.narrative_architect import NarrativeArchitect
from studio.storytelling.plot_twist_engine import PlotTwistArchetype, PlotTwistEngine


def test_scriptwriter_model_tier():
    """Verify Scriptwriter Agent strictly defaults to PRO tier (ModelTier.PRO / gemini-4-argon)."""
    agent = ScriptwriterAgent()
    assert agent.model == ModelTier.PRO.value
    assert agent.model == "gemini-4-argon"


def test_causality_linter_therefore_but_pass():
    """Verify strong cause-and-effect writing passes with a high causality score."""
    linter = CausalityLinter()
    strong_script = """
    مجلس الإدارة رفض زيادة ميزانية التطوير، وبالتالي انهارت الحصة السوقية خلال أشهر قليلة،
    لكن المفاجأة كانت أن المنافس المباشر لم يكن مستعداً لاستيعاب هذا الطلب الضخم،
    وبالتالي اضطر العملاء للبحث عن بديل رخيص، لكن الكارثة أن ذلك البديل لم يكن موجوداً أصلاً.
    """
    report = linter.lint_text(strong_script)

    assert report.is_passed is True
    assert report.causality_score >= 0.80
    assert report.causal_count >= 2
    assert report.conflict_count >= 2
    assert report.weak_count == 0


def test_causality_linter_detects_and_then_weakness():
    """Verify detection of passive linear chronological stacking ('and then')."""
    linter = CausalityLinter()
    weak_script = """
    الشركة أسست مصنعاً في تكساس وبعدين وظفت 500 مهندس، وبعد كدة قررت الإدارة السفر لأوروبا،
    ثم بعد ذلك تم عقد مؤتمر صحفي وبعدين المبيعات انخفضت.
    """
    report = linter.lint_text(weak_script)

    assert report.is_passed is False
    assert report.weak_count >= 3
    assert len(report.flagged_issues) >= 3
    assert any("وبعدين" in issue["phrase"] for issue in report.flagged_issues)
    assert len(report.recommendations) > 0


def test_plot_twist_engine_selection():
    """Verify correct selection of dramatic business plot twist archetypes."""
    engine = PlotTwistEngine()

    twist_apple = engine.select_twist_for_topic("Apple 1997 Bailout")
    assert twist_apple.archetype == PlotTwistArchetype.ARCH_RIVAL_BAILOUT
    assert "طوق نجاة" in twist_apple.title_arabic

    twist_kodak = engine.select_twist_for_topic("كوداك والكاميرا الرقمية")
    assert twist_kodak.archetype == PlotTwistArchetype.SELF_INFLICTED_WOUND

    twist_enron = engine.select_twist_for_topic("إنرون والفساد المالي")
    assert twist_enron.archetype == PlotTwistArchetype.FOOTNOTE_FRAUD

    twist_uber = engine.select_twist_for_topic("أوبر وعزل كالانيك")
    assert twist_uber.archetype == PlotTwistArchetype.BOARDROOM_COUP


def test_narrative_architect_5act_structure():
    """Verify 5-Act investigative docuseries blueprint generation."""
    architect = NarrativeArchitect()
    doc = architect.build_docuseries_blueprint(
        topic_or_company="Apple 1997",
        core_framework="Disruptive Innovation & Moats",
        financial_metric_shock="45 مليار دولار",
    )

    assert len(doc.acts) == 5
    assert "الفصل الأول" in doc.acts[0].act_name_arabic
    assert "الفصل الخامس" in doc.acts[4].act_name_arabic
    assert doc.acts[0].target_end_min == 2.5
    assert len(doc.blocks) >= 5

    # Check that the paradox hook is established
    assert "63 يوماً" in doc.paradox_hook
    assert doc.plot_twist.archetype == PlotTwistArchetype.ARCH_RIVAL_BAILOUT
    assert doc.causality_report.causality_score >= 0.75


def test_scriptwriter_generate_script_with_twist_and_causality():
    """Verify ScriptwriterAgent produces a complete dramatic script package."""
    mock_api = MagicMock()
    mock_api.call_gemini.return_value = """
    كيف استطاعت شركة كانت على بعد 63 يوماً من الإفلاس أن تتحول لأعظم إمبراطورية في التاريخ؟
    الإدارة رفضت خطة الإنقاذ القديمة، وبالتالي اضطر المؤسس للتدخل الحاسم،
    لكن المفاجأة كانت في هوية الشخص الذي كتب شيك الـ 150 مليون دولار: بيل جيتس شخصياً!
    """

    agent = ScriptwriterAgent(api_handler=mock_api)
    result = agent.generate_script(
        dossier={"topic": "Apple 1997", "core_theory_or_framework": "Strategic Moats"},
        kaizen_directive={"directive": "Elevate drama and open loops"},
    )

    assert "title" in result
    assert "plot_twist" in result
    assert "causality_report" in result
    assert result["plot_twist"]["archetype"] == "arch_rival_bailout"
    assert result["causality_score"] >= 0.75
    assert "بيل جيتس" in result["script_text"]

