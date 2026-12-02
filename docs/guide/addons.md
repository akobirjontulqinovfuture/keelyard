# Add-ons: skills, MCP servers and CLIs

`keelyard add` installs well-known agent skills and tools into this project for Claude Code, Codex and OpenCode.
Everything is opt-in. Nothing is installed by `keelyard init`, so an add-on costs no tokens until you add it.

```bash
keelyard add --list                 # every add-on, its license and its startup token cost
keelyard add superpowers            # skills for the agents wired here
keelyard add context7 --agent claude
keelyard add serena --mcp-only
keelyard remove superpowers         # files you edited stay
```

## What gets written

| part | Claude Code | Codex | OpenCode |
|---|---|---|---|
| skills | `.claude/skills/<skill>/` | `.agents/skills/<skill>/` | `.opencode/skills/<skill>/`, or the Claude/Codex folder it already reads |
| MCP server | `.mcp.json` | `.codex/config.toml` (one marked block per add-on) | `opencode.json` |

Each skill folder gets `LICENSE.txt` and `NOTICE.keelyard` (source repo, pinned commit, what changed).
`.keelyard/pack.json` records a hash for every file, so `keelyard remove` and `keelyard uninstall <agent>` delete only files you
did not edit, and only MCP entries that are still the ones keelyard wrote. A skill folder or MCP entry that already exists
and is not keelyard's is left alone. `keelyard rewind` never reverts add-on folders. `keelyard doctor` lists add-ons and their cost.

## Token cost

A skill costs its name and description at session start (the "startup" column in `keelyard add --list`); the body loads
only when the agent uses it. An MCP server adds its whole tool list to every session, so add only the servers you use.

Bundled skills are stored in a compressed form that removes Markdown layout only: trailing spaces, extra blank lines,
horizontal rules, table padding and editor directives. Every word stays, in order, and a test checks this for every file.
Upstream skills are already tight, so this saves about 0.4% of their tokens; the real saving is that skills load on demand.
Per-pack numbers: [third_party/skills/REPORT.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/third_party/skills/REPORT.md).
Side-by-side diffs: [QUALITY.md](https://github.com/akobirjontulqinovfuture/keelyard/blob/main/third_party/skills/QUALITY.md).

## Licenses

- **Bundled (copied, MIT or Apache-2.0 with a license file):** agent-skills, superpowers, nextjs, gemini, agents-cli, context7,
  chrome-devtools, exa, qmd, playwright.
- **Config only:** tavily, serena (GPL-3.0; keelyard writes the official MCP command and copies nothing).
- **Link only:** impeccable, ui-ux-pro-max, planning-with-files, egm (they need their full plugin layout, hooks or data),
  vercel-skills (no LICENSE file) and genkit (no license). `keelyard add <name>` prints the official install commands and
  changes nothing.

keelyard never stores an API key. Exa and Tavily use their hosted MCP endpoints (Tavily signs you in with OAuth on first use);
Context7 reads `CONTEXT7_API_KEY` from your shell if you set it.

To refresh the bundled skills, clone the upstream repos at the pinned commits and run `python scripts/vendor_skills.py <dir>`.
