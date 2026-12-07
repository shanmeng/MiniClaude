# HW5 Retrospective: a TDD skill and GitHub MCP

## What I built

- **`/tdd-ac`** ([`.claude/skills/tdd-ac/`](../../.claude/skills/tdd-ac/)) drives one acceptance
  criterion from `docs/PRD.md` through red → green → refactor and stops for my approval before
  every commit. I used it on three real features: F3 (readable config errors), F4 (`MINICLAUDE.md`
  project memory) and F5 (a fix for GitHub issue #1). It went through three versions. The
  [`CHANGELOG.md`](../../.claude/skills/tdd-ac/CHANGELOG.md) links each change to a screenshot.
- **GitHub MCP**, configured for the project in `.mcp.json`, with a permission rule for each tool
  it uses ([`mcp-setup.md`](mcp-setup.md)). Through it, Claude filed issues, opened and edited a
  pull request, and commented. I pushed and merged myself.

In total: 9 TDD cycles and 20 approved feature commits. The suite ended at 295 passed and 1
skipped, and `ruff` and `mypy --strict` were clean throughout.

## How the skill changed the workflow

In HW4 I wrote the TDD steps into every prompt, so the rules drifted, and I had to check each time
that no step had been skipped. Now `/tdd-ac F4 AC2` is the whole prompt. The preflight, the "fails
for the right reason" check, the green self-review, the refactor checklist and the approval stops
are the same in every run. My job moved from steering to reviewing one diff and one commit message
at each stop.

Having the procedure in one file also made it debuggable. When a run went wrong, I fixed
`SKILL.md` instead of my next prompt, and the next feature tested the fix:

- **v1 → v2 (from F3).** Six problems, among them a preflight that stopped on untracked
  screenshots, tests appended with `cat >>` instead of the Edit tool, and a refactor that missed a
  leftover argument from an earlier cycle. All six fixes held on F4.
- **v2 → v3 (from F4).** The report said 145 and 146 tests; the real counts were 288 and 289.
  Asked, Claude admitted it had estimated them. The cause was mechanical: `pyproject.toml` already
  sets `-q`, and the skill's extra `-q` hid the summary line, so the model filled the gap. v3 drops
  the flag and requires every number to be quoted from output. On F5 every count matched my own
  run.
- **v4 candidate (from F5).** Both refactors were skipped, and their checks covered only
  `cli.py`, although the two new tests share about ten lines. v4 should name tests explicitly.

The main lesson: a skill makes a process repeatable, not the model's claims true. I caught the
invented counts only because a second session ran the suite before each approval. A second
lesson: good behavior has to be written down. The F3 report suggested a CLAUDE.md update that v1
never asked for. Once v2 required it, the F4 and F5 reports did it every time.

## What MCP enabled

Before MCP, a report's follow-ups were text in a terminal that I would copy to GitHub by hand or
forget. In this demo, one session took a follow-up all the way to a closed issue:

1. Claude checked `list_issues` for duplicates, then filed #1 and #2 from the F4 follow-ups,
   citing exact lines it had read in the local code.
2. Issue #1 became PRD §F5 and two `/tdd-ac` cycles on a branch.
3. Claude opened PR #3 with an AC-to-commit table, test results and `Fixes #1`. Merging it closed
   #1.
4. During F5, Claude found that an unreadable `settings.json` also crashes the run, and filed #4.
   I reproduced the three cases locally, and Claude posted the results on #4.

This is where the skill and MCP fit together: every `/tdd-ac` report ends with follow-ups, and MCP
turns them into the backlog for the next run.

MCP also made permissions concrete. The demo ran in auto mode, yet every GitHub write stopped with
`Rule mcp__github__… from shared project settings overrides auto mode`, so I read each issue and PR
before it went public. Merge, push and file-change tools are denied, and the token cannot write
contents, so code reaches GitHub only through my own `git push`. The existing `deny` rules held
too: they refused a `git push` and an `rm -rf` that Claude tried.

Setup was harder than expected in two places. The first connection failed with "Authorization
header is badly formatted" because the environment variable held 118 characters instead of the
token's 93. And `/mcp` shows tool titles while rules need tool names, so a wrong name would silently
match nothing. I had Claude list the exact names first.

## What I would build next

1. **`/tdd-ac` v4** with the test check, plus a rule that when a green catches a wider exception
   than its test covers, the report proposes the missing red. I would test v4 on F6.
2. **F6 from issue #4** (settings-file read errors).
3. **A `/file-followups` skill** that reads the last `/tdd-ac` report, checks for duplicates and
   files the rest through MCP, with `ask` still gating each write. I did this by hand three times.
4. **For Project 3:** issue #2's live end-to-end tests, then MiniClaude's own skills loader and MCP
   client, so MiniClaude can run this workflow behind its own permission policy.
