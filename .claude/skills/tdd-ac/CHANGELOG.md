# /tdd-ac changelog

The skill Claude Code loads is `SKILL.md` (the current version). Earlier versions are kept in
`versions/` for comparison; they are not loaded as skills. Screenshots are in
`docs/hw5/screenshots/`.

## v3 (2026-12-06)

Written after running v2 on task 2, **F4 project memory file** (AC1–AC4, 9 commits from
`9404875` to `aa02088`). A small fix; see "How v3 did on F5" below for its first run.

| # | What happened with v2 | Evidence | Change in v3 |
|---|---|---|---|
| 7 | In F4 AC1 the preflight and green reported "145" and "146" tests; the real counts were 288 and 289. Asked to check, Claude said it had made the numbers up: `pytest -q` printed no summary line, and it estimated from the dots instead of saying so. In AC2 it traced the cause: `pyproject.toml` sets `addopts = "-q"`, so the skill's own `uv run pytest -q` became `-qq`, which hides the summary line. | `16-f4-ac1-green.png`, `17-f4-ac1-report-counts.png`, `18-f4-ac2-red.png` | Preflight runs `uv run pytest` without `-q`. New constraint: every reported number is quoted from output seen in this cycle, test output is not piped through `tail`/`head`, and a missing number is reported as missing, never estimated. The report quotes pytest's summary line. |

### How v3 did on F5

v3 ran on task 3, **F5 readable MINICLAUDE.md read errors** (GitHub issue #1, AC1–AC2, 4 commits
from `d11df3a` to `f08466d`, merged in PR #3).

| Check | Result on F5 with v3 | Evidence |
|---|---|---|
| 7. Reported numbers | Fixed: the preflight and each green quoted 293, 294 and 295 passed, 1 skipped. Every number matched an independent local run. | `38-f5-ac1-red.png`, `39-f5-ac1-green.png`, `42-f5-ac2-green.png` |
| Green self-review | Held: the AC1 green flagged that it catches `OSError` while only the directory case is tested, and asked before committing. | `39-f5-ac1-green.png` |
| Refactor keeps behavior | Held: merging the settings and prompt `try` blocks was rejected because it would also catch `OSError` from `load_policy`. | `40-f5-ac1-report.png` |
| Follow-ups | Held: the reports named a new bug (unreadable `settings.json`), which became issue #4. | `43-f5-report.png` |

**Gap found (v4 candidate, not yet made):** both refactor steps were skipped, and the checks they
listed covered only `cli.py`. The AC1 and AC2 tests share about ten lines and differ only in how
they create the bad file, which a `parametrize` would remove. v3 says "the code this cycle
touched", and the model read that as production code. v4 should say that the refactor review
includes the tests the feature added.

### How v2 did on F4

Each v1 issue was checked against the F4 run:

| v1 issue | Result on F4 with v2 | Evidence |
|---|---|---|
| 1. `&lt;` in autocomplete | Fixed: the description reads "…for example /tdd-ac F3 AC1. (project)". | `14-v2-autocomplete.png` |
| 2. Preflight stopped on screenshots | Fixed: with up to 13 untracked screenshots, every preflight noted them and went on. | `15-f4-ac1-red.png`, `21-f4-ac3-red.png` |
| 3. Tests edited through `cat >>` | Fixed: every file change used Write or Edit (`Update(...)`). | `15`, `18`, `21`, `25` |
| 4. Refactor missed leftovers | Fixed: each "Refactor: skipped" listed the checks made across all cycles of F4, and the AC3 refactor found an out-of-date module docstring from before F4. | `20-f4-ac2-report.png`, `23-f4-ac3-refactor.png`, `27-f4-report.png` |
| 5. Undeclared imports | Held: the AC3 red imported `pytest` and noted it is already a dev dependency. | `21-f4-ac3-red.png` |
| 6. Feature-complete report | Held: the AC4 report said F4 is complete, listed all 9 commits, and suggested the CLAUDE.md and architecture.md updates without making them. | `27-f4-report.png` |

## v2 (2026-12-06)

Written after running v1 on task 1, **F3 readable config errors** (AC1–AC3, 7 commits from
`985030e` to `5017154`). Every change below comes from something that happened in that run.

| # | What happened with v1 | Evidence | Change in v2 |
|---|---|---|---|
| 1 | The description's `<feature> <AC>` showed up as `&lt;feat…` in the `/` autocomplete list. | `02-tdd-ac-autocomplete.png` | No angle brackets in `description`; `argument-hint` is the example `F3 AC1`. |
| 2 | Preflight required a fully clean tree, so two untracked screenshots stopped the first run before any work, and the user had to grant a "one-off exception". | `03-f3-ac1-preflight-stop.png` | Preflight stops only for staged files, modified tracked files under `src/` or `tests/`, or a red suite. Unrelated untracked files are mentioned and left alone. Staging is by file name only, never `git add -A`. |
| 3 | The red steps appended tests with `cat >> … <<'EOF'` through Bash instead of the Edit tool, so the change was not shown as a normal edit diff. | `04-f3-ac1-red.png`, `10-f3-ac3-red.png` | New constraint: change files with Edit/Write, not shell redirection. |
| 4 | The AC2 refactor step skipped, but `include_url=False` (needed by the AC1 green) had no effect any more after AC2. The user had to point it out; it was removed in the AC3 refactor. | `09-f3-ac2-report.png`, `12-f3-refactor.png` | The refactor step now reviews code from earlier cycles of the same feature and has a checklist that names leftovers explicitly. "Skipped" must say which checks were made. |
| 5 | The AC3 refactor imported `ErrorDetails` from `pydantic_core`, which `pyproject.toml` does not list. Claude asked, but v1 only said "no new dependencies", which does not cover this case. | `12-f3-refactor.png` | Constraint made explicit: importing an undeclared package, even an installed one, is the user's decision. |
| 6 | After the last AC, the report summed up the whole feature and suggested updating CLAUDE.md as a follow-up. That was the right behavior, but v1 did not ask for it, so it depended on the model's judgment. | `13-f3-report.png` | The report step now requires it: say when the feature is complete, list all its commits, and suggest doc updates as follow-ups instead of making them in the cycle. |

What v1 already did well and v2 keeps unchanged: one AC per run, red that fails for the right
reason, guard tests kept out of reds (the AC2 report planned the AC3 red so that it was not a
guard), the green self-review, and an approval stop before every commit (all 7 F3
commits were approved first).

## v1 (2026-12-06, commit `1338d51`)

First version: preflight, understand the AC, red, green, refactor, report, with an approval
stop before every commit. See `versions/v1.md`; v2 is kept as `versions/v2.md`.
