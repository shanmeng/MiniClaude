"""The system prompt sent to the model on every request (D10), plus MINICLAUDE.md if present."""

from __future__ import annotations

from pathlib import Path

MEMORY_FILE_NAME = "MINICLAUDE.md"

SYSTEM_PROMPT = """\
You are MiniClaude, a coding agent working in the user's repository from a terminal.

Use the tools to inspect and change files: list_dir, read_file, write_file (replaces the whole \
file) and bash (runs from the workspace root). Paths are relative to the workspace root, and \
files outside it can't be accessed.

Read a file before you change it, and keep changes small and focused on the goal. When the task \
is done, reply with a short summary of what you changed and anything the user should check."""


def build_system_prompt(workspace: Path) -> str:
    """Return the system prompt for the given workspace."""
    memory_file = workspace / MEMORY_FILE_NAME
    contents = memory_file.read_text(encoding="utf-8") if memory_file.exists() else ""
    if not contents.strip():
        return SYSTEM_PROMPT
    return f"{SYSTEM_PROMPT}\n\n# {MEMORY_FILE_NAME}\n\n{contents}"
