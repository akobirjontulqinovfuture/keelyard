# Contributing

**First time contributing to open source? You are welcome here.** / **Open source'ga birinchi marta hissa qo'shyapsanmi? Xush kelibsan.**

## Your first PR in 6 steps

1. Pick an issue labeled [good first issue](https://github.com/akobirjontulqinovfuture/keelyard/labels/good%20first%20issue) and comment "I'd like to take this".
2. Fork the repo on GitHub, then clone your fork.
3. Set up (below) and run the tests once, so you know they pass before you change anything.
4. Make a branch: `git checkout -b fix/short-name`. Change the code and add a test.
5. Run `pytest -q && ruff check src tests`.
6. Push and open a pull request. Say what you changed and how you checked it. A maintainer will review it; questions are fine.

Stuck? Ask in the issue or in [Discussions](https://github.com/akobirjontulqinovfuture/keelyard/discussions). There are no stupid questions.

## Birinchi PR'ing 6 qadamda (o'zbekcha)

1. [good first issue](https://github.com/akobirjontulqinovfuture/keelyard/labels/good%20first%20issue) belgili vazifani tanla va izohga "I'd like to take this" deb yoz.
2. GitHub'da repo'ni fork qil, keyin o'z fork'ingni clone qil.
3. Quyidagi buyruqlar bilan o'rnat va testlarni bir marta yurgiz: hammasi o'tishini ko'r.
4. Yangi branch och: `git checkout -b fix/qisqa-nom`. Kodni o'zgartir va test qo'sh.
5. `pytest -q && ruff check src tests` ni yurgiz.
6. Push qil va pull request och. Nima o'zgartirganingni va qanday tekshirganingni yoz. Savol berish mumkin, inglizcha mukammal bo'lishi shart emas.

Qiyin bo'lsa, issue ichida yoki [Discussions](https://github.com/akobirjontulqinovfuture/keelyard/discussions)da so'ra.

## Setup

```bash
git clone https://github.com/akobirjontulqinovfuture/keelyard && cd keelyard
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q && ruff check src tests
```

Ground rules:

- **No invented numbers.** Any performance claim in docs must come from `keelyard bench` or a script in the repo,
  with the machine and date noted in `docs/BENCHMARKS.md`.
- **Hooks must never break the agent.** Anything in `hooks.handle` that can fail must be caught; add a test.
- **Local-first.** New features may not send data off the machine unless the user configured that endpoint.
- **Redact before you store.** Anything persisted goes through `keelyard.redact.redact`.

Good first contributions:

- A filter for a tool we don't cover yet, with a real output sample and a fact-retention test
- Real command logs for `bench/corpus/` (strip secrets and personal paths)
- Adapters for more agents (Aider, Cursor CLI, Gemini CLI, Antigravity)
- A live-session test for Codex or OpenCode
- Better compression rules for a specific tool's output
- A new `keelyard add` entry for a permissively licensed skill pack or MCP server (see `src/keelyard/pack/__init__.py`; no-license repos are link-only)

Layout: `src/keelyard/{proof,report,snapshot,tui,swarm,saver,filters,codemap,memory,usage,arena,hooks,mcp_server,cli,bench}.py`,
`adapters/` per agent, and tests in `tests/`.
