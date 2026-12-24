---
title: How to make Claude Code run tests before saying done
---

# How to make Claude Code run tests before saying done

**Short answer:** a line in `CLAUDE.md` is advice and can be skipped. keelyard installs a `Stop` hook in
`.claude/settings.json`. If Claude Code changed files and there is no passing test run *after its last edit*, the
hook blocks the finish and says what is missing. A test run in the agent's own shell counts.

```bash
pipx install keelyard
cd your-project
keelyard init --agent claude
keelyard doctor
keelyard status
```

`keelyard uninstall claude` restores the config files it changed, byte for byte.

Prefer to write the hook yourself? Here is a [tested Stop hook script](claude-code-stop-hook-run-tests.md) and what it misses.

## Why does Claude Code say "done" when the tests fail?

The agent decides when to stop. Instructions in `CLAUDE.md` get skipped on long tasks or after compaction. A hook
runs outside the model, so the finish condition is checked every time.

## What does the hook check, and what does it miss?

A passing test run on the current files, recorded after the last edit. The proof stays open when tests are deleted,
when the number of test functions or assertions drops, when new `skip`/`xfail`/`only` markers appear, or when fewer
tests run than before. It does **not** catch every weakening: changing an expected value still looks fine. If the
project has no tests, the gate has nothing to check. See [Guarantees and limits](../guarantees.md).

## Does this replace CI?

No. CI still runs the suite after the fact, usually on a pull request. keelyard only moves the "did the tests pass
after the last change?" check into the agent's loop.

## Is this checked against real Claude Code?

Yes. Claude Code is run end to end in CI on every push, against a local scripted model (no API key): the gate blocks
a finish without proof and opens after a passing run.

The same hook also wires [Codex](../codex.md) and OpenCode. Generic write-up (all three agents, MCP checklist tools):
[Make an agent prove its work](make-ai-coding-agent-prove-its-work.md). Setup: [Claude Code in 2 minutes](../claude-code.md).
