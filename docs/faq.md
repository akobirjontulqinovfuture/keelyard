# FAQ

Short answers to the questions people ask about keelyard. Every claim links to the page with the details.

## What is keelyard?

keelyard is an open-source (Apache-2.0) command-line tool and MCP server that makes AI coding agents
(Claude Code, Codex CLI and OpenCode) prove their work with a passing test run before they can finish, snapshots
every edit so any step can be undone, and trims noisy tool output. It runs locally, with no telemetry.

## How do I make AI coding agents verify their work?

Give the agent a gate it cannot talk its way past. keelyard's proof gate is a hook that runs when the agent tries
to finish: if files changed and no passing test run happened after the last edit, the agent is sent back with what
is missing. The agent can also record the user's request as a checklist (`proof_requirements`) and attach evidence
to each item (`proof_check`). Works with Claude Code, Codex CLI and OpenCode. See [Proof gate](guide/proof.md).

## How do I make Claude Code or Codex prove the tests pass before it says "done"?

Install keelyard and wire it into the project:

```bash
pipx install keelyard
keelyard init --agent claude     # or: --agent codex
```

This adds a `Stop` hook. When the agent changed files and tries to finish without a passing test run after its
last edit, the hook blocks it and says what is missing. A test run in the agent's own shell counts as proof.
See [Proof gate](guide/proof.md), [Claude Code in 2 minutes](claude-code.md) and [Codex in 2 minutes](codex.md).

## Can the agent cheat by deleting or weakening tests?

keelyard keeps the proof open when tests are deleted, when there are fewer test functions or assertions, when new
`skip`/`xfail`/`only` markers appear, or when fewer tests run than before. It does **not** catch every weakening:
changing an expected value still looks fine. Details: [Guarantees and limits](guarantees.md).

## How do I roll back changes a Claude Code or Codex agent made?

keelyard snapshots the project after every edit and shell command, in a separate git directory
(`.keelyard/shadow.git`), so your own `.git` is never touched.

```bash
keelyard rewind list
keelyard rewind to 3
```

A rewind first snapshots the current state, so it can be undone too. Snapshots hold files only: databases,
pushed commits and package installs are not restored. See [Rewind](guide/rewind.md).

## Is there an MCP server for agent proof and rollback?

Yes: `keelyard mcp` is a stdio MCP server. Its default tools include `proof_requirements`, `proof_check`,
`proof_run_tests` and `proof_status` (prove the work), `rewind_list` and `rewind_to` (undo), plus `read_file`,
`run_compact` and `find_symbol`. `keelyard init` registers it for Claude Code, Codex and OpenCode. It is listed in
the official MCP Registry as `io.github.akobirjontulqinovfuture/keelyard`. Full list: [MCP reference](mcp.md).

## How do I reduce the tokens a coding agent uses?

keelyard's `lean` preset (the default for `init`) caps tool output, filters noisy logs (test runners, git, package
managers) and gives the agent smaller code views. On our own benchmark of six tasks run in OpenCode
(3–8 runs per setup), whole-session tokens went from 267,525 to 52,745 (−80%) with equal or better correctness.
That is one benchmark on one agent with small samples; savings on Claude Code and Codex are not measured yet.
See [Benchmarks](BENCHMARKS.md) and [Presets](guide/presets.md).

## Does it need an API key or send my code anywhere?

No. keelyard runs on your machine and makes no network calls, except to model endpoints you configure yourself
for the optional `swarm` and `coop` commands. The end-to-end checks in CI use a local scripted model, so they
need no key either.

## Which agents and platforms are supported?

Claude Code, Codex CLI and OpenCode, on Linux, macOS and Windows, with Python 3.11+. Claude Code and Codex are
checked end to end in CI on every push with the real CLIs. See [For agents](guide/agents.md).

## How is keelyard different from other tools?

Most related tools do one thing: shrink output, pack the repo, or track usage. keelyard's main job is the proof
gate plus undo, with output trimming as a side benefit. See [Alternatives](alternatives.md).

## How do I remove it?

`keelyard uninstall claude` (or `codex`, `opencode`) restores the files `init` changed. `keelyard uninstall
--global` does the same for user-level config.

## How do I catch an agent that says the tests passed when they didn't?

`keelyard audit` reads the session transcript and compares clear claims ("all tests passed", "I didn't change
the tests") with the recorded test run and the test inventory. Hypotheticals ("if the tests pass") are ignored.
The Stop hook adds a false claim to the proof-gate message. See [Session trust](guide/session-trust.md).

## Can I cap how many tokens a coding-agent session may use?

Yes, optionally. Set `[budget].max_tokens` (or `max_usd` with your own `[prices]`) in `.keelyard/config.toml`.
When the cap is crossed, further edits and shell commands are denied; Stop and rewind still work. Caps default
to off. Spend is read from the agent's transcript when keelyard knows its path. See [Session trust](guide/session-trust.md).


## How is keelyard different from Claude Code /rewind or OpenCode /undo?

Those commands undo edits from that agent's own session. keelyard snapshots every edit and shell command, across
Claude Code, Codex and OpenCode, in a separate `.keelyard/shadow.git` directory, and the rewind itself can be undone.
It does not replace the built-in commands. See [Alternatives](alternatives.md) and [Rewind](guide/rewind.md).

## Does keelyard work with Cursor, Copilot or other agents?

Not today. `keelyard init` wires Claude Code, Codex CLI and OpenCode only. See [For agents](guide/agents.md).

## What if my project has no tests?

The proof gate can only check what your test suite checks. You can still use rewind (file snapshots) and output
trimming. See [Guarantees and limits](guarantees.md).

## Is keelyard a memory MCP server?

No. Some MCP tools store or recall session memory. keelyard can [search past sessions and add up usage from local
logs](guide/memory.md), but its main job is the proof gate plus undo. A memory tool can be used next to it.
See [Alternatives](alternatives.md).

## Is keelyard a sandbox or a security boundary?

No. It runs as your user. Snapshots omit secrets such as `.env` and keys, but keelyard does not isolate the agent.
See [Guarantees and limits](guarantees.md).
