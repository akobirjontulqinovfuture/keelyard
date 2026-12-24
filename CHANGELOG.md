# Changelog

## 1.4.0 (Dec 24, 2026)

First PyPI release since 1.2.1: it also brings everything from 1.3.0 and 1.3.1 below (`audit`, `risk`, `budget`, `watch`, `ci`).

- **Proof gate, Claude Code: failed commands now count.** Claude Code reports a command that exits non-zero through
  `PostToolUseFailure`, which keelyard did not listen to. So a red test run was never recorded, and an agent that edited
  and tested in one command (`sed ... && pytest`) could break the code, see the tests fail and still finish with "Done".
  Both the edit and the failing run are now recorded and hold the gate. **Already installed? Rerun
  `keelyard install claude` (or `keelyard init --global`)**; `keelyard doctor` warns until you do.
- **Claude Code token benchmark.** `python bench/claude_code.py` counts every request the real `claude` binary sends with
  and without keelyard, no API key needed. It found the fixes below; results and limits are in `BENCHMARKS.md`.
- **Output filters now recognise what agents really type:** `.venv/bin/python -m pytest`, `cd app && pytest`,
  `timeout 60 pytest`, `FOO=1 uv run pytest | tail -50`. When several programs share the output (`pytest && ruff check .`)
  no program-specific filter is used, so one tool's filter cannot drop another's errors.
- **Long output in Claude Code is filtered whole.** Claude Code hands hooks a cut-off `stdout` and keeps the rest in a
  file. keelyard filtered the cut part as if it were everything (missing commits in `git log`), and could miss the
  "passed" line of a long test run. It now reads the file.
- **Your `AGENTS.md` stays in force.** Claude Code ignores `AGENTS.md` once a `CLAUDE.md` exists, so creating one for
  keelyard's block switched the project's own rules off. The block now imports `@AGENTS.md` in that case. Rerun
  `keelyard init` if this affects you.
- **Slow test suites no longer block hooks.** In `lean`, keelyard runs the tests at session start and after edits. A suite
  over 20 seconds is now left to the agent; before, the hook was killed after 30 s each time and the brief was lost.
- **Smaller footprint.** Shorter rules, not repeated in the brief; slash command descriptions stay out of the context
  (type `/keesite` or `/keepromo` to use them); the project map lists code before assets; a big project no longer gets
  random small files in the brief.
- **Faster hooks.** `keelyard hook`, which runs around every agent tool call, no longer loads `asyncio` or builds the
  whole CLI parser first.
- **Docs.** New page: a tested [Claude Code Stop hook that runs your tests](docs/how-to/claude-code-stop-hook-run-tests.md),
  with the cases it misses. Structured data on how-to pages no longer lists script or JSON lines as steps, and page
  descriptions with double quotes are no longer cut short.
- **`keelyard gain`.** One command shows what keelyard did in this project: estimated tokens kept out of the model's
  context (filtered shell output, `keelyard run`, skipped repeat reads, diffs sent instead of rereads), today and all
  time, plus recorded test runs, "done" claims held back by the proof gate, and undoable steps. `--global` adds up every
  project on the machine; `--json` for scripts. The ledger is a local `.keelyard/gain.jsonl`; `KEELYARD_NO_GAIN=1`
  turns it off. Nothing is sent anywhere.
- **Rewind preview and undo.** `keelyard rewind to <n> --dry-run` lists the files a rewind would restore or remove
  and touches nothing; `keelyard rewind undo` takes the last rewind back.
- **Claude Code plugin.** `/plugin marketplace add akobirjontulqinovfuture/keelyard` then
  `/plugin install keelyard@keelyard` wires the same hooks as `keelyard install claude` without writing project files,
  with `/keelyard:gain`, `/keelyard:prove` and `/keelyard:undo`. A project already wired by `keelyard install claude`
  or `init --global` keeps its own hooks; the plugin's stay silent there.
- **Docs (GEO).** How-to pages for making Claude Code run tests before saying done and undoing agent edits without a git commit, plus comparisons vs Claude Code `/rewind`, Codex undo and rtk. FAQ answers use the wording people type into assistants. The docs hook now also emits HowTo JSON-LD on how-to pages.
- **Docs (GEO).** Expanded the alternatives page (vs doing nothing, vs built-in undo, vs output/memory tools), added FAQ answers for Cursor/Copilot support, no-test projects, memory MCP tools and sandbox limits, and pointed PyPI at the marketing site. The docs hook already emits JSON-LD, robots.txt, llms.txt and llms-full.txt.
- **Codex hooks.** Hook results for Codex no longer use the Claude-only `updatedToolOutput` field, which made Codex mark
  the hook as failed; patch bodies are read from `tool_input.command`; Codex shell output is filtered like Claude's
  (#11, thanks @Mr-Neutr0n).
- **Docs.** Monorepo `.keelyard/config.toml` example in `docs/config.md` (#10, thanks @Enard52).
- **Add-on preview.** `keelyard add <name> --dry-run` shows the skills and MCP entries a real install would write,
  and changes nothing (#45, thanks @henrivalle).
- **Add-ons (`keelyard add` / `keelyard remove`).** Opt-in skills, MCP servers and CLIs for Claude Code, Codex and
  OpenCode: agent-skills (Addy Osmani), superpowers, Next.js, Gemini, Google agents-cli, Context7, Chrome DevTools, Exa,
  qmd and Playwright CLI skills are bundled (MIT/Apache-2.0, pinned commits, license and notice in every skill folder);
  Tavily and Serena get their official MCP config only; impeccable, ui-ux-pro-max, planning-with-files, Elephant-Goldfish,
  Vercel agent-skills (no LICENSE file) and Genkit skills (no license) are link-only. Nothing is installed by default.
  Removal keeps edited files and MCP entries that are not keelyard's; `keelyard uninstall <agent>` removes that agent's
  add-ons; rewind never reverts them; doctor shows each add-on's startup token cost. Bundled Markdown is compressed
  losslessly (layout only, every word kept; 414,809 to 413,049 tokens, -0.4%), see `third_party/skills/REPORT.md`.
- `keelyard doctor` reports missing MCP commands and shows the installation hint when available.
- `keelyard doctor` tells Codex users "open /hooks once to trust keelyard's hooks" until a Codex hook has fired (#16).
- **Token overhead.** The default MCP tool list is 1,831 tokens (was 1,888 after `work_state` joined core). A test now
  fails if it grows past 1,850. `bench/overhead.json` and `docs/BENCHMARKS.md` had stale numbers from 13 tools; both are
  regenerated (2,103 tokens per fresh session).
- **MCP.** `work_state`'s `action` description named a `record` action that does not exist; it now lists the real ones.
- **Bench.** The re-read correctness check compared against a file with its final blank line stripped, so it failed on any
  file that ends in a blank line. It now compares line by line.
- **Agent skills (`/keesite`, `/keepromo`).** `keelyard install` copies shipped skills from `keelyard/skills/<name>/SKILL.md`
  as slash commands: Claude Code `.claude/commands/<name>.md`, Codex `.codex/prompts/<name>.md` (and
  `~/.codex/prompts` when installed with `--global`), OpenCode `.opencode/command/<name>.md`. Uninstall restores
  a file that was already there. `keelyard doctor` reports each command.
- **CI.** `keelyard ci` only uses `GITHUB_BASE_REF` / `GITHUB_BASE_SHA` when that ref exists in the
  current repository, so a GitHub Actions job no longer treats a missing `main` in a throwaway project as a failed diff.



## 1.3.1 (Nov 17, 2026)

Bug fixes for the 1.3.0 session-trust commands. No new features.

- **Audit.** "Please review this. All tests passed." and "After that, all tests passed." are scored as real claims; "if all tests pass" is still ignored. `keelyard watch` and `keelyard status` no longer rewrite `audit.json`. Session logs are read only when the path stays under the project, the user's home, or a known agent directory (including `$XDG_DATA_HOME`). Concurrent hooks lock the transcript and audit state files.
- **Budget.** Transcripts are streamed with a per-line size cap. Codex cached-token counts can no longer go negative or pull a priced cost below zero.
- **Risk.** `docker-compose.yml`, `Dockerfile.prod`, `*.tf` and `*.tfvars` score as high; `model.tflite` stays low; `authors.py` / `tokenize.py` are not treated as auth files. A delete whose patch path is relative and whose tool path is absolute is still scored as a deletion. The pre-edit snapshot runs before the no-tests nudge, so a patch that also touches `.env` is checkpointed. `MultiEdit` `edits[]` paths are included.
- **CI.** Worktree scans skip `.git`, `.keelyard` and other vendor dirs and do not follow symlinks. An unreadable `--base` is a failure, not a clean pass. `--comment` only calls `api.github.com`, addresses comments by numeric id (it does not follow a URL from the API body), validates `owner/name` and the PR number, and refuses redirects so `GITHUB_TOKEN` cannot be forwarded off GitHub.

This release is not published to PyPI until the maintainer does so. Install from git to use 1.3.1.


## 1.3.0 (Nov 16, 2026)

Session trust: catch a false "tests passed", score risky edits before they land, cap spend, and report it on a PR.

- **Audit (`keelyard audit`).** Reads the agent's session transcript and scores only clear, completed claims
  about tests ("all tests passed", "I didn't change the tests"). Hypotheticals ("if the tests pass") are ignored.
  A claim is a lie when it disagrees with the recorded test run or the test-inventory check. The Stop hook adds
  those lines to the proof-gate message. Conservative on purpose: vague praise is not scored.
- **Risk (`keelyard risk`).** Writes to tests, CI, deploy files, lockfiles, auth or secrets are scored. At or
  above `medium` (configurable) keelyard snapshots *before* the edit, so rewind still has the pre-edit tree.
  High/critical edits nudge the agent. Denying an edit is off by default (`[risk].block = "off"`).
- **Budget (`keelyard budget`).** Optional `[budget].max_tokens` / `max_usd` caps. When a cap is crossed, further
  edits and shell commands are denied; Stop and rewind still work. Spend comes from the agent's own transcript
  (Claude Code sends `transcript_path` on hooks). Cost uses only the prices you put in `[prices]`; keelyard
  ships no price table. Caps default to 0 (off).
- **Watch (`keelyard watch`).** A live dashboard of proof, edits, spend, risk and false claims. `--once` prints
  one snapshot (and is implied by `--json`). No model calls.
- **CI report (`keelyard ci`).** Markdown proof + audit + spend, plus a test-inventory diff against a git base
  (PR base or `main`). The diff does not need a keelyard session, so it belongs in GitHub Actions even when
  `.keelyard` was not uploaded. `--comment` posts or updates a single PR comment (needs `GITHUB_TOKEN`; the
  token is never printed). Composite action: `akobirjontulqinovfuture/keelyard/.github/actions/proof-report`.
- Fixed `CITATION.cff`: `cff-version` is the citation-file format (1.2.0) again; `version` is the software version.

This release is not published to PyPI until the maintainer does so. Install from git to use 1.3.0.


## 1.2.1 (Oct 29, 2026)

Listing metadata only, no code changes.
- `server.json` for the official MCP Registry (`io.github.akobirjontulqinovfuture/keelyard`, PyPI, stdio via `keelyard mcp`)
  and the `mcp-name` ownership marker in the README.
- `glama.json` with the maintainer for the Glama MCP directory.

## 1.2.0 (Oct 29, 2026)

Both big agents checked end to end in CI, and a tighter supply chain.
- **Claude Code e2e in CI:** `scripts/claude_e2e.py` runs the real Claude Code CLI against a local scripted model
  (no key, $0): hooks, MCP tools, CLAUDE.md, the proof gate blocking and opening, `status`, `rewind`. 11 checks,
  on every push and weekly (`claude-e2e` workflow, `make claude-e2e`).
- **Codex PR review:** `codex-review` workflow reviews same-repo pull requests with `openai/codex-action`
  (skipped when no `OPENAI_API_KEY` secret is set).
- **Supply chain:** OpenSSF Scorecard workflow and badge, build provenance attestations for release files,
  Dependabot for actions and pip, CODEOWNERS, CodeQL (Python and Actions), every GitHub Action pinned to a commit
  SHA, least-privilege workflow tokens, private vulnerability reporting on and a fuller SECURITY.md.
- **CI:** coverage job (gate at 70%; 76% today) and the `examples/demo.sh` session replay run on every push;
  docs deploy on every push to main.
- **Docs findability:** per-page descriptions, canonical URLs, OpenGraph/Twitter cards, JSON-LD
  (SoftwareApplication, FAQPage), sitemap.xml, robots.txt, llms.txt and llms-full.txt on the docs site; new
  [FAQ](https://akobirjontulqinovfuture.github.io/keelyard/faq/) and
  [Alternatives](https://akobirjontulqinovfuture.github.io/keelyard/alternatives/) pages; PyPI keywords, classifiers and links.
- **AGENTS.md** for contributors using Codex or another agent: setup, layout, rules.

## 1.1.1 (Oct 28, 2026)

- Docs: new "Claude Code in 2 minutes" page (docs/claude-code.md): install, `keelyard init --agent claude`, the files it writes, MCP approval, what you see, and what was checked by hand on Claude Code 2.1.197.
- README: "Works with Claude Code" line next to the Codex section.

## 1.1.0 (Oct 29, 2026)

Codex, verified end to end.
- **Fix (Codex):** a test run in Codex's own shell now counts as proof. Codex 0.165 sends shell results to
  `PostToolUse` as a plain string with no exit code; keelyard ignored them, so the gate kept asking for a test run
  that had already passed until it gave up after three blocks.
- **Fix (memory):** Codex stores its system prompt, AGENTS.md text and hook prompts as messages in its session
  files. keelyard memory indexed them and fed them back as "earlier sessions" in the brief; it now keeps only what
  the user and the agent said.
- New `scripts/codex_e2e.py`: runs the real Codex CLI against a local scripted model (no API key) and checks every
  hook, the MCP server, AGENTS.md, the proof gate and rewind. New `codex-e2e` CI workflow runs it on every push and
  weekly.
- New guide: [Codex in 2 minutes](https://akobirjontulqinovfuture.github.io/keelyard/codex/), and a "Works with
  Codex" section in the README.
- `make bench` / `make codex-e2e`, and a "Rerun everything in one command" section with methodology in BENCHMARKS.md.
- SUPPORT.md, CITATION.cff, roadmap for 1.1.

## 1.0.3 (Oct 28, 2026)

No code changes; this release updates the PyPI page.
- New logo and brand assets in `assets/brand/` (mark, lockups, light/dark README banner, social preview, favicons)
- README: banner, badge row (PyPI, downloads, Python, CI, license), quick links, a short "Why" section,
  long sections folded into `<details>`
- Docs site uses the new mark as logo and favicon

## 1.0.2 (Oct 28, 2026)

Bugs found by turning on mypy (now part of CI on every OS):
- `keelyard doctor` crashed with a NameError when `.keelyard/config.toml` was invalid TOML; it now reports the bad config
- A command that timed out showed its partial output as a Python bytes repr (`b'...'`); it is now decoded text
  (`keelyard run` and the proof test runner)
- An agent config file that is not UTF-8 now gives a clear install error instead of a traceback
- Type fixes across the code base: no blanket ignores; two targeted ignores for the optional matplotlib extra

## 1.0.1 (Oct 28, 2026)

- Install docs (README, AGENTS-install.md, llms.txt, docs) now use `pipx install keelyard` / `pip install keelyard` from PyPI
- README renders on PyPI: absolute links and image URL; Python versions badge from PyPI
- PyPI metadata: clearer description, Python 3.11 to 3.13 classifiers, more keywords, Documentation, Source, Issues and Changelog links
- MCP handshake reports keelyard's version (was empty)
- `keelyard --json <command>` works the same as `keelyard <command> --json`
- `keelyard proof test` defaults to the `after` phase
- `keelyard --help` lists `state`; `doctor` says "1 step", not "1 steps"

## 1.0.0 (Oct 28, 2026, first PyPI release)

First stable release.
- Published to PyPI as `keelyard` (`pip install keelyard`) by `.github/workflows/publish.yml`, using PyPI
  Trusted Publishing (no API token stored in the repo)
- Timeline browser: `g` / `G` jump to the first / last step (#9)
- New `mypy` filter: every diagnostic line is kept whole, so the trailing `[error-code]` is no longer clipped;
  real mypy and pyright output added to the filter corpus with a test (#1)
- README: PyPI install, "without vs with keelyard" table, per-agent wiring table; ROADMAP.md
- Version 1.0.0; no longer marked alpha (README badge, PyPI classifier `Production/Stable`)
- Install docs rewritten (README, `AGENTS-install.md`, `llms.txt`): human instructions first, then a labeled note
  for AI coding agents to install only when the user explicitly asked, show the commands and get confirmation.
  Removed the wording that told agents to run the install without the user typing it
- README: "What keelyard changes on your machine" + uninstall steps; SECURITY.md: reporting process and trust
  properties; `requirements-lock.txt` (pinned, pip-audit clean)
- Benchmark numbers unchanged and still small-sample (5 baseline vs 3 lean runs); see BENCHMARKS.md

## 0.1.0 (pre-release)

### Lean defaults made permanent (Oct 17, 2026)
- Every install path ends on the lean defaults the session bench measured (~80% saving): `init`, `install <agent>`
  (was balanced; now `--preset`, default lean), `init --global` (now adds OpenCode's lean build agent and Claude
  Code's lean env at user level, taken back by `uninstall --global`), global first-session setup (lean config)
- Upgrades: on SessionStart, a lean (or pre-preset) project whose config still has the old default lines gets the
  lean values; values set by hand are kept
- `keelyard doctor` warns when lean settings are overridden (project config or user-level agent config)
- `tests/test_lean_defaults.py`: fails on drift (prompt length, denied tools, terse rule, brief size, filter on,
  lean config, install/global/upgrade paths) - this is the per-PR static token budget check, run in CI
- Lean brief: rename hint (every file + one `perl -pi` command); edit-heavy now 78% saving, 100% correct
- TODO: scheduled weekly/manual session-bench workflow (2 reps/task, free model, fail <70% or correctness <
  baseline); per-session token recording (OpenCode db, Claude Code/Codex logs) with `usage`/`doctor` warning under
  target; Codex has no lean agent-config equivalent yet; docs page for these guarantees

### Ideas from popular agent tools, rebuilt from scratch (Oct 16, 2026)
- Terse-output rule in every preset (CLAUDE.md, AGENTS.md); `--no-terse` / `KEELYARD_TERSE=0` to opt out;
  `bench/terse.py` measures it on a local model. Rule shortened to ~12 tokens after a 3-model, 32-prompt x 2-seed
  comparison (fewer total tokens than the old line, more facts than the previous rule)
- Lossless JSON compaction in the output filters
- One hint when the same test failure returns after a code change (hooks, auto-test, `proof_run_tests`)
- Test: the session brief is byte-stable (prompt cache)
- README credits inspirations; survey of 57 repos in `docs/research/ideas.md`

### Token-saving mechanisms, each with a safeguard (Oct 16, 2026)
- Find code: ranked `find_symbol` (exact names and source first), `refs=true` call sites, `outline(related=true)`
  and `keelyard code related FILE` (imports, importers, tests); `keelyard code find --refs --offset --limit`
- Paged results: `find_symbol` and `memory_search` return `total`, `remaining` and `next_offset`; nothing is cut silently
- Re-reads: an "unchanged" notice is never sent when the file itself is smaller; diff exactness and `force=true` tested
- Log compaction: the `keelyard run` footer shows the exit code and how many lines were collapsed; `go test -v`
  failure messages (printed before `--- FAIL`) are now kept; the corpus test checks counts and stack frames
- Work state: `work_state` MCP tool and `keelyard state` (decisions, open questions, changed files, requirements);
  every decision needs a validated ref and stale refs are flagged; included in the brief after compaction
- `[mcp].tools = "lazy"`: 6 schemas up front plus `tool_search`/`tool_call`; falls back to `core` if not smaller
- `bench/mechanisms.py` measures all six on three fixture repos (see BENCHMARKS); `python -m keelyard` works

### Trust: proof and rewind (Oct 16, 2026)
- Proof is bound to a content hash of the worktree: any edit after the last passing test run reopens it,
  even one made without a hook firing
- Evidence levels shown separately: test-verified / command-succeeded / agent-claimed (`status`, `proof`, `--json`)
- Proof bundles are signed (HMAC, key in the user data dir, mode 600); a hand-edited bundle is never proven.
  Bundles written by older versions have no signature and count as edited: run `keelyard proof reset`
- Test weakening keeps the proof open: deleted test files, fewer tests or assertions, new skip/xfail/only,
  test config changed or added, fewer tests run. `keelyard proof accept-tests "<why>"` acknowledges a real
  refactor, recorded as agent-claimed and bound to those exact files
- The gate is never shown green when no Stop hook is wired or no agent ever called keelyard (`unhooked`/`unverified`);
  doctor shows it too
- Proof writes are locked (parallel hooks and sessions); tested with 12 processes
- Rewind copies files snapshots cannot hold (ignored, secret, too big) aside before overwriting or deleting them;
  an interrupted rewind is detected and `keelyard rewind recover` restores the state from just before it
- Secrets (`.env`, keys, credentials files, ...) are excluded from snapshots by default (`[rewind].include_secrets`,
  `[rewind].exclude`); a file that becomes excluded is dropped from the timeline index
- Filter corpus of real logs; pytest keeps the warnings summary, cargo keeps warning blocks
- Dependencies capped at the next major version; new CI job: clean venv + clean HOME install, init, doctor,
  selftest, uninstall leaves the project unchanged, on Linux, macOS and Windows
- Docs: "What keelyard guarantees and what it doesn't" with a per-agent capability table; shorter README;
  BENCHMARKS splits cached and uncached input and states the free-model and tools-off limits

### Audit fixes, round 2 (Oct 16, 2026)
- Codex: opt-in `--codex-project-mcp` on `init` and `install codex` writes the MCP server to `.codex/config.toml`
- `--json` works before or after the action in every group command (`keelyard proof --json status`)
- No trailing spaces in human output; error hints are not hard-wrapped
- `rewind` and the timeline browser name your files and count agent setup files (`a.py (+5 agent setup)`)
- memory and usage read OpenCode's `opencode.db` (OpenCode 1.x+/2.x keep sessions there, not in `storage/`);
  read-only, only the session/message/part tables; messages left over from the JSON-to-SQLite migration count once
- swarm: `swarm plan --json > tasks.json` feeds `swarm run tasks.json` (it failed before); an error file from
  `plan` is refused with its hint; a missing API key is reported before any call; HTTP 401/402/404/429 and
  unreachable servers get one-line explanations with a free-model hint; exit 3 when every call failed;
  `--model` is honored in cooperative mode (it was ignored)
- arena: per-contender summary and progress in the terminal; `files_changed` no longer counts the caches
  the check writes; no matplotlib font warnings
- timeline browser: tests drive it headless; a cut diff says so and how to see all of it

### Audit fixes (Oct 16, 2026)
- `keelyard uninstall <agent>` now restores config files byte for byte (formatting included), deletes the `{}` files
  and empty folders keelyard created, and leaves files alone if you edited them after install
- `keelyard run` never makes output bigger: when filtering saves less than its own footer, the raw output is returned
- pytest output drops frames from site-packages and the standard library and shortens `=====` banners
- A failing test run is the only gap the proof gate reports (no extra "add a checklist" line while tests are red)
- Bare `keelyard proof` shows the status (with `--json` too); usage errors name the real command (`keelyard code`)
- `keelyard doctor` warns when Codex hooks are wired but `~/.codex/config.toml` has no keelyard MCP server
- Windows: every file and stdin is read and written as UTF-8 (non-Latin text and emoji no longer depend on cp1252)

### OpenCode 2
- The OpenCode plugin supports OpenCode 2.x (`setup(ctx)`: context, compaction, prompt, tool and event hooks, MCP via
  `ctx.mcp.transform`) and 1.x (`server()`) from one file, now installed to `.opencode/plugins/keelyard.js`
- Fix: shell output from OpenCode (`bash`) and Codex (`shell`) was never filtered; only Claude's `Bash` was

### Cooperative swarm
- `keelyard.coop`: planner -> workers -> verifier with a shared blackboard, a optional peer critic, voting, cheapest-capable
  model routing (`[swarm].ladder`), and hard token budgets (`budget_tokens`, `task_budget_tokens`) enforced by
  reserving each call's worst case before it is sent. On by default (`cooperative = true`, `--basic` to opt out)
- Tested with 250 tasks and more than 200 calls in flight; token totals match exactly

### Smaller footprint, workflow pack
- MCP server exposes 13 core tools by default (`[mcp] tools = "core"`, or `"all"`, or a list); schemas
  drop pydantic titles. Measured: 1,582 vs 2,401 tokens per session (`bench/overhead.py`)
- Workflow pack: `workflow("plan"|"debug"|"review")` MCP tool, `/keelyard:plan|debug|review` for Claude Code,
  `keelyard-*` commands for OpenCode; installed by `init`, loaded only when asked for
- Compact guide block and brief rules; "be terse" rule
- Destructive-command check ignores text inside quotes (unless run via `bash -c`, `eval`, `ssh`) and only
  flags SQL when a SQL client is involved
- Snapshots skip keelyard's own wiring files and no longer force-add ignored files in untracked folders
- Screens and hero GIF show `~/` paths; release workflow with PyPI trusted publishing; gitleaks allowlist for test fixtures

### Always on and stronger helpers
- Brief at session start and after compaction, past-session recall per prompt, outline/diff on repeat reads
- Snapshot before destructive commands; rate-limited hints (no tests nearby, session budget); `[brain]` config
- Swarm: `swarm_plan`, context packs, JSON answers, one-definition rewrites, patches tested in a copy,
  best-of-N, retry with feedback, escalation, `subagent_tasks` for the host agent's subagents
- Windows CI; fixes for Windows paths, cp1252 output, CRLF diffs, racing state directory

### CLI overhaul (breaking renames)
- `x` → `run`, `compress` → `filter`, `timeline` → `rewind list -i`, `mem` → `memory`, `sym`/`map`/`outline` → `code find|map|outline`, `proof req` → `proof add`
- New `init` (detects Claude Code, Codex, OpenCode), `doctor`, `status`, `selftest`
- `--json` on every command, stable exit codes (0 ok, 1 error, 2 usage, 3 check failed), errors with hints
- Agent environment: 20 structured MCP tools, CLAUDE.md/AGENTS.md guide block, Claude Code skill and slash commands
- New design: Geist-based proof and arena reports, textual timeline, mkdocs-material docs site
- 35 bugs fixed from adversarial QA (see tests/test_adversarial.py)

### Initial

- Proof gate (Stop hook), HTML proof report
- Rewind: shadow-git snapshots, rewind/fork, curses timeline
- Helper swarm with citation and patch verification
- Saver: read dedupe, command-aware output filters (git, pytest, cargo/go/jest, grep, find, ruff/eslint/mypy),
  Claude Code PostToolUse output replacement, `recall`
- Structure-first reading: `outline`, `project_map`, `find_symbol`
- Unified memory (SQLite FTS5) and usage report across Claude Code, Codex, OpenCode
- Arena: one task across agents/models, tokens/cost/pass rate, HTML (+PNG) report
- Benchmarks: compression corpus, snapshot timing, head-to-head vs rtk with fact retention
