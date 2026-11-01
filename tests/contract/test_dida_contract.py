"""Contract tests for Dida Agent (SystemRoutingCommand and WhatsApp/Telegram Digest)."""

import pytest
from studio.contracts.csuite import SystemRoutingCommand
from studio.contracts.validator import SchemaValidator


def test_dida_system_routing_command_schema():
    validator = SchemaValidator()
    cmd_data = {
        "command_id": "CMD-20261031-001",
        "timestamp": "2026-10-31T20:00:00Z",
        "source_input": "Tell the CMO to double down on Twitter threads this week and prepare the Thndr pitch",
        "target_agent": "CMO",
        "action": "UPDATE_PARAMETERS",
        "payload_parameters": {
            "focus_platform": "X_Twitter",
            "content_type": "Thread",
            "priority_target": "Thndr",
        },
    }
    is_valid, msg = validator.validate_system_routing_command(cmd_data)
    assert is_valid, f"Contract validation failed: {msg}"

    # Assert Pydantic model validation
    model = SystemRoutingCommand.model_validate(cmd_data)
    assert model.command_id == "CMD-20261031-001"
    assert model.target_agent == "CMO"


def test_dida_system_routing_command_rejection_for_invalid_target():
    validator = SchemaValidator()
    cmd_data = {
        "command_id": "CMD-999",
        "timestamp": "2026-10-31T20:00:00Z",
        "source_input": "Invalid agent routing test",
        "target_agent": "NonExistentAgent",
        "action": "UPDATE_PARAMETERS",
    }
    is_valid, _ = validator.validate_system_routing_command(cmd_data)
    assert not is_valid, "Expected validator to reject unknown target_agent"

