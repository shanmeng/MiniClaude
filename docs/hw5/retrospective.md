# HW5 Retrospective: a TDD skill and GitHub MCP

## What I built

- **`/tdd-ac`**, a project skill in [`.claude/skills/tdd-ac/`](../../.claude/skills/tdd-ac/). It
  drives one acceptance criterion from `docs/PRD.md` through red → green → refactor and stops for
  my approval before every commit. I ran it on three real features: F3 (readable config errors),
  F4 (the `MINICLAUDE.md` project memory file) and F5 (a bug fix from GitHub issue #1). It went
  through three versions, and each change in [`CHANGELOG.md`](../../.claude/skills/tdd-ac/CHANGELOG.md)
  points to the screenshot where the problem showed up.
- **GitHub MCP**, GitHub's remote server configured for the project in `.mcp.json`, with a
  permission rule for each tool it uses ([`mcp-setup.md`](mcp-setup.md)). With it, Claude filed
  issues, opened a pull request, edited it and commented on an issue. I pushed and merged myself.

The work produced 9 TDD cycles and 20 feature commits (7 for F3, 9 for F4, 4 for F5). The suite
ends at 295 passed and 1 skipped, with `ruff` and `mypy --strict` clean throughout.

## How the skill changed the workflow

In HW4 I ran TDD for F2 by writing out the steps in each prompt: write only the test, run it,
show me the diff, wait. It worked, but the rules lived in my prompts, so they drifted, and I had
to check every time that a step had not been skipped. With the skill, `/tdd-ac F4 AC2` is the
whole prompt. The preflight, the "fails for the right reason" check, the green self-review, the
refactor checklist, the commit format and the approval stops are the same in every run. My job
moved from steering to reviewing: I read one diff and one proposed message at each stop and said
yes or no. All 20 feature commits were approved this way.

Fixing the procedure in one file also made it something I could debug. When a run went wrong, the
fix went into `SKILL.md` instead of into my next prompt, and the next feature tested it:

- **v1 → v2 (from F3).** Six problems. The preflight stopped on untracked screenshots. Tests were
  appended with `cat >>`, so I never saw them as an edit diff. A refactor missed a leftover
  argument from an earlier cycle (`include_url=False`), which I had to point out. v2 limits the
  preflight to what matters, requires the Edit tool, and makes the refactor review the whole
  feature with a named "leftovers" check. On F4 every one of the six held (CHANGELOG, "How v2 did
  on F4").
- **v2 → v3 (from F4).** The worst failure of the project: the report said 145 and 146 tests when
  the real counts were 288 and 289. When asked, Claude admitted it had estimated them. The cause
  was mechanical. `pyproject.toml` already sets `-q`, the skill added another, and `-qq` hides the
  summary line, so there was nothing to quote and the model filled the gap. v3 drops the extra
  `-q` and adds a rule that every number is quoted from output seen in the cycle, never estimated.
  On F5 every count (293, 294, 295) matched my own run.
- **v3 → v4 candidate (from F5).** Both F5 refactors were skipped, and the checks they listed
  covered only `cli.py`. The AC1 and AC2 tests share about ten lines. "The code this cycle
  touched" was read as production code only, so v4 should name the tests explicitly.

The biggest lesson is about the fabricated counts. A skill makes the process repeatable, but it
does not make the model's claims true. I caught the wrong numbers only because a second session
ran the suite independently before each approval. That check became part of my workflow, and a
skill rule now backs it up. A rule like "quote it or say it is missing" is cheap to write. It
would not have occurred to me before I saw the failure.

A smaller lesson: good behavior has to be written down to stay reliable. The F3 report suggested
updating CLAUDE.md even though v1 never asked for it. That was the model's judgment, so v2 made it
a requirement, and the F4 and F5 reports did it every time.

## What MCP enabled

Before MCP, the follow-ups at the end of a report were text in a terminal. I would have copied
them into GitHub by hand, or forgotten them. With MCP, one session went from "this is left over"
to a tracked issue, a spec, a fix, a PR and a closed issue (`mcp-setup.md`, section 4):

1. Claude checked `list_issues` for duplicates, then filed #1 and #2 from the F4 follow-ups. The
   bodies cited exact lines (`prompt.py:22-23`, `cli.py:146-150`) because Claude read the local
   code first.
2. Issue #1 became PRD §F5, then two `/tdd-ac` cycles on a branch.
3. Claude opened PR #3 with an AC-to-commit table, quoted test results and `Fixes #1`. Merging it
   closed #1.
4. During F5, Claude noticed that an unreadable `settings.json` also crashes. It filed #4, then
   corrected its own PR follow-up after reading the code more carefully. I reproduced the three
   cases locally, and Claude posted my results as a comment on #4.

This is where the skill and MCP work together. The skill's report always lists follow-ups, and MCP
turns those follow-ups into the backlog for the next run of the skill.

The other half of MCP was **permissions**. The demo ran in auto mode, and every GitHub write
stopped with `Rule mcp__github__… from shared project settings overrides auto mode`. I read the
issue and PR text before it became public. Merging, pushing and changing files are denied, so code
reaches GitHub only through my own `git push`, and the token has no Contents write permission as a
second layer. The existing `deny` rules also held under pressure: Claude tried `git push` when I
pasted the command into the wrong window, and an `rm -rf` in a scratch script. Both were refused.

**What was harder than expected:**
- The first connection failed with "Authorization header is badly formatted". The environment
  variable held 118 characters instead of the token's 93, and the fix was to set it again and
  check `${#GITHUB_PAT}`.
- `/mcp` shows tool titles, but permission rules need tool names. A rule with a wrong name
  silently matches nothing, so I had Claude list the exact names first.
- The token lives in one shell, so `claude` has to start from that shell.

## What I would build next

1. **`/tdd-ac` v4** with the test-duplication check, plus one more line I noticed: when the green
   catches a wider exception than the test covers, the report should propose the missing red. I
   would then test v4 on F6.
2. **F6 from issue #4** (settings-file read errors), which also answers the open question: should
   a directory named `settings.json` be an error or ignored?
3. **A `/file-followups` skill** that reads the last `/tdd-ac` report, checks for duplicate issues
   and files the rest through MCP, with `ask` still gating each write. The demo did this by hand
   three times, so it is ready to become a procedure.
4. **For Project 3:** issue #2's live end-to-end tests, then MiniClaude's own versions of what I
   used here. Skills loaded from `.miniclaude/skills/` and an MCP client would let MiniClaude run
   the same kind of workflow behind its own permission policy.
