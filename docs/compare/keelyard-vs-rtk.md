---
title: keelyard vs rtk
---

# keelyard vs rtk

[rtk](https://github.com/rtk-ai/rtk) is a per-command output filter. If you only want to shrink tool logs, use rtk.
keelyard also filters output, and it adds a proof gate and file rewind for Claude Code, Codex and OpenCode.

| | rtk | keelyard |
|---|---|---|
| Job | Per-command output filters | Proof gate and rewind, with output filters as part of the `lean` preset |
| 8-command measurement (ours) | 56,522 → 5,747 tokens | 56,522 → 5,901 tokens |
| Whole-session token savings | Not compared here | Measured on OpenCode 2 only (14.2× and 6.0× on two tasks, 15 October 2026). Claude Code: 11% and 24% fewer input tokens, 4% more on a tiny task (same scripted steps, 24 December 2026). Codex not measured yet |
| Test proof / "don't say done yet" | No | Stop hook blocks the finish until a passing run after the last edit |
| Undo agent edits | No | `keelyard rewind to <n>` from `.keelyard/shadow.git` |
| Local savings report | Not compared here | `keelyard gain`: estimated tokens kept out of context, recorded test runs, "done" claims held back, undoable steps (1.4.0 or later) |

The 8-command numbers are our measurement, reported in [Landscape](../landscape.md) and [Alternatives](../alternatives.md).
They are not rtk's own claim, and they are not averages over users. On that corpus rtk was slightly tighter. You can
use both; they are not mutually exclusive.

Token how-to, including how to reproduce the OpenCode session numbers: [Reduce Claude Code token usage](../how-to/reduce-claude-code-token-usage.md).
