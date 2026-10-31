"""Unified validation engine enforcing Draft-07 JSON Schemas across all studio artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple, Union
import jsonschema
from jsonschema import ValidationError


class SchemaValidator:
    def __init__(self, schemas_dir: Union[str, Path, List[Union[str, Path]]] = None):
        repo_root = Path(__file__).resolve().parent.parent.parent
        self.search_dirs: List[Path] = []

        if schemas_dir is not None:
            if isinstance(schemas_dir, (list, tuple)):
                self.search_dirs = [Path(p) for p in schemas_dir]
            else:
                self.search_dirs = [Path(schemas_dir)]
        else:
            # Default search directories for both features
            csuite_dir = repo_root / "specs" / "003-executive-csuite" / "contracts"
            pipeline_dir = repo_root / "specs" / "001-content-pipeline" / "contracts"
            specify_dir = repo_root / ".specify"

            for candidate in [csuite_dir, pipeline_dir, specify_dir]:
                if candidate.exists():
                    self.search_dirs.append(candidate)

    def load_schema(self, schema_filename: str) -> Dict[str, Any]:
        for d in self.search_dirs:
            candidate = d / schema_filename
            if candidate.exists():
                with open(candidate, "r", encoding="utf-8") as f:
                    return json.load(f)
        raise FileNotFoundError(f"Schema file '{schema_filename}' not found in search paths: {self.search_dirs}")

    def validate_instance(self, instance: Dict[str, Any], schema_filename: str) -> Tuple[bool, str]:
        """Validate JSON dict instance against schema. Returns (is_valid, error_message)."""
        try:
            schema = self.load_schema(schema_filename)
            jsonschema.Draft7Validator.check_schema(schema)
            jsonschema.validate(instance=instance, schema=schema)
            return True, "Validation successful"
        except ValidationError as e:
            return False, f"Schema validation error at path '{list(e.path)}': {e.message}"
        except Exception as e:
            return False, f"Validation failure: {str(e)}"

    # Core Pipeline Validators
    def validate_pitch(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "episode-pitch.schema.json")

    def validate_dossier(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "case-dossier.schema.json")

    def validate_script(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "production-script.schema.json")

    def validate_state(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "pipeline-state.schema.json")

    # C-Suite Validators
    def validate_system_routing_command(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "system-routing-command.schema.json")

    def validate_strategic_roadmap(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "strategic-roadmap.schema.json")

    def validate_analytics_payload(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "analytics-payload.schema.json")

    def validate_compliance_audit_report(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "compliance-audit-report.schema.json")

    def validate_marketing_calendar(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "marketing-calendar.schema.json")

    def validate_community_pulse(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "community-pulse.schema.json")

    def validate_monetization_campaign(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "monetization-campaign.schema.json")
