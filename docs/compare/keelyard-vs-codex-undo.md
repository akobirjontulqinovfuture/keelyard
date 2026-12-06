---
title: keelyard vs Codex CLI undo
---

# keelyard vs Codex CLI undo

Codex CLI does not currently ship an undo command. Its experimental `/undo` was removed in 2026 and Codex reports
the feature as unavailable ([openai/codex#9203](https://github.com/openai/codex/issues/9203)). The practical options
are git, or a separate snapshot tool such as keelyard.

| option | what it restores | gaps |
|---|---|---|
| Codex `/undo` | Nothing today | Removed in 2026 |
| `git stash` / checkout / reset | The last commit | Work since the last commit is lost; untracked files need extra flags |
| Commit after every step | Anything committed | Noisy history, and agents do not reliably commit |
| **keelyard rewind** | Project files after every edit or shell command | Files only; databases, pushed commits and package installs are not restored; files over 20 MB are skipped |

Snapshots go to `.keelyard/shadow.git`. Your own `.git` is never touched.

```bash
pipx install keelyard
cd your-project
keelyard init --agent codex --codex-project-mcp
# In Codex, type /hooks once to trust the hooks.
keelyard rewind list
keelyard rewind to 9
```

The Codex path is checked in CI against a real Codex CLI binary, with a local scripted model and no API key. The
same install also adds a Stop hook that blocks finishing until a passing test run after the last edit is recorded.
How-to: [Roll back Codex changes](../how-to/roll-back-claude-code-codex-changes.md). Setup: [Codex in 2 minutes](../codex.md).
