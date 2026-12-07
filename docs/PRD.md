# MiniClaude — Product Requirements

## 1. Summary

MiniClaude is a minimal, single-process coding agent that runs in the terminal. The user gives it a goal ("add a `--verbose` flag to cli.py"). It runs a ReAct-style loop: the LLM thinks, calls tools (read, write, list, shell), gets the results back and repeats until it can answer. Every tool call goes through a permission policy first.

It is a learning project. The goal is to understand, by building it, the runtime mechanics behind tools like Claude Code: the agent loop, tool calling, permission gating and context management.

- **HW4 (this milestone):** agent loop + built-in tools + permission policy.
- **Project 3 (later):** sessions/memory, context compaction, skills.

## 2. Users & use cases

| User | Use case |
|---|---|
| Developer at a terminal | `miniclaude run "goal"`: one-shot task in the current repo |
| Developer, interactive | `miniclaude chat`: multi-turn REPL (P3) |
| Cautious developer | Configures allow/deny rules so the agent can read freely but must ask before writing or running shell commands |

## 3. Non-goals

- No daemon / multi-client IPC, no TUI, no web UI.
- No MCP or sub-agents in HW4.
- Not a production security sandbox: the permission policy is a guard against agent mistakes, not against a malicious user.

## 4. Features

### F1. Agent loop + built-in tools (HW4 Part 2: Explore → Plan → Implement → Commit)

The loop sends messages and tool schemas to the LLM. It executes any `tool_use` blocks and appends `tool_result` blocks, then stops when the model returns a plain answer or a step limit is hit.

Acceptance criteria:

1. `AgentLoop.run(goal)` returns the model's final text when the model answers without tools.
2. When the model requests a tool, the loop executes it and sends a `tool_result` with the matching `tool_use_id`, then continues.
3. Multiple tool calls in one model turn are all executed, in order.
4. An unknown tool name or a tool exception becomes an error `tool_result` (`is_error=True`). The loop does not crash.
5. The loop stops after `max_steps` (default 20) and reports that the step limit was reached.
6. Built-in tools: `read_file`, `write_file`, `list_dir` and `bash` (with a timeout). Each declares a JSON schema for its input.
7. File tools refuse paths outside the workspace root.
8. `miniclaude run "<goal>"` wires the loop to the Anthropic provider and prints tool activity and the final answer.
9. Tests use a scripted `FakeProvider`, so no network access or API key is needed.

### F2. Permission policy (HW4 Part 3: strict TDD)

Before any tool runs, `PermissionPolicy.decide(tool_name, tool_input)` returns `ALLOW`, `DENY` or `ASK`.

Rule syntax (string form, as in config files):

| Rule | Matches |
|---|---|
| `read_file` | every call to `read_file` |
| `bash(git status)` | `bash` whose command is exactly `git status` |
| `bash(git diff:*)` | `bash` whose command starts with `git diff` |
| `write_file(src/**)` | `write_file` whose `path` matches the glob `src/**` |

Acceptance criteria:

1. With no rules, every call is `ASK`.
2. A bare tool-name rule in `allow` makes every call to that tool `ALLOW`.
   For `bash`, this is true except for sub-commands with `$(`, backticks, `>` or `<` (see AC6).
3. `bash(<cmd>)` matches the exact command only. `bash(<prefix>:*)` matches by prefix on a word boundary: `git diff:*` matches `git diff --stat` but not `git difftool`.
4. Path rules (`read_file(...)`, `write_file(...)`, `list_dir(...)`) match the `path` input with glob semantics, where `**` crosses directories. Paths are normalized first, so `src/../.env` is checked as `.env`.
5. `deny` beats `allow` when both match. `ask` beats `allow`.
6. A `bash` command chained with `&&`, `;`, `|` or `||` is `ALLOW` only if every sub-command is allowed. Any denied part makes the whole command `DENY`.
7. The policy loads from a JSON file shaped `{"permissions": {"allow": [], "deny": [], "ask": []}}`. A malformed rule raises `InvalidRuleError` naming the rule.
8. In the loop: `DENY` produces an error `tool_result` without running the tool. `ASK` calls an injected `approver` callback (the CLI prompts y/n).

### F3. Readable config errors (HW5: built with the `/tdd-ac` skill)

Deferred from HW4: `PermissionPolicy.from_file()` passes pydantic's raw error text to the user. It
includes an internal class name, `[type=…, input_value=…]` details and a docs URL on every problem.

Acceptance criteria:

1. A settings-file error message does not contain pydantic's documentation URL
   (`errors.pydantic.dev`).
2. The message names the file, then lists each problem on its own line as `<location>: <message>`,
   for example `permissions.alow: Extra inputs are not permitted`. It does not mention internal
   class names (`_SettingsFile`) or pydantic's `[type=…, input_value=…]` details.
3. Invalid JSON is reported as one problem that keeps pydantic's line and column, for example
   `Invalid JSON: EOF while parsing a value at line 1 column 16`.

### F4. Project memory file (HW5: built with the `/tdd-ac` skill)

A `MINICLAUDE.md` file in the workspace root gives the agent project-specific instructions, as
`CLAUDE.md` does for Claude Code.

Acceptance criteria:

1. Without `<workspace>/MINICLAUDE.md`, the system prompt is exactly the built-in prompt.
2. When the file exists, the system prompt is the built-in prompt followed by the file's contents
   under a heading that names the file.
3. A file that is empty or contains only whitespace is treated as absent.
4. `miniclaude run` uses the system prompt built for its `--workspace`, not for the current
   directory.

### F5. Readable MINICLAUDE.md read errors (HW5: GitHub issue #1, built with `/tdd-ac`)

F4 reads `<workspace>/MINICLAUDE.md` with no error handling, so a file that cannot be read crashes
`miniclaude run` with a Python traceback. Decision from issue #1: fail fast with a readable
error, as settings-file errors do (AD6, F3), instead of skipping the file.

Acceptance criteria:

1. If `<workspace>/MINICLAUDE.md` exists but cannot be read (for example, it is a directory),
   `miniclaude run` prints one `error: ` line to stderr that names the file, exits with code 2,
   shows no traceback, and makes no API call.
2. If the file is not valid UTF-8, the `error: ` line names the file and says it must be UTF-8
   text. The run exits with code 2 and makes no API call.

### Backlog (Project 3, not yet specified)

- Sessions persisted to `.miniclaude/sessions/*.jsonl`, plus `--continue`.
- Context budget tracking and `/compact` summarization.
- Skills loaded from `.miniclaude/skills/`.
- Server-side refusal fallback (`fallbacks`, beta): when a safety classifier declines a turn, the API retries it on a fallback model instead of ending the run.

## 5. Success metrics

- `uv run pytest` is green and offline, with ≥ 90% line coverage on `permissions/` and `loop.py`.
- `ruff check` and `mypy --strict` are clean.
- A live demo: MiniClaude completes a small real edit in a sample repo, asking before writing.
