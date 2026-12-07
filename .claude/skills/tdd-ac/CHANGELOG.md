# /tdd-ac changelog

The skill Claude Code loads is `SKILL.md` (the current version). Earlier versions are kept in
`versions/` for comparison; they are not loaded as skills. Screenshots are in
`docs/hw5/screenshots/`.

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
stop before every commit. See `versions/v1.md`.
