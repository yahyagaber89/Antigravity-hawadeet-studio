"""Unified validation engine enforcing Draft-07 JSON Schemas across all studio artifacts."""

import json
from pathlib import Path
from typing import Any, Dict, Tuple, Union
import jsonschema
from jsonschema import ValidationError


class SchemaValidator:
    def __init__(self, schemas_dir: Union[str, Path] = None):
        if schemas_dir is None:
            # Default to specs contract directory, falling back to local
            repo_root = Path(__file__).resolve().parent.parent.parent
            candidate = repo_root / "specs" / "001-content-pipeline" / "contracts"
            if candidate.exists():
                self.schemas_dir = candidate
            else:
                self.schemas_dir = repo_root / ".specify"
        else:
            self.schemas_dir = Path(schemas_dir)

    def load_schema(self, schema_filename: str) -> Dict[str, Any]:
        schema_path = self.schemas_dir / schema_filename
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema file not found: {schema_path}")
        with open(schema_path, "r", encoding="utf-8") as f:
            return json.load(f)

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

    def validate_pitch(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "episode-pitch.schema.json")

    def validate_dossier(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "case-dossier.schema.json")

    def validate_script(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "production-script.schema.json")

    def validate_state(self, instance: Dict[str, Any]) -> Tuple[bool, str]:
        return self.validate_instance(instance, "pipeline-state.schema.json")
