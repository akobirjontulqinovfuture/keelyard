---
title: "Claude Code Stop hook that runs your tests (copy-paste script)"
description: "A tested Claude Code Stop hook that sends Claude back to work until the tests pass: settings.json, a short Python script, the infinite-loop guard, and the cases it misses."
---

# Claude Code Stop hook that runs your tests

**Short answer:** register a script under `hooks.Stop` in `.claude/settings.json`. When it exits with code 2, Claude
Code does not stop; it goes back to work with the script's stderr as the reason. The script below runs your tests
each time Claude tries to finish.

## The script

`.claude/hooks/tests_before_stop.py`:

```python
import json
import subprocess
import sys

TEST_CMD = [sys.executable, "-m", "pytest", "-q"]  # or ["npm", "test"], ["go", "test", "./..."]

event = json.load(sys.stdin)
if event.get("stop_hook_active"):  # already sent back once this turn: do not loop forever
    sys.exit(0)
run = subprocess.run(TEST_CMD, capture_output=True, text=True)
if run.returncode != 0:
    print("Tests fail, keep working:\n" + (run.stdout + run.stderr)[-3000:], file=sys.stderr)
    sys.exit(2)
```

`.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {"hooks": [{"type": "command", "command": "python3 .claude/hooks/tests_before_stop.py", "timeout": 600}]}
    ]
  }
}
```

## What does this script miss?

- **It gives up after one reminder.** The `stop_hook_active` guard prevents an endless loop, but it also lets the
  second "done" through, even if the tests are still red.
- **Deleted or skipped tests look green.** If the agent removes the failing test, the script passes.
- **It runs the suite on every reply,** also when you only asked a question and no file changed.

## A trap if you record test runs with PostToolUse

A common next step is to watch the agent's own `pytest` runs in a `PostToolUse` hook instead of running them again.
**Claude Code does not send `PostToolUse` for a Bash command that exits non-zero. It sends `PostToolUseFailure`**, with
the output in `error` instead of `tool_response` (seen on Claude Code 2.1.358). A hook that only listens to
`PostToolUse` never sees a red run, or the edit in `sed ... && pytest`. keelyard had this bug until 1.4.0; the
regression check is in [`scripts/claude_e2e.py`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/scripts/claude_e2e.py).

```json
{
  "hooks": {
    "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 .claude/hooks/record.py"}]}],
    "PostToolUseFailure": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 .claude/hooks/record.py"}]}]
  }
}
```

## Script or keelyard?

| | The script above | keelyard |
|---|---|---|
| Setup | 2 files, no install | `pipx install keelyard && keelyard init --agent claude` |
| Blocks "done" on red tests | once per turn | up to 3 times by default, then reports the proof as incomplete |
| Runs on question-only turns | yes | no, only when files changed |
| Notices deleted tests, new `skip`, removed assertions | no | yes, [with limits](../guarantees.md) |
| Undo a bad step | no | `keelyard rewind to <n>` |
| Codex and OpenCode | write it again | same command |

If your suite is fast and you trust the agent with your tests, the script is enough. More:
[make Claude Code run tests before saying done](make-claude-code-run-tests-before-done.md),
[Claude Code in 2 minutes](../claude-code.md).
