"""Unit tests for Dida Agent (Voice/Text parsing, Digests, HITL gates)."""

from pathlib import Path
import pytest
from agents.dida import DidaAgent
from studio.orchestrator.state_manager import StateManager


@pytest.fixture
def test_state_manager(tmp_path):
    state_file = tmp_path / "pipeline_state.json"
    mgr = StateManager(state_file=state_file)
    mgr.initialize_episode("EP-TEST-001")
    return mgr


def test_dida_parse_gate_approval(test_state_manager):
    dida = DidaAgent(state_manager=test_state_manager)
    cmd = dida.parse_natural_language_command("موافق على بوابة 1 واعتمد الفكرة")
    assert cmd.action == "APPROVE_GATE"
    assert cmd.target_agent == "Orchestrator"
    assert cmd.payload_parameters.get("gate_number") == 1

    success, msg = dida.execute_routing_command(cmd)
    assert success
    state = test_state_manager.load_state()
    assert state.gate_approvals.gate_1_pitch_approved is True


def test_dida_parse_gate_veto(test_state_manager):
    dida = DidaAgent(state_manager=test_state_manager)
    cmd = dida.parse_natural_language_command("ارفض بوابة 2: الدوسيه يحتاج أرقام أكثر عن هوامش الربح")
    assert cmd.action == "REJECT_GATE"
    assert cmd.payload_parameters.get("gate_number") == 2

    success, msg = dida.execute_routing_command(cmd)
    assert success
    state = test_state_manager.load_state()
    assert state.gate_approvals.gate_2_dossier_approved is False


def test_dida_parse_cmo_routing(test_state_manager):
    dida = DidaAgent(state_manager=test_state_manager)
    cmd = dida.parse_natural_language_command("خلي الـ CMO يركز على ثريدات تويتر وحلقة ثندر")
    assert cmd.target_agent == "CMO"
    assert cmd.action == "UPDATE_PARAMETERS"
    assert cmd.payload_parameters.get("priority_platform") == "X_Twitter"


def test_dida_mobile_digest_formatting(tmp_path):
    dida = DidaAgent()
    artifact_path = tmp_path / "whatsapp_message_payload.md"
    result_path = dida.generate_whatsapp_payload_artifact(
        headline="تقرير الأداء الأسبوعي وحلقة سويفل",
        key_insights=[
            "متوسط مدة المشاهدة ارتفع بنسبة 14%",
            "تم تسجيل انخفاض عند الدقيقة 10:15",
            "3 مقترحات للمحتوى القصير تم تعدينها",
        ],
        decision_cta="هل نعتمد توجيه الكايزن للحلقة القادمة؟",
        output_path=str(artifact_path),
    )
    assert Path(result_path).exists()
    content = Path(result_path).read_text(encoding="utf-8")
    assert "موجز القيادة التنفيذية" in content
    assert "القرار المطلوب الآن" in content
    assert "هل نعتمد توجيه الكايزن" in content


def test_dida_voice_transcription():
    dida = DidaAgent()
    text = dida.transcribe_voice_note(b"fake_ogg_bytes")
    assert len(text) > 0

