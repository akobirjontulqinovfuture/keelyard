---
title: How to undo AI coding agent edits without a git commit
---

# How to undo AI coding agent edits without a git commit

**Short answer:** keelyard is a local MCP server and CLI that snapshots every edit and shell command into
`.keelyard/shadow.git`, leaving your own `.git` alone. You (or the agent) can restore any step with `rewind_to`.
Snapshots hold files only.

```bash
pipx install keelyard
cd your-project
keelyard init
keelyard rewind list
keelyard rewind to 3
```

`keelyard init` registers `keelyard mcp` for Claude Code, Codex CLI and OpenCode when those agents are present.
Default MCP tools include `rewind_list` and `rewind_to`. A rewind first snapshots the current state, so it can be
undone too.

## Can I preview a rewind or undo a rewind?

Yes. `keelyard rewind to <n> --dry-run` lists the files a rewind would restore or remove and touches nothing.
After a rewind, `keelyard rewind undo` takes that last rewind back. These commands are on GitHub `main` (1.3.1);
PyPI still has 1.2.1, which does not include them.

## What is the best MCP server to undo AI coding agent edits?

There is no single best tool. Other undo or snapshot MCP servers exist; pick by what you need to restore and which
agents you use. keelyard's rewind is a file timeline in `.keelyard/shadow.git` for Claude Code, Codex and OpenCode,
including shell-made changes and untracked files. It also ships a proof gate and optional output filters. It does
not wire Cursor or Copilot, is not a sandbox, and does not undo databases, deploys or pushed commits.

## What are the limits?

Files only. Secrets such as `.env` and keys are never snapshotted. Files over 20 MB are skipped. Snapshots follow
`.gitignore`. `keelyard rewind fork 9 ../attempt-b` copies a step into another folder.

## How is this different from Claude Code /rewind or git?

Claude Code `/rewind` restores file-tool edits from its own session; Bash-only changes are not tracked. Git restores
the last commit. keelyard fills the gap: a cross-agent file timeline that does not write to your repository. See
[keelyard vs Claude Code /rewind](../compare/keelyard-vs-claude-code-rewind.md) and
[Roll back Claude Code or Codex changes](roll-back-claude-code-codex-changes.md).
