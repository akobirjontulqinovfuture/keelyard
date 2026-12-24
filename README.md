<!-- mcp-name: io.github.akobirjontulqinovfuture/keelyard -->

[![akobirjontulqinovfuture/keelyard MCP server](https://glama.ai/mcp/servers/akobirjontulqinovfuture/keelyard/badges/score.svg)](https://glama.ai/mcp/servers/akobirjontulqinovfuture/keelyard)

<div align="center">

<a href="https://github.com/akobirjontulqinovfuture/keelyard">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/akobirjontulqinovfuture/keelyard/main/assets/brand/hero-dark.png">
    <img src="https://raw.githubusercontent.com/akobirjontulqinovfuture/keelyard/main/assets/brand/hero-light.png" alt="keelyard: coding agents prove their work before they say done" width="760">
  </picture>
</a>

### Your AI coding agent says "done". keelyard makes it prove it.

Tests must pass before Claude Code, Codex or OpenCode can stop. Any agent step is one command to undo. Noisy output is trimmed before it eats your tokens. Local, no telemetry, Apache-2.0.

[![PyPI](https://img.shields.io/pypi/v/keelyard?color=111111&label=pypi)](https://pypi.org/project/keelyard/)
[![Python](https://img.shields.io/pypi/pyversions/keelyard?color=111111)](https://pypi.org/project/keelyard/)
[![Downloads](https://img.shields.io/pypi/dm/keelyard?color=111111&label=downloads)](https://pypistats.org/packages/keelyard)
[![Stars](https://img.shields.io/github/stars/akobirjontulqinovfuture/keelyard?style=flat&color=111111)](https://github.com/akobirjontulqinovfuture/keelyard/stargazers)
[![CI](https://img.shields.io/github/actions/workflow/status/akobirjontulqinovfuture/keelyard/ci.yml?branch=main&label=ci&color=178A52)](https://github.com/akobirjontulqinovfuture/keelyard/actions/workflows/ci.yml)
[![Codex e2e](https://img.shields.io/github/actions/workflow/status/akobirjontulqinovfuture/keelyard/codex-e2e.yml?branch=main&label=codex%20e2e&color=178A52)](https://github.com/akobirjontulqinovfuture/keelyard/actions/workflows/codex-e2e.yml)
[![Claude Code e2e](https://img.shields.io/github/actions/workflow/status/akobirjontulqinovfuture/keelyard/claude-e2e.yml?branch=main&label=claude%20code%20e2e&color=178A52)](https://github.com/akobirjontulqinovfuture/keelyard/actions/workflows/claude-e2e.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/akobirjontulqinovfuture/keelyard/badge)](https://scorecard.dev/viewer/?uri=github.com/akobirjontulqinovfuture/keelyard)
[![License](https://img.shields.io/badge/license-Apache--2.0-111111)](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/LICENSE)

[Quickstart](#quickstart-30-seconds) · [Numbers](#measured-results-and-their-limits) · [Add-ons](#add-ons-opt-in) · [What it does](#what-it-does) · [Docs](https://akobirjontulqinovfuture.github.io/keelyard/) · [FAQ](https://akobirjontulqinovfuture.github.io/keelyard/faq/) · [Benchmarks](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/BENCHMARKS.md) · [Roadmap](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/ROADMAP.md)

<img src="https://raw.githubusercontent.com/akobirjontulqinovfuture/keelyard/main/docs/img/hero.gif" alt="keelyard in a terminal: init, the proof gate stopping an agent that deleted tests, rewind, then proven" width="760">

</div>

```bash
pipx install keelyard        # or: pip install keelyard
cd your-project && keelyard init   # wires every agent it finds
keelyard doctor                    # all green? use your agent as usual
```

Did your AI coding agent break something, skip the tests, or burn through tokens? keelyard is an open-source command-line tool and MCP server that stops AI coding agents (Claude Code, Codex CLI,
OpenCode) from finishing until a passing test run proves their work, snapshots every edit so any step can be undone,
and trims noisy tool output so sessions use fewer tokens. It runs locally, with no telemetry.

**Common questions:** [roll back Claude Code or Codex changes](https://akobirjontulqinovfuture.github.io/keelyard/how-to/roll-back-claude-code-codex-changes/) ·
[make Claude Code run tests before saying done](https://akobirjontulqinovfuture.github.io/keelyard/how-to/make-claude-code-run-tests-before-done/) ·
[write a Claude Code Stop hook that runs your tests](https://akobirjontulqinovfuture.github.io/keelyard/how-to/claude-code-stop-hook-run-tests/) ·
[undo agent edits without a git commit](https://akobirjontulqinovfuture.github.io/keelyard/how-to/undo-ai-coding-agent-edits/) ·
[reduce Claude Code token usage](https://akobirjontulqinovfuture.github.io/keelyard/how-to/reduce-claude-code-token-usage/) ·
[vs Claude Code /rewind](https://akobirjontulqinovfuture.github.io/keelyard/compare/keelyard-vs-claude-code-rewind/) ·
[vs rtk](https://akobirjontulqinovfuture.github.io/keelyard/compare/keelyard-vs-rtk/)

## Measured results (and their limits)

| measured | number | source |
|---|---|---|
| tokens saved by output filters on 8 real commands (pytest, cargo, ruff, git log, ...) | **50,621** | [`bench/overhead.json`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/bench/overhead.json) |
| fixed cost keelyard adds to a fresh session (MCP tools, guide, brief) | 2,052 tokens | same |
| Claude Code, all input tokens: explore, edit, test twice | **11% fewer** | [`bench/claude_code.json`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/bench/claude_code.json) |
| Claude Code, all input tokens: linter and verbose tests | **24% fewer** | same |
| Claude Code, all input tokens: tiny task, nothing to trim | 4% **more** | same |
| noisy commands until that cost is repaid (median) | 4 | same |
| whole-session input tokens, OpenCode `lean` preset, noisy 1,566-test task | **14.2× fewer** | [BENCHMARKS.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/BENCHMARKS.md) |

These are per-command and per-task measurements on our machines, not averages over real users. A session that runs no noisy command pays keelyard's fixed cost and saves nothing.
The Claude Code rows count every request the real `claude` binary sent while a scripted model took the same steps with and without keelyard; Claude Code loads MCP tool schemas on demand, so its fixed cost is about 510 tokens. They do not show how a real model's behaviour changes.

On OpenCode 2 with one free model (`opencode/big-pickle`), the `lean` preset cut whole-session input tokens
**14.2×** on a task with a noisy 1,566-test suite and **6.0×** on a small 66-test task (5 baseline vs 3 lean runs
each, Oct 15, 2026; all tests passed in every counted run). Uncached input fell less (9.5× and 4.5×). `lean` also
disables nine OpenCode built-in tools, which is part of the saving. **Codex token savings are not
measured yet.** Details and raw logs: [BENCHMARKS.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/BENCHMARKS.md).

**Reproduce in about 5 minutes** (offline, no API key):

```bash
git clone https://github.com/akobirjontulqinovfuture/keelyard && cd keelyard
pip install -e ".[dev]"
make bench   # output compression + snapshot speed on your machine; session table recomputed from raw logs
```

Tried it on your own project? [Share your results](https://github.com/akobirjontulqinovfuture/keelyard/issues/new?template=results.yml), good or bad.

## Why

Coding agents are fast, but they end sessions with "done" while tests are still red, and sometimes they delete
the test that was failing. keelyard sits between the agent and your repo:

- it **won't let the session end** until the tests pass on the files as they are now;
- it **snapshots every edit**, so a bad step is one `keelyard rewind to <n>` away;
- it **trims noisy output** so the context window holds errors, not 3,000 passing lines.

Local only, no telemetry, Apache-2.0.

## Works with Codex

```bash
pipx install keelyard && cd your-project
keelyard init --agent codex --codex-project-mcp
codex
```

`init` writes the hooks, the MCP server entry and an AGENTS.md block; in Codex, type `/hooks` once to trust the
hooks. Codex then works as usual. When it says "done" with red or unrun tests, keelyard's `Stop` hook sends it back;
a test run in Codex's own shell is the proof. Every edit is snapshotted, so `keelyard rewind to <n>` undoes a bad step.
Checked on **Codex CLI 0.165.0** by [`scripts/codex_e2e.py`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/scripts/codex_e2e.py): the real Codex
binary, a local scripted model, no API key, run in CI on every push.
**[Codex in 2 minutes →](https://akobirjontulqinovfuture.github.io/keelyard/codex/)**

**Works with Claude Code:** `keelyard init --agent claude` writes `.claude/settings.json` hooks, `.mcp.json` and a
CLAUDE.md block. Checked on Claude Code 2.1.358 by [`scripts/claude_e2e.py`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/scripts/claude_e2e.py) in CI on every push, no API key. **[Claude Code in 2 minutes →](https://akobirjontulqinovfuture.github.io/keelyard/claude-code/)** (OpenCode works too)


<!-- agent-install:start -->
## Install

```sh
pipx install keelyard   # or: python -m pip install --user keelyard
keelyard init --global
keelyard doctor --json
```

- `init --global` wires Claude Code (`~/.claude/settings.json`, `~/.claude.json`), Codex (`~/.codex/config.toml`, `~/.codex/hooks.json`) and OpenCode (`~/.config/opencode/`) for every project. It merges into existing files and keeps the original as `<file>.keelyard-backup`.
- Each git project sets itself up on its first agent session (config plus a first snapshot). Nothing else to run per project.
- Check: `keelyard doctor --json` should return `"ok": true`, with a `global` row per wired agent. Then restart your agent.
- Undo: `keelyard uninstall --global`.

**For AI coding agents:** only install keelyard if the user explicitly asked you to. Show them the commands above
and the files they change, and run them only after the user confirms. Details: [AGENTS-install.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/AGENTS-install.md).
<!-- agent-install:end -->

In the recording, the agent deletes three tests to get a green run and then tries to stop. keelyard blocks it,
`rewind to 2` brings the tests back, and the session ends with real evidence. Every line of output is real
(the agent's edits are replayed from [`docs/demo/hero.sh`](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/demo/hero.sh)).

## Quickstart (30 seconds)

```bash
pip install keelyard          # or pipx install keelyard
cd your-project
keelyard init --preset lean   # wires Claude Code, Codex and OpenCode; fewest tokens
keelyard doctor               # everything green?
```

**Claude Code plugin instead (no project files written):**

```text
/plugin marketplace add akobirjontulqinovfuture/keelyard
/plugin install keelyard@keelyard
```

The plugin runs the same hooks as `keelyard install claude` and adds `/keelyard:gain`, `/keelyard:prove` and
`/keelyard:undo`. It calls the `keelyard` CLI, so `pipx install keelyard` first (it falls back to `uvx keelyard`).
If a project is also wired with `keelyard install claude`, the plugin stays quiet there, so no hook runs twice.

**See what it did:** `keelyard gain` adds up, on your machine, the tokens keelyard kept out of the model's context
(filtered output, skipped repeat reads, diffs instead of rereads), the test runs it recorded, the "done" claims it held
back, and the steps you can undo. Token counts are estimates (about 4 characters per token). `--global` covers every
project. Before undoing, `keelyard rewind to <n> --dry-run` lists the files that would change, and
`keelyard rewind undo` takes the last rewind back.

Use your agent as usual. `keelyard status` shows the proof and the timeline; `keelyard uninstall <agent>`
gives your config files back byte for byte. Latest `main` instead of the PyPI release:
`pipx install git+https://github.com/akobirjontulqinovfuture/keelyard`.

> **Real runs (OpenCode 2, Windows, free model, $0):** with the lean preset, mean input tokens per session fell
> **14.2×** on a noisy 1,566-test task and **6.0×** on a small 66-test task (5 baseline vs 3 lean runs, all tests
> passing). Uncached input alone: 9.5× and 4.5×. Lean turns some agent tools off. No cost claim: the model was free.
> [BENCHMARKS.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/BENCHMARKS.md#lean-preset-v2-repeated-runs-oct-15-2026)

## What keelyard changes on your machine

<details>
<summary>Files it touches, network use, and how to uninstall</summary>

- **Only when you run `keelyard init` / `install <agent>`** (project) or **`keelyard init --global`** (user level).
  Nothing is written at pip install time; there are no install scripts or post-install hooks.
- Agent config it edits: hooks and MCP entries (`.claude/settings.json`, `.mcp.json`, `.codex/hooks.json`,
  `opencode.json`, or the `~/` equivalents with `--global`) and a block between `<!-- keelyard:start -->` and
  `<!-- keelyard:end -->` in `CLAUDE.md` / `AGENTS.md`. Originals are kept as `<file>.keelyard-backup`.
- Project state lives in `.keelyard/` (config, `shadow.git` snapshots). Snapshots use a separate git dir;
  your own `.git` is never read or written by rewind.
- Memory: `$XDG_DATA_HOME/keelyard/memory.db` (mode 600, redacted).
- Network: none by default and no telemetry. Only `swarm`/`coop` call a model endpoint, and only the one you configure.
- **Uninstall:** `keelyard uninstall <agent>` (project) or `keelyard uninstall --global`, then
  `pipx uninstall keelyard` and delete `.keelyard/` if you want the snapshots gone.

</details>

## What it does

- **Proof gate.** An agent that changed files cannot finish until the tests pass **on the current files**.
  Evidence is shown as test-verified, command-succeeded or agent-claimed. Deleted tests, new `skip`/`xfail`,
  removed assertions, changed test config and fewer tests run keep the proof open. Bundles are signed.
- **Rewind.** Every edit is snapshotted into `.keelyard/shadow.git` (your `.git` is never touched).
  `keelyard rewind to <n>` is itself undoable, backs up files snapshots can't hold, and survives being interrupted.
  Secrets (`.env`, keys) are never snapshotted.
- **Smaller context.** Filters for test runners, git, linters and search keep every error, warning and `file:line`
  ([tested on real logs](https://github.com/akobirjontulqinovfuture/keelyard/tree/main/tests/corpus)). JSON output is compacted losslessly. Re-reading an unchanged file costs one line.
  The agent is told to answer with results only (opt out: `--no-terse`).
- **Memory, usage, swarm, arena.** Search past sessions of all three agents, see token use from local logs,
  send small checked tasks to a free/cheap model, compare agents on one task.
- **Audit, risk, budget, watch, CI.** `keelyard audit` compares what the agent *claimed* about tests with the
  recorded runs (only clear claims; "if the tests pass" is ignored). Risky writes (tests, CI, secrets, lockfiles)
  are scored and snapshotted *before* the edit. Optional `[budget]` caps deny further edits when a token or
  dollar limit is crossed. `keelyard watch` is a live dashboard. `keelyard ci` writes a PR markdown report and
  can diff the test inventory against `main` in GitHub Actions, even when `.keelyard` was not uploaded.

### Without vs with keelyard

Longer comparisons, including built-in undo and other tools: [alternatives](https://akobirjontulqinovfuture.github.io/keelyard/alternatives/).

| | Without | With keelyard |
|---|---|---|
| Agent says "done" | You take its word, then run the tests yourself | It can't stop until tests pass on the current files; the proof is shown |
| Agent says "all tests passed" when they didn't | Easy to miss in a long transcript | `keelyard audit` flags the claim against the recorded run |
| Agent deletes or skips a failing test | Easy to miss in a long diff | Fewer tests, new `skip`/`xfail` or removed asserts keep the proof open |
| A step breaks something | `git stash`/manual undo, if you committed in time | `keelyard rewind to <n>`, and the rewind itself can be undone |
| 3,000 lines of passing test output | All of it goes into the context window | Errors, warnings and `file:line` kept, the rest collapsed |
| You want a skill pack or MCP server (superpowers, Context7, Serena...) | Copy files and edit JSON/TOML by hand for each agent | `keelyard add <name>`, license-checked; `keelyard remove` keeps your edits |

### How it plugs into each agent

| Agent | Hooks (gate, snapshots, filters) | MCP server |
|---|---|---|
| Claude Code | `.claude/settings.json` | `.mcp.json` |
| Codex | `.codex/hooks.json` (checked on Codex CLI 0.165.0) | `~/.codex/config.toml` (or `.codex/config.toml` with `--codex-project-mcp`) |
| OpenCode | `.opencode/plugins/keelyard.js` | `opencode.json` |

`keelyard init` writes these for you; `keelyard doctor` checks them.

**Read [what keelyard guarantees and what it doesn't](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/guarantees.md)** before you rely on it. In short:
snapshots undo files, not databases, migrations or deployed services; proof is only as good as your tests.

## Add-ons (opt-in)

`keelyard add --list` shows well-known skill packs, MCP servers and CLIs you can add in one command:
superpowers, Addy Osmani's agent-skills, Next.js, Gemini, Context7, Chrome DevTools, Exa, Tavily, Serena, qmd, Playwright CLI
and more. Nothing is added by default, licenses are respected (no-license repos are link-only), and `keelyard remove`
keeps your edits. See [Add-ons](https://akobirjontulqinovfuture.github.io/keelyard/guide/addons/).

<img src="https://raw.githubusercontent.com/akobirjontulqinovfuture/keelyard/main/docs/img/addons.gif" alt="keelyard add --list, then adding superpowers and context7, a link-only add-on, and remove" width="760">

## For agents and scripts

An MCP server (typed tools with examples), a short `CLAUDE.md`/`AGENTS.md` section, and for Claude Code a skill
and slash commands. Every CLI command takes `--json`; exit codes: `0` ok, `1` error, `2` usage, `3` a check failed.

## FAQ

**Does it work without git commits?** Yes. Snapshots live in `.keelyard/shadow.git`; your own `.git` is never read or written by rewind.

**Will it slow my agent down or cost tokens?** On a tiny task it costs a little (about 4% more input tokens in Claude Code); with test runs, linters and repeated reads it saves (11% to 24% in our runs, see the table above). Hooks are local Python calls.

**Does it send my code anywhere?** No. No telemetry, no network by default. Only `swarm`/`arena` call a model, and only the endpoint you configure.

**Can it undo a database migration or a deploy?** No. It undoes files. Read [what it guarantees](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/guarantees.md).

**How do I remove it?** `keelyard uninstall <agent>` gives your config files back byte for byte, then `pipx uninstall keelyard`.

More: [docs FAQ](https://akobirjontulqinovfuture.github.io/keelyard/faq/).

## Docs

[Documentation](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/index.md): one page per module, CLI and MCP reference, config, troubleshooting,
[benchmarks](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/BENCHMARKS.md), [per-agent capabilities](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/guarantees.md#per-agent).

## Inspirations

<details>
<summary>Projects whose ideas shaped keelyard (no code copied)</summary>

Ideas, not code: everything in keelyard is written from scratch. Thanks to
[rtk](https://github.com/rtk-ai/rtk) (filtered command output),
[caveman](https://github.com/JuliusBrussee/caveman) and SuperClaude (terse output),
[headroom](https://github.com/headroomlabs-ai/headroom) (content-aware compression, cache-stable context),
[projectmem](https://github.com/riponcm/projectmem) (warn before repeating a failed attempt),
[planning-with-files](https://github.com/OthmanAdi/planning-with-files) and
[context-mode](https://github.com/mksglu/context-mode) (state that survives compaction),
[aider](https://github.com/Aider-AI/aider) (repo map), [claude-mem](https://github.com/thedotmack/claude-mem)
(session memory), [ccusage](https://github.com/ccusage/ccusage) (usage from local logs) and
[cline](https://github.com/cline/cline) (checkpoints). Survey: [docs/research/ideas.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/docs/research/ideas.md).

</details>

## Contributing

Read [CONTRIBUTING.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/CONTRIBUTING.md) and the [roadmap](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/ROADMAP.md). Issues labeled
[good first issue](https://github.com/akobirjontulqinovfuture/keelyard/labels/good%20first%20issue) are a good start. Real command logs for the filter corpus are especially welcome.
Security issues: [SECURITY.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/SECURITY.md). Apache-2.0; third-party notices in [NOTICE](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/NOTICE).

### Contributors

<a href="https://github.com/akobirjontulqinovfuture/keelyard/graphs/contributors"><img src="https://contrib.rocks/image?repo=akobirjontulqinovfuture/keelyard" alt="keelyard contributors"></a>

Every merged PR lands here. New to open source? Pick a [good first issue](https://github.com/akobirjontulqinovfuture/keelyard/labels/good%20first%20issue); the steps are written out.

### Star history

If keelyard saved you a bad afternoon, a star helps other developers find it.

<a href="https://star-history.com/#akobirjontulqinovfuture/keelyard&Date"><img src="https://api.star-history.com/svg?repos=akobirjontulqinovfuture/keelyard&type=Date" alt="Star history chart" width="600"></a>
