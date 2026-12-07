---
name: tdd-ac
description: Run one strict TDD cycle (red, green, refactor) for a single acceptance criterion from docs/PRD.md in the MiniClaude repo, stopping for the user's approval before every commit. Use when the user types /tdd-ac followed by a feature and an AC, for example /tdd-ac F3 AC1.
argument-hint: F3 AC1
disable-model-invocation: true
---

# /tdd-ac: one acceptance criterion, red → green → refactor (v3)

Target: **$ARGUMENTS**

Drive exactly one acceptance criterion (AC) from `docs/PRD.md` through strict TDD. Every line of
production code must be required by a test that failed first, and the git history must show it.

## Expected behavior

- At most three commits: `test(<scope>): red - …`, `feat(<scope>): green - …` and, only when there
  is something real to clean up, `refactor(<scope>): …`.
- Before each commit, show the staged diff summary (`git diff --staged --stat`) and the proposed
  commit message, then **stop and wait** for the user's explicit approval. Approval of one commit
  does not cover the next.
- End with a short report (see step 5).

## Constraints

- Work on this one AC only. If it depends on another AC that is not done yet, stop and say so.
- No production code before the red commit exists.
- Change files with the Edit and Write tools, not with shell redirection (`cat >>`, `sed -i`,
  heredocs), so every change shows up as a reviewable diff.
- Stage files by name (`git add <path>`), never `git add -A` or `git add .`. Untracked files you
  did not create in this cycle (screenshots, notes) are the user's; never stage them.
- Do not add dependencies, `git push`, amend or rebase, or read or edit `.env`. Importing a package
  that `pyproject.toml` does not list, even one that is already installed, is a decision for the
  user: ask first.
- No `Co-Authored-By` or other Claude attribution line in commit messages.
- Every number you report (tests passed, failed, skipped, coverage) is quoted from the command
  output you saw in this cycle. Do not pipe test output through `tail` or `head`. If a number is
  not in the output, say so; never estimate it.
- Follow CLAUDE.md: coding conventions, test layout (`tests/` mirrors `src/miniclaude/`) and the
  "done" definition.

## Steps

### 0. Preflight

Run `git status --short` and `uv run pytest`. Do not add `-q`: `pyproject.toml` already sets
`addopts = "-q"`, and a second `-q` hides the summary line with the test count.

- **Stop** if any file is staged, if a tracked file under `src/` or `tests/` is modified, or if
  the suite is red. Report what you found; do not start a cycle on top of unrelated code changes.
- **Do not stop** for untracked files elsewhere (for example `docs/hw5/screenshots/`). Mention
  them in one line and continue; they stay untracked.

### 1. Understand the AC

Find the feature section and the AC in `docs/PRD.md` and quote the AC. Say which module the
code will most likely go in, which test file mirrors it, and what the smallest change that
satisfies the AC looks like. If the AC is missing or ambiguous, stop and ask.

### 2. Red

1. Write only the test(s) for this AC. Name each test after the behavior it checks and tag it
   with the AC ID in a comment, for example `# F3-AC1`.
2. Run the new tests. Each must fail **for the right reason**: an assertion that shows the
   missing behavior, or a missing name the green step will add. A typo, a broken fixture or an
   import error elsewhere is not a valid red; fix the test instead.
3. If a part of the AC is already true, a test for it alone would pass at once. That is a guard,
   not a red: say so, and either fold it into a test that also checks the missing behavior, or
   put it next to at least one genuinely failing test, or move it to its own `test(<scope>): …`
   commit.
4. `uv run ruff check .` and `uv run ruff format --check .` must be clean.
5. Stage the tests, show the diff summary and the message
   `test(<scope>): red - <Feature>-<AC> <short description>`, and wait for approval.

### 3. Green

1. Write the minimum production code that makes the red tests pass.
2. Self-review before staging: list every branch or line that no test requires, including
   defensive code that line coverage would count as covered. Remove it, and propose a separate
   red for it if it matters.
3. Run the full done check: `uv run pytest`, `uv run ruff check .`,
   `uv run ruff format --check .`, `uv run mypy src tests`. All must pass.
4. Stage, show the diff summary and the message
   `feat(<scope>): green - <Feature>-<AC> <short description>`, and wait for approval.

### 4. Refactor

Review the code this cycle touched **and the code earlier cycles of the same feature added**
(`git log --oneline -- <file>` shows them). Check each of these:

- duplication, naming, or an expression that should become a helper;
- **leftovers**: an argument, branch, import or comment that an earlier green needed but that has
  no effect any more (for example an option whose output the code no longer reads);
- docstrings and comments that no longer describe the code.

A refactor changes no behavior and no tests. If there is nothing worth doing, write
"Refactor: skipped" and say which of the checks above you made. Otherwise run the full done
check, stage, show the message `refactor(<scope>): <what>`, and wait for approval.

### 5. Report

Finish with:

- the commits made (hash and subject), or which steps are still waiting for approval;
- pytest's summary line, quoted exactly, and the coverage of the modules this cycle touched
  (`uv run pytest --cov=miniclaude --cov-report=term-missing`);
- follow-ups: guard tests, extra reds you proposed, and anything you noticed but left alone;
- if this was the feature's last AC: say the feature is complete and list every commit of the
  feature. Do not update CLAUDE.md or other docs yourself; suggest it as a follow-up.

`<scope>` is the package or module the production code lives in, for example `permissions`,
`prompt`, `cli` or `loop`.
