"""Tests for building the system prompt from the workspace."""

from __future__ import annotations

from pathlib import Path

from miniclaude.prompt import SYSTEM_PROMPT, build_system_prompt


def test_without_memory_file_system_prompt_is_builtin_prompt(tmp_path: Path) -> None:
    # F4-AC1
    assert build_system_prompt(tmp_path) == SYSTEM_PROMPT


def test_memory_file_contents_follow_builtin_prompt_under_heading(tmp_path: Path) -> None:
    # F4-AC2
    (tmp_path / "MINICLAUDE.md").write_text("Always run the tests.\n", encoding="utf-8")

    assert build_system_prompt(tmp_path) == (
        SYSTEM_PROMPT + "\n\n# MINICLAUDE.md\n\nAlways run the tests.\n"
    )
