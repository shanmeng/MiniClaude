# MiniClaude

A minimal, single-process coding agent for the terminal: an LLM-driven ReAct loop with built-in file and shell tools, gated by a configurable permission policy.

> Status: HW5 done (agent loop, tools, permission policy, readable config errors, `MINICLAUDE.md` project memory). Project 3 will add sessions, context compaction and skills. See [docs/PRD.md](docs/PRD.md).

## Quick start

```bash
uv sync
cp .env.example .env      # add ANTHROPIC_API_KEY
uv run pytest             # offline test suite
uv run miniclaude --version
uv run miniclaude run "add a --verbose flag to cli.py" --workspace path/to/repo
```

`miniclaude run` prints the model's text, a `→` line for each tool call and a `✓`/`✗` line for its result. It exits with 0 when the model finishes, with 1 if it stops early (step limit, refusal, output token limit or API error), and with 2 for a usage or config error, such as a bad settings file or an unreadable `MINICLAUDE.md`, before any API call. The model defaults to `claude-sonnet-5-5`; set `MINICLAUDE_MODEL` in `.env` to change it.

Every tool call goes through a permission policy loaded from `<workspace>/.miniclaude/settings.json`. Without that file, every call asks `[y/N]` first. Example:

```json
{
  "permissions": {
    "allow": ["read_file", "list_dir", "bash(git status)", "bash(git diff:*)"],
    "deny": ["read_file(.env)"],
    "ask": ["write_file"]
  }
}
```

`deny` beats `ask`, which beats `allow`. Rule syntax and matching are described in [PRD §F2](docs/PRD.md).

## HW5 submission

| Deliverable | Where |
|---|---|
| Custom skill, v1 and v2 | [`/tdd-ac`](.claude/skills/tdd-ac/): v1 is [`versions/v1.md`](.claude/skills/tdd-ac/versions/v1.md), v2 is [`versions/v2.md`](.claude/skills/tdd-ac/versions/v2.md), and the current version, v3, is [`SKILL.md`](.claude/skills/tdd-ac/SKILL.md) (the file Claude Code loads). [`CHANGELOG.md`](.claude/skills/tdd-ac/CHANGELOG.md) ties each change to the run and screenshot that caused it. Used on F3, F4 and F5. |
| MCP configuration | [`.mcp.json`](.mcp.json) (GitHub's remote MCP server, token from `$GITHUB_PAT`) and the per-tool rules in [`.claude/settings.json`](.claude/settings.json). Setup steps: [`docs/hw5/mcp-setup.md`](docs/hw5/mcp-setup.md). |
| MCP demonstration | Issues [#1](https://github.com/shanmeng/MiniClaude/issues/1), [#2](https://github.com/shanmeng/MiniClaude/issues/2) and [#4](https://github.com/shanmeng/MiniClaude/issues/4) and [PR #3](https://github.com/shanmeng/MiniClaude/pull/3) were created through MCP. #1 was fixed with `/tdd-ac` and closed by merging #3. |
| Screenshots and session log | [`docs/hw5/screenshots/`](docs/hw5/screenshots/) (53) and the annotated [`docs/hw5/session-log.md`](docs/hw5/session-log.md). |
| Retrospective | [`docs/hw5/retrospective.md`](docs/hw5/retrospective.md) |

## Docs

- [Product requirements](docs/PRD.md)
- [Architecture & decisions](docs/architecture.md)
- [Implementation plans](docs/plans/)
- HW4: [reflection](docs/hw4/reflection.md), [annotated session log](docs/hw4/session-log.md),
  [screenshots](docs/hw4/screenshots/)
- HW5: [retrospective](docs/hw5/retrospective.md), [annotated session log](docs/hw5/session-log.md),
  [GitHub MCP setup and demo](docs/hw5/mcp-setup.md), [`/tdd-ac` skill](.claude/skills/tdd-ac/SKILL.md)
  and its [changelog](.claude/skills/tdd-ac/CHANGELOG.md), [screenshots](docs/hw5/screenshots/)

## Roadmap

* **Sprint 1 (Nov 21 – Nov 22): HW4, Claude Code workflow & TDD.** Project setup (CLAUDE.md, permissions), agent loop + built-in tools via Explore → Plan → Implement → Commit, permission policy via strict red-green-refactor TDD.
* **Sprint 2 (Nov 23 – Dec 6): HW5, custom skill + MCP integration.** Done: the `/tdd-ac` Claude Code skill (v1 → v3, used for F3, F4 and F5) and GitHub MCP for issues and pull requests. MiniClaude's own skills loader and MCP client moved to Project 3.
* **Sprint 3 (Dec 7 – Dec 15): Project 3, production application.** P3 proposal, then sessions with `--continue`, context budget tracking and `/compact`, interactive `chat` REPL, packaging and an end-to-end demo.
* HW4 due date is Nov 22 at 11:59pm.
* Homework 5 due date is Dec 6 at 11:59pm.
* P3 Proposal due date is Dec 8 at 11:59pm.
* Project 3 due date is Dec 15 at 11:59pm.
