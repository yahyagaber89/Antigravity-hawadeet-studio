"""Pytest configuration for Antigravity-hawadeet-studio."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_CV_REQUIRED_TEST_FILES = {
    "test_designer_agent.py",
    "test_designer_agent_v4.py",
    "test_el_daheeh_pipeline.py",
    "test_graphic_designer_agent.py",
    "test_openmontage_nuggets.py",
    "test_post_production.py",
}


def _has_cv_stack() -> bool:
    return (
        importlib.util.find_spec("numpy") is not None
        and importlib.util.find_spec("cv2") is not None
        and importlib.util.find_spec("arabic_reshaper") is not None
        and importlib.util.find_spec("bidi") is not None
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    pass


def pytest_ignore_collect(collection_path: Path, config: pytest.Config) -> bool | None:
    if collection_path.name in _CV_REQUIRED_TEST_FILES and not _has_cv_stack():
        return True
    return None
