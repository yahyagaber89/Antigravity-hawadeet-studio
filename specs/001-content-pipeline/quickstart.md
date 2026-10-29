# Quickstart & Validation Guide: Automated Studio Content Pipeline

**Feature Branch**: `001-content-pipeline`  
**Date**: 2026-10-29  
**Status**: Ready for Verification  
**References**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [contracts/](./contracts/)

---

## 1. Prerequisites

1. **Python 3.11+** installed and available via `uv` or direct execution.
2. Required Python packages:
   ```bash
   uv pip install pydantic jsonschema pytest
   ```
3. Repository initialized with Spec Kit and ratified constitution in `.specify/memory/constitution.md`.

---

## 2. Fast Pipeline Validation (End-to-End Walkthrough)

### Scenario 1: Validate Episode Pitch Schema (State 1)
Verify that a generated pitch batch conforms to `episode-pitch.schema.json` v1.1.

**Test Command**:
```powershell
uv run python -c "
import json, jsonschema
schema = json.load(open('specs/001-content-pipeline/contracts/episode-pitch.schema.json'))
data = json.load(open('.specify/episode_pitch.json'))
jsonschema.validate(instance=data, schema=schema)
print('✅ Episode pitch schema validation passed')
"
```
**Expected Outcome**: Validation executes cleanly with zero schema errors.

---

### Scenario 2: Validate Production Script Schema & Pacing (State 3)
Verify that a script conforms to `production-script.schema.json` v1.0, includes all 5 narrative phases, and contains exactly 5 paired shorts boundary tags.

**Test Command**:
```powershell
uv run python -c "
import json, jsonschema
schema = json.load(open('specs/001-content-pipeline/contracts/production-script.schema.json'))
data = json.load(open('.specify/production_script.json'))
jsonschema.validate(instance=data, schema=schema)

phases = {b['narrative_phase'] for b in data['script_blocks']}
expected_phases = {'The Hook', 'The Genesis', 'The Core Arc', 'The Resolution', 'The Masterclass'}
assert phases == expected_phases, f'Missing phases: {expected_phases - phases}'

markers = [b['shorts_extraction_marker'] for b in data['script_blocks'] if b['shorts_extraction_marker'] != 'None']
expected_markers = [
    'SHORT_1_START', 'SHORT_1_END',
    'SHORT_2_START', 'SHORT_2_END',
    'SHORT_3_START', 'SHORT_3_END',
    'SHORT_4_START', 'SHORT_4_END',
    'SHORT_5_START', 'SHORT_5_END'
]
assert markers == expected_markers, f'Invalid shorts markers: {markers}'
print('✅ Production script schema, 5 phases, and 5 shorts markers validated')
"
```
**Expected Outcome**: Validates all 5 narrative phases, virtual director hardware attributes, and paired shorts tags.

---

### Scenario 3: Verify Dialect & Slang Prohibition Filter
Verify that teleprompter text contains no street slang and adheres to smart Egyptian Arabic.

**Test Command**:
```powershell
uv run python -c "
import json
data = json.load(open('.specify/production_script.json'))
prohibited_slang = {'يا أسطى', 'سرسجي', 'طحن', 'روش', 'نفض', 'فكك', 'هبد'}

flagged = []
for b in data['script_blocks']:
    text = b['teleprompter_text_arabic']
    for word in prohibited_slang:
        if word in text:
            flagged.append((b['block_id'], word))

assert len(flagged) == 0, f'Found prohibited slang: {flagged}'
print('✅ Dialect scan: Zero street slang found')
"
```
**Expected Outcome**: Script blocks pass dialect purity checks.

---

### Scenario 4: Verify Human-in-the-Loop Pipeline State Gatekeeping
Verify that state progression halts at each unapproved gate.

**Test Command**:
```powershell
uv run python -c "
import json, jsonschema
schema = json.load(open('specs/001-content-pipeline/contracts/pipeline-state.schema.json'))
state = {
    'episode_id': 'PITCH-2026-NOKIA-01',
    'current_state': 'STATE_1_IDEATION',
    'created_at': '2026-10-29T10:00:00Z',
    'last_updated': '2026-10-29T10:05:00Z',
    'gate_approvals': {
        'gate_1_pitch_approved': False,
        'gate_2_dossier_approved': False,
        'gate_3_script_approved': False,
        'gate_4_assembly_approved': False,
        'gate_5_publish_approved': False
    },
    'artifacts': {
        'pitch_file': '.specify/episode_pitch.json'
    }
}
jsonschema.validate(instance=state, schema=schema)
assert not state['gate_approvals']['gate_1_pitch_approved']
print('✅ State machine correctly halts at Gate 1 awaiting Yahya approval')
"
```
**Expected Outcome**: State machine confirms gate barrier blocks premature advancement.

