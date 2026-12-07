# HW5: GitHub MCP setup and demo

Claude Code talks to GitHub through GitHub's remote MCP server. The server is configured for this
project in [`.mcp.json`](../../.mcp.json), and each of its tools has a permission rule in
[`.claude/settings.json`](../../.claude/settings.json). Screenshots are in
[`screenshots/`](screenshots/).

## 1. Create a token

Create a fine-grained personal access token at
<https://github.com/settings/personal-access-tokens/new>:

- **Repository access:** only `MiniClaude`.
- **Permissions:** Issues read/write, Pull requests read/write, Contents read-only (Metadata
  read-only is added automatically).
- **Expiration:** 7 days is enough for the demo.

The token never goes into a file or a chat. It lives only in an environment variable of the shell
that starts `claude`:

```bash
read -s "GITHUB_PAT?Paste token: " && export GITHUB_PAT
echo ${#GITHUB_PAT}        # a fine-grained token is 93 characters
```

## 2. Add the server

Run this in the repo, outside `claude`. The single quotes keep `${GITHUB_PAT}` as a placeholder,
so `.mcp.json` contains no secret and can be committed:

```bash
claude mcp add --scope project --transport http github https://api.githubcopilot.com/mcp/ \
  --header 'Authorization: Bearer ${GITHUB_PAT}'
```

The result is:

```json
{
  "mcpServers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": { "Authorization": "Bearer ${GITHUB_PAT}" }
    }
  }
}
```

Start `claude` from the same shell. It asks once whether to trust the project's new MCP server
(`28-mcp-add-and-trust.png`). Choose **Use this MCP server**, not "all future MCP servers". Then
`/mcp` should show `✔ github` with 47 tools (`30-mcp-github-connected.png`,
`31-mcp-github-details.png`).

### Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `✘ failed`: `Authorization header is badly formatted` (`29-mcp-failed-bad-header.png`) | `GITHUB_PAT` was empty, or held extra text (here it was 118 characters instead of 93) | `/exit`, set the variable again, check the length, restart `claude` |
| `!echo …` typed at the zsh prompt runs an old command | In zsh, `!echo` is history expansion. `!` is only Claude Code's shell prefix inside `claude` | Type shell commands at the `%` prompt without `!` |
| `read -s` typed into Claude Code's prompt does nothing | Claude's Bash tool can't take typed input, and each of its commands runs in a fresh shell | Run `read -s` in the terminal before starting `claude` |

## 3. Permissions

`/mcp` → `github` → **View tools** lists tool titles (`32-mcp-github-tools.png`), but permission
rules need tool names, so Claude listed the exact `mcp__github__*` names
(`33-mcp-github-tool-names.png`). The rules in `.claude/settings.json`:

| Rule | Tools | Why |
|---|---|---|
| `allow` (21) | `get_me`, `get_commit`, `get_file_contents`, `get_label`, `get_latest_release`, `get_release_by_tag`, `get_tag`, `issue_read`, `list_branches`, `list_commits`, `list_issue_fields`, `list_issue_types`, `list_issues`, `list_pull_requests`, `list_releases`, `list_tags`, `pull_request_read`, `search_code`, `search_commits`, `search_issues`, `search_pull_requests` | Reading the repo can't change anything. |
| `ask` (10) | `issue_write`, `sub_issue_write`, `add_issue_comment`, `update_issue_comment`, `create_pull_request`, `update_pull_request`, `pull_request_review_write`, `add_comment_to_pending_review`, `add_reply_to_pull_request_comment`, `request_copilot_review` | Anything written on GitHub is public, so each write is shown to me first. |
| `deny` (9) | `merge_pull_request`, `push_files`, `create_or_update_file`, `delete_file`, `create_branch`, `update_pull_request_branch`, `create_repository`, `delete_repository`, `fork_repository` | Code reaches GitHub only through my own `git push`, and only I merge. The token has no Contents write permission either, so this is a second layer. |

Tools with no rule (teams, collaborators, user and repository search, secret scanning) fall back to
Claude Code's default handling.

`ask` rules matter because the demo ran in **auto mode**. Every write prompt said
`Rule mcp__github__… from shared project settings overrides auto mode`
(`35-mcp-issue-write-ask.png`, `46-mcp-create-pr-ask.png`, `51-mcp-update-pr-ask.png`). The
existing `deny` rules also held: `git push` (`44-push-denied-by-rule.png`) and an `rm -rf` in a
scratch script were refused.

## 4. Demo: from follow-up to merged fix

| Step | Who | What | Evidence |
|---|---|---|---|
| 1 | Claude via MCP | Checked with `list_issues` that no issue existed, then filed [#1](https://github.com/shanmeng/MiniClaude/issues/1) (bug: an unreadable `MINICLAUDE.md` crashes `miniclaude run`) and [#2](https://github.com/shanmeng/MiniClaude/issues/2) (enhancement: live end-to-end tests), the follow-ups left from F4. Each `issue_write` asked first. | `34`–`37` |
| 2 | Me + Claude | Turned issue #1 into PRD §F5 on branch `fix/1-miniclaude-md-read-errors`. | `abb9b81` |
| 3 | Claude with `/tdd-ac` | Built F5-AC1 and F5-AC2, one red and one green commit each. | `38`–`43` |
| 4 | Me | Pushed the branch (Claude's `git push` is denied). | `44` |
| 5 | Claude via MCP | Opened [PR #3](https://github.com/shanmeng/MiniClaude/pull/3) with an AC-to-commit table, test results and `Fixes #1`. `create_pull_request` asked first. | `45`–`48` |
| 6 | Claude via MCP | Filed [#4](https://github.com/shanmeng/MiniClaude/issues/4) for a bug it found during F5: an unreadable `settings.json` behaves three different ways. Then it pointed PR #3's follow-up at #4 and posted my local reproduction as a comment on #4. | `49`–`52` |
| 7 | Me | Merged PR #3 with `gh pr merge 3 --merge`. GitHub closed #1 automatically, "completed in #3". | `53`, merge commit `8665708` |

Open after the demo: #2 (planned for Project 3) and #4 (the next feature, F6).
