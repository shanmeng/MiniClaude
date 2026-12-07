# HW5 Annotated Session Log

Each row links a step to its evidence: a screenshot in [`screenshots/`](screenshots/) and, where
there is one, the commit it produced. All `/tdd-ac` runs and MCP calls happened in Claude Code
v2.1.337 (Opus 5.5) in a terminal, with auto mode on. A second Claude Code session reviewed each
step against a local run of the suite before I approved it.

## Part 1: the `/tdd-ac` skill

The skill is in [`.claude/skills/tdd-ac/`](../../.claude/skills/tdd-ac/): `SKILL.md` is the current
version (v3), `versions/` keeps v1 and v2, and `CHANGELOG.md` ties every change to a screenshot.

### Task 1: F3 readable config errors, with v1

| Step | Evidence | Commits | Annotation |
|---|---|---|---|
| Skill installed | [01](screenshots/01-skills-list.png), [02](screenshots/02-tdd-ac-autocomplete.png) | `1338d51` | `/skills` lists it as user-only (`disable-model-invocation: true`). The autocomplete shows `&lt;feat…`: the description's angle brackets were escaped (issue 1). |
| Preflight stop | [03](screenshots/03-f3-ac1-preflight-stop.png) | — | v1 required a fully clean tree, so two untracked screenshots stopped the run before any work (issue 2). |
| AC1 | [04](screenshots/04-f3-ac1-red.png), [05](screenshots/05-f3-ac1-green.png), [06](screenshots/06-f3-ac1-report.png) | `985030e` → `b817011` | The red appended tests with `cat >>` instead of the Edit tool (issue 3). |
| AC2 | [07](screenshots/07-f3-ac2-red.png), [08](screenshots/08-f3-ac2-green.png), [09](screenshots/09-f3-ac2-report.png) | `b29732a` → `9008925` | The refactor was skipped, although `include_url=False` from AC1 no longer did anything (issue 4). |
| AC3 + refactor | [10](screenshots/10-f3-ac3-red.png), [11](screenshots/11-f3-ac3-green.png), [12](screenshots/12-f3-refactor.png) | `dddc49e` → `d20663e`, `5017154` | The refactor imported `ErrorDetails` from `pydantic_core`, an undeclared package, and asked first (issue 5). |
| Feature report | [13](screenshots/13-f3-report.png) | `ed5f913` | It said F3 was complete and suggested the CLAUDE.md update, without being asked to (issue 6). Then v2: `a195759`. |

### Task 2: F4 project memory file, with v2

| Step | Evidence | Commits | Annotation |
|---|---|---|---|
| v2 autocomplete | [14](screenshots/14-v2-autocomplete.png) | — | Issue 1 fixed. |
| AC1 | [15](screenshots/15-f4-ac1-red.png), [16](screenshots/16-f4-ac1-green.png), [17](screenshots/17-f4-ac1-report-counts.png) | `9404875` → `0b8fc82` | It reported 145 and 146 tests; the real counts were 288 and 289. Asked, it admitted estimating: `pytest -q` on top of `addopts = "-q"` hid the summary line (issue 7). |
| AC2 | [18](screenshots/18-f4-ac2-red.png), [19](screenshots/19-f4-ac2-green.png), [20](screenshots/20-f4-ac2-report.png) | `8f12ac4` → `3a2fe54` | It traced the cause of issue 7 itself. "Refactor: skipped" now lists the checks made. |
| AC3 + refactor | [21](screenshots/21-f4-ac3-red.png), [22](screenshots/22-f4-ac3-green.png), [23](screenshots/23-f4-ac3-refactor.png), [24](screenshots/24-f4-ac3-report.png) | `a3eea2d` → `c2e9ab8`, `918dfee` | The cross-cycle review found a module docstring that predated F4. |
| AC4 | [25](screenshots/25-f4-ac4-red.png), [26](screenshots/26-f4-ac4-green.png) | `c22ecad` → `aa02088` | The test uses different `MINICLAUDE.md` contents in the cwd and in `--workspace`, so it can tell them apart. |
| Feature report | [27](screenshots/27-f4-report.png) | `64f44c9` | Lists all 9 commits and suggests doc updates without making them. Then v3: `730bb4e`. |

### Task 3: F5 MINICLAUDE.md read errors, with v3 (from GitHub issue #1)

| Step | Evidence | Commits | Annotation |
|---|---|---|---|
| AC1 red | [38](screenshots/38-f5-ac1-red.png) | `d11df3a` | Preflight quotes `293 passed, 1 skipped`, matching my local run: issue 7 fixed. Fails with `IsADirectoryError`. |
| AC1 green | [39](screenshots/39-f5-ac1-green.png) | `71ad646` | The self-review flagged that `OSError` is wider than the one tested case, and asked. |
| AC1 report | [40](screenshots/40-f5-ac1-report.png) | — | The refactor rejected merging two `try` blocks because it would change behavior. Found a new bug: an unreadable `settings.json`. |
| AC2 | [41](screenshots/41-f5-ac2-red.png), [42](screenshots/42-f5-ac2-green.png) | `ed9070e` → `f08466d` | Red uses Latin-1 bytes `b"Caf\xe9 rules\n"`. Green is 4 lines. |
| Feature report | [43](screenshots/43-f5-report.png) | `30064e2` | F5 complete. The refactor was skipped, but its checks covered only `cli.py`, not the duplicated test setup: the v4 candidate. |

## Part 2: GitHub MCP

Setup steps and the permission table are in [`mcp-setup.md`](mcp-setup.md).

| Step | Evidence | Commit / link | Annotation |
|---|---|---|---|
| Add server, trust prompt | [28](screenshots/28-mcp-add-and-trust.png) | `f1c28d1` | `.mcp.json` keeps `${GITHUB_PAT}`; `claude mcp add` prints the header as `[REDACTED]`. |
| First connection fails | [29](screenshots/29-mcp-failed-bad-header.png) | — | `Authorization header is badly formatted`: the variable held 118 characters, not the token's 93. Setting it again fixed it. |
| Connected | [30](screenshots/30-mcp-github-connected.png), [31](screenshots/31-mcp-github-details.png) | — | 47 tools, 4 resources, 2 prompts. |
| Tool names for rules | [32](screenshots/32-mcp-github-tools.png), [33](screenshots/33-mcp-github-tool-names.png) | `f1c28d1` | `/mcp` shows titles; rules need names. 21 allow, 10 ask, 9 deny. |
| File issues #1, #2 | [34](screenshots/34-mcp-issue-drafts.png), [35](screenshots/35-mcp-issue-write-ask.png), [36](screenshots/36-mcp-issues-created.png), [37](screenshots/37-github-issue-1.png) | [#1](https://github.com/shanmeng/MiniClaude/issues/1), [#2](https://github.com/shanmeng/MiniClaude/issues/2) | `list_issues` ran without a prompt (allow). `issue_write` asked: "overrides auto mode". The drafts cite `prompt.py:22-23` and `cli.py:146-150` correctly. |
| Spec from the issue | — | `abb9b81` | Issue #1's five proposed criteria became two ACs in PRD §F5. |
| Push denied | [44](screenshots/44-push-denied-by-rule.png) | — | I pasted the push into the CLI by mistake; the `Bash(git push:*)` deny rule refused it. I pushed myself. |
| Open PR #3 | [45](screenshots/45-mcp-pr-draft.png), [46](screenshots/46-mcp-create-pr-ask.png), [47](screenshots/47-github-pr-3.png), [48](screenshots/48-mcp-pr-created.png) | [PR #3](https://github.com/shanmeng/MiniClaude/pull/3) | The first draft listed 6 commits; the PR has 7 because `origin/main` lacked `f1c28d1`. Fixed before `create_pull_request`, which asked. |
| File issue #4 | [49](screenshots/49-mcp-issue-4.png) | [#4](https://github.com/shanmeng/MiniClaude/issues/4) | Claude corrected its own PR follow-up after reading the code: three cases, three behaviors. Its scratch reproduction was refused by the `rm -rf` deny rule, so the issue says the cases were not reproduced. |
| Update PR, comment on #4 | [50](screenshots/50-mcp-pr-and-comment-drafts.png), [51](screenshots/51-mcp-update-pr-ask.png), [52](screenshots/52-mcp-pr-updated-and-comment.png) | [#4 comment](https://github.com/shanmeng/MiniClaude/issues/4#issuecomment-7471625982) | It checked `updated_at == created_at` before replacing one bullet. The comment carries my local reproduction of all three cases. |
| Merge, #1 closed | [53](screenshots/53-github-issue-1-closed.png) | `8665708` | I merged with `gh pr merge 3 --merge` (`merge_pull_request` is denied for Claude). GitHub closed #1. |
