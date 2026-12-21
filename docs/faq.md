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

## What is the best MCP server to undo AI coding agent edits?

There is no single best tool. keelyard is a local MCP server that snapshots every edit and shell command into
`.keelyard/shadow.git` and exposes `rewind_list` and `rewind_to` for Claude Code, Codex CLI and OpenCode. Snapshots
hold files only. It is not a sandbox, and it does not wire Cursor or Copilot.
See [Undo AI coding agent edits](how-to/undo-ai-coding-agent-edits.md).

## How do I make Claude Code run tests before saying done?

Install keelyard and run `keelyard init --agent claude`. A `Stop` hook blocks the finish until a passing test run is
recorded after the last edit. A line in `CLAUDE.md` is not enough, because the model can skip it. Proof is only as
good as your tests. See [Make Claude Code run tests before saying done](how-to/make-claude-code-run-tests-before-done.md).

## How do I roll back Codex CLI changes without a git commit?

Codex CLI has no built-in undo today. keelyard snapshots every edit and shell command into `.keelyard/shadow.git`,
leaving your own `.git` alone. Use `keelyard rewind list` and `keelyard rewind to <n>`. Snapshots hold files only.
See [keelyard vs Codex CLI undo](compare/keelyard-vs-codex-undo.md).

## How do I reduce Claude Code token usage with output filters?

`keelyard init --preset lean` caps tool output and filters noisy logs, keeping failures and `file:line`. Whole-session
token cuts were measured on OpenCode 2 only (14.2× and 6.0× on two tasks, 15 October 2026). Claude Code and Codex
token savings are not measured yet. If you only want filters, rtk does that job and was slightly tighter on our
8-command measurement. See [Reduce Claude Code token usage](how-to/reduce-claude-code-token-usage.md) and
[keelyard vs rtk](compare/keelyard-vs-rtk.md).

## How do I see how many tokens my coding agent saved?

Run `keelyard gain` in your project. It adds up, on your machine, the estimated tokens keelyard kept out of the
model's context (filtered shell output, `keelyard run`, skipped repeat reads, and diffs sent instead of rereads),
today and all time, plus the test runs it recorded, the "done" claims the proof gate held back, and the steps you
can undo. `--global` covers every project on the machine; `--json` is for scripts. The token numbers are estimates
(about 4 characters per token), and nothing is sent anywhere. `keelyard gain` is on GitHub `main` (1.3.1); PyPI
still has 1.2.1, which does not include it. To use it now: `pipx install git+https://github.com/akobirjontulqinovfuture/keelyard`.

## How do I install keelyard as a Claude Code plugin?

Inside Claude Code, run `/plugin marketplace add akobirjontulqinovfuture/keelyard`, then
`/plugin install keelyard@keelyard`. The plugin registers the same hooks as `keelyard install claude` and the
keelyard MCP server, adds `/keelyard:gain`, `/keelyard:prove` and `/keelyard:undo`, and writes no files into your
project except `.keelyard/` (made on the first session in a git repo). It calls the `keelyard` CLI (or `uvx`/`pipx`
if it is not installed), so install that too. If `keelyard install claude` already wired the project, the plugin
stays quiet there, so no hook runs twice. Remove it with `/plugin uninstall keelyard@keelyard`.
See [Claude Code in 2 minutes](claude-code.md).

## Can I preview a rewind before doing it, or undo a rewind?

Yes. `keelyard rewind to <n> --dry-run` lists the files a rewind would restore or remove and touches nothing.
After a rewind, `keelyard rewind undo` takes that last rewind back: it goes to the snapshot keelyard saved just
before the rewind. These commands are on GitHub `main` (1.3.1); PyPI still has 1.2.1. See [Rewind](guide/rewind.md).

## What are the /keesite and /keepromo slash commands?

`keelyard install` copies two skills that ship with keelyard into the agent's slash-command folder: Claude Code `.claude/commands/<name>.md`, Codex `.codex/prompts/<name>.md`, and OpenCode `.opencode/command/<name>.md`. With `--global`, they go in the user-level command folders instead. `/keesite` asks the agent to build a website for the current project from facts in the repo. `/keepromo` asks the agent to make a 16:9 promo ad and short 9:16 vertical stories for the current project, also from project facts only. `keelyard uninstall` removes those copies and restores a file that was already there, unless the user edited it. `keelyard doctor` reports each command. These commands are on GitHub `main`; PyPI still has 1.2.1.
