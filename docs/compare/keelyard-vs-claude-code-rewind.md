---
title: keelyard vs Claude Code /rewind
---

# keelyard vs Claude Code /rewind

Claude Code's built-in checkpoints stay useful. keelyard does not replace them. It adds a file timeline that also
covers shell-made changes, works across Codex and OpenCode, and lives in a separate git directory.

| need | Claude Code `/rewind` | keelyard rewind |
|---|---|---|
| Undo an edit | Files Claude edited with its file tools, per prompt; also the conversation | Project files after every edit or shell command |
| Shell-only changes | Files changed only by Bash are not tracked | Snapshotted after each shell command |
| Subagent edits | Most subagent edits are not restored | Restored if they changed project files that were snapshotted |
| Other agents | Claude Code only | Claude Code, Codex CLI and OpenCode share one timeline |
| Your git repo | Not a git history tool | Writes only to `.keelyard/shadow.git`; your `.git` is never touched |
| Undo the undo | Depends on remaining checkpoints | A rewind first snapshots the current state, so it can be undone; `keelyard rewind undo` takes the last rewind back |
| Preview before undoing | Not compared here | `keelyard rewind to <n> --dry-run` lists the files a rewind would restore or remove and touches nothing |
| Databases, deploys, pushed commits | Not restored | Not restored. Files only; files over 20 MB are skipped |

`rewind undo` and `--dry-run` are on GitHub `main` (1.3.1); PyPI still has 1.2.1, which does not include them.

The Claude Code column follows [Claude Code's checkpointing docs](https://code.claude.com/docs/en/checkpointing).
Use `/rewind` (or Esc twice) for quick in-session undo, git for real history, and keelyard for the gap between them.

keelyard also installs a [Stop-hook proof gate](../how-to/make-claude-code-run-tests-before-done.md), which `/rewind`
does not do. Longer rollback how-to: [Roll back Claude Code or Codex changes](../how-to/roll-back-claude-code-codex-changes.md).
