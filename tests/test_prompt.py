"""Tests for building the system prompt from the workspace."""

from __future__ import annotations

from pathlib import Path

from miniclaude.prompt import SYSTEM_PROMPT, build_system_prompt


def test_without_memory_file_system_prompt_is_builtin_prompt(tmp_path: Path) -> None:
    # F4-AC1
    assert build_system_prompt(tmp_path) == SYSTEM_PROMPT
