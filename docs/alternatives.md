# keelyard alternatives and comparisons

What other tools do, and when you might want them instead of, or next to, keelyard. Facts about other projects
come from their own READMEs; numbers are only ours where we say "measured". Full table: [Landscape](landscape.md). Dedicated pages:
[keelyard vs Claude Code /rewind](compare/keelyard-vs-claude-code-rewind.md),
[keelyard vs Codex CLI undo](compare/keelyard-vs-codex-undo.md),
[keelyard vs rtk](compare/keelyard-vs-rtk.md).


## keelyard vs doing nothing

You can already run tests, commit often, and use each agent's own undo. keelyard is for when that is not enough:
the agent can still say "done" with red or unrun tests, delete a failing test, or make a mess you did not commit.

| need | without keelyard | with keelyard |
|---|---|---|
| Agent says "done" | You take its word, then run the tests yourself | It can't stop until tests pass on the current files; the proof is shown |
| Agent says "all tests passed" when they didn't | Easy to miss in a long transcript | `keelyard audit` flags the claim against the recorded run |
| Agent deletes or skips a failing test | Easy to miss in a long diff | Fewer tests, new `skip`/`xfail` or removed asserts keep the proof open |
| A step breaks something | `git stash` / manual undo, if you committed in time | `keelyard rewind to <n>`, and the rewind itself can be undone |
| 3,000 lines of passing test output | All of it goes into the context window | Errors, warnings and `file:line` kept, the rest collapsed |
| You want a skill pack or MCP server | Copy files and edit JSON/TOML by hand for each agent | `keelyard add <name>`, license-checked; `keelyard remove` keeps your edits |

If you already run the test suite yourself after every session and commit before each agent step, you may not need
keelyard. If the project has no tests, the proof gate can only check what a test suite would have checked.

## Built-in agent features

| need | built into the agent | what keelyard adds |
|---|---|---|
| Undo an edit | Claude Code has `/rewind` checkpoints and OpenCode has `/undo`, each for edits made in its own sessions | snapshots after **every** edit and shell command, across all three agents, in a separate git dir; rewind is itself undoable |
| Run tests | every agent can run tests when it decides to | a `Stop` hook that **blocks** finishing until a passing run after the last edit is recorded, and keeps the proof open if tests were weakened |
| Project rules | `CLAUDE.md` / `AGENTS.md` | a short block in those files plus hooks, so the rule is enforced, not only stated |

Claude Code `/rewind` and OpenCode `/undo` stay useful. keelyard does not replace them; it adds a cross-agent file
timeline that also covers shell-made changes, and a gate the agent cannot talk its way past. Details and limits:
[Rewind](guide/rewind.md), [Proof gate](guide/proof.md), [Guarantees](guarantees.md).

## Output, context and memory tools

- **rtk**: per-command output filters. On our 8 test commands we measured 56,522 → 5,747 tokens for rtk and
  5,901 for keelyard. Use rtk if you only want output filtering. keelyard also does proof and rewind.
- **repomix**, **code2prompt**: pack a repository into one prompt. Good for one-shot chats; keelyard instead gives
  the agent ranked slices (`find_symbol`, outlines) during a session.
- **serena**: symbol-level navigation and editing over LSP. Deeper code intelligence than keelyard's `find_symbol`.
- **ccusage**: usage reports from local logs. keelyard's `usage` does a similar job across Claude Code, Codex and OpenCode.
- **claude-mem**, **projectmem** and similar memory MCP servers: they store or recall session context. keelyard can
  [search past sessions and add up usage from local logs](guide/memory.md), but that is not its main job. Its main
  job is the proof gate plus undo. You can use a memory tool next to keelyard.

## Workflow packs

- **superpowers**, **spec-kit**: skills and spec-to-task workflows. keelyard ships small plan / review / debug
  commands, but its focus is enforcing proof, not planning. Workflow packs can be added with `keelyard add`.

## When keelyard is not the right tool

- You need a sandbox. keelyard runs as your user and is not a security boundary ([Guarantees](guarantees.md)).
- Your project has no tests. The proof gate can only check what your test suite checks.
- You need to undo database changes, deployments or pushed commits. Snapshots hold files only.
- You only want output compression. rtk does that job, and on our 8-command measurement it was slightly tighter.
- You use an agent keelyard does not wire. Today that is Claude Code, Codex CLI and OpenCode only.
