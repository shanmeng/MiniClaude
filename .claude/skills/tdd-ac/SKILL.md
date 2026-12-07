---
name: tdd-ac
description: Run one strict TDD cycle (red, green, refactor) for a single acceptance criterion from docs/PRD.md in the MiniClaude repo, stopping for the user's approval before every commit. Use when the user types /tdd-ac <feature> <AC>, for example /tdd-ac F3 AC1.
argument-hint: <feature> <AC>, e.g. F3 AC1
disable-model-invocation: true
---

# /tdd-ac: one acceptance criterion, red → green → refactor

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
- Do not add dependencies, `git push`, amend or rebase, or read or edit `.env`.
- No `Co-Authored-By` or other Claude attribution line in commit messages.
- Follow CLAUDE.md: coding conventions, test layout (`tests/` mirrors `src/miniclaude/`) and the
  "done" definition.

## Steps

### 0. Preflight

Run `git status --short` and `uv run pytest -q`. If the tree is not clean or the suite is red,
stop and report; do not start a cycle on top of unrelated changes.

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
3. If a test passes already, say so. It is a guard, not a red: keep it only next to at least one
   genuinely failing test, or move it to its own `test(<scope>): …` commit.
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

Look for real clean-up in the code this cycle touched: duplication, naming, a helper that
should be extracted. A refactor changes no behavior and no tests. If there is nothing worth
doing, write "Refactor: skipped" with a one-line reason and make no commit. Otherwise run the
full done check, stage, show the message `refactor(<scope>): <what>`, and wait for approval.

### 5. Report

Finish with:

- the commits made (hash and subject), or which steps are still waiting for approval;
- the test count and the coverage of the modules this cycle touched
  (`uv run pytest --cov=miniclaude --cov-report=term-missing`);
- follow-ups: guard tests, extra reds you proposed, and anything you noticed but left alone.

`<scope>` is the package or module the production code lives in, for example `permissions`,
`prompt`, `cli` or `loop`.
