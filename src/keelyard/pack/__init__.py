"""Opt-in add-ons: third-party skills, MCP servers and CLIs (`keelyard add <name>`).

Nothing here is installed by default, so an add-on costs no tokens until you add it. Skills are installed as
skill folders, where an agent loads only the name and description until it uses one. MCP entries use each
project's official command or URL; keelyard never stores an API key. `.keelyard/pack.json` records every file
and config entry with its hash, so `keelyard remove` takes out only what is unchanged and leaves your edits.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from dataclasses import dataclass, field
from importlib import resources
from importlib.resources.abc import Traversable
from pathlib import Path

from ..adapters.install import AGENTS, InstallError, _read_json, _write_json

STATE = Path(".keelyard") / "pack.json"
SKILL_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills", "opencode": ".opencode/skills"}
MCP_FILES = {"claude": ".mcp.json", "codex": ".codex/config.toml", "opencode": "opencode.json"}
_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class Addon:
    name: str
    summary: str
    repo: str
    license: str
    skills: str | None = None  # bundled skill pack (src/keelyard/pack/skills/<pack>)
    command: tuple[str, ...] = ()  # stdio MCP server
    url: str = ""  # remote (streamable HTTP) MCP server
    hint: tuple[str, ...] = ()  # what the user still has to do
    link: tuple[str, ...] = ()  # link-only: official install commands, nothing is copied
    why_link: str = ""
    per_agent: dict[str, tuple[str, ...]] = field(default_factory=dict)  # command override per agent

    @property
    def kind(self) -> str:
        if self.link:
            return "link"
        parts = (["skills"] if self.skills else []) + (["mcp"] if self.command or self.url else [])
        return "+".join(parts) or "cli"

    def mcp_for(self, agent: str) -> dict | None:
        if self.url:
            return {"url": self.url}
        cmd = self.per_agent.get(agent, self.command)
        return {"command": list(cmd)} if cmd else None


CATALOG: dict[str, Addon] = {a.name: a for a in (
    Addon("agent-skills", "Addy Osmani's 26 engineering skills: spec, plan, TDD, review, security, perf, ship", "addyosmani/agent-skills", "MIT",
          skills="agent-skills"),
    Addon("superpowers", "obra's workflow skills: brainstorm, plan, TDD, systematic debugging, subagents", "obra/superpowers", "MIT",
          skills="superpowers"),
    Addon("nextjs", "Next.js team skills: bundle, cache components, partial prefetching, dev loop", "vercel/next.js", "MIT", skills="nextjs"),
    Addon("gemini", "Gemini API, Live API and Omni Flash skills", "google-gemini/gemini-skills", "Apache-2.0", skills="gemini"),
    Addon("agents-cli", "Google ADK agents: scaffold, eval, deploy, observe, publish", "google/agents-cli", "Apache-2.0", skills="agents-cli",
          hint=("install the CLI: uvx google-agents-cli (see https://github.com/google/agents-cli)",)),
    Addon("context7", "up-to-date library docs (MCP server + skills)", "upstash/context7", "MIT", skills="context7",
          command=("npx", "-y", "@upstash/context7-mcp@latest"),
          hint=("needs Node.js; optional CONTEXT7_API_KEY env var for higher limits (never stored)",)),
    Addon("chrome-devtools", "drive and debug a real Chrome: a11y, LCP, memory leaks (MCP + skills)", "ChromeDevTools/chrome-devtools-mcp",
          "Apache-2.0", skills="chrome-devtools", command=("npx", "-y", "chrome-devtools-mcp@latest"), hint=("needs Node.js and Chrome",)),
    Addon("exa", "Exa web search and code search (remote MCP + skills)", "exa-labs/exa-mcp-server", "MIT", skills="exa", url="https://mcp.exa.ai/mcp"),
    Addon("tavily", "Tavily search, extract, crawl (remote MCP; sign in on first use)", "tavily-ai/tavily-mcp", "MIT", url="https://mcp.tavily.com/mcp",
          hint=("first use opens Tavily's OAuth sign-in; keelyard never stores an API key",)),
    Addon("qmd", "local search over your notes and docs (MCP + skill)", "tobi/qmd", "MIT", skills="qmd", command=("qmd", "mcp"),
          hint=("install the CLI: npm install -g @tobilu/qmd",)),
    Addon("serena", "semantic code navigation and edits via language servers (MCP)", "oraios/serena", "GPL-3.0 app / MIT parts",
          command=("serena", "start-mcp-server", "--project-from-cwd", "--context=ide"),
          per_agent={"claude": ("serena", "start-mcp-server", "--project-from-cwd", "--context=claude-code"),
                     "codex": ("serena", "start-mcp-server", "--project-from-cwd", "--context=codex")},
          hint=("install: uv tool install -p 3.13 serena-agent (keelyard only writes the config, it does not copy Serena)",)),
    Addon("playwright", "browser automation from the shell, token-light (CLI + skill)", "microsoft/playwright-cli", "Apache-2.0", skills="playwright",
          hint=("install the CLI: npm install -g @playwright/cli@latest",)),
    Addon("impeccable", "frontend design skill, commands and anti-pattern checks", "pbakaus/impeccable", "Apache-2.0",
          link=("claude: /plugin marketplace add pbakaus/impeccable  (then /plugin, install Impeccable)", "any agent: npx skills add pbakaus/impeccable"),
          why_link="2.3 MB with scripts, hooks and agents; the official plugin keeps it whole and updated"),
    Addon("ui-ux-pro-max", "UI/UX design intelligence: styles, palettes, fonts, stacks", "nextlevelbuilder/ui-ux-pro-max-skill", "MIT",
          link=("claude: /plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill", "claude: /plugin install ui-ux-pro-max@ui-ux-pro-max-skill",
                "any agent: npx uipro-cli init"),
          why_link="ships large data files and a search script; the official installer keeps them in sync"),
    Addon("planning-with-files", "Manus-style planning in task_plan.md / findings.md / progress.md", "OthmanAdi/planning-with-files", "MIT",
          link=("claude: /plugin marketplace add OthmanAdi/planning-with-files", "claude: /plugin install planning-with-files@planning-with-files",
                "any agent: npx skills add OthmanAdi/planning-with-files"),
          why_link="depends on its hooks and session-recovery scripts, which only the plugin installs"),
    Addon("egm", "Elephant-Goldfish: isolated-context design and review agents", "google/elephant-goldfish-model", "Apache-2.0",
          link=("claude: claude plugin marketplace add google/elephant-goldfish-model && claude plugin install egm@egm",
                "codex: codex plugin marketplace add google/elephant-goldfish-model"),
          why_link="its skills read plugin-root files (agents/, resources/), so they only work as the full plugin"),
    Addon("vercel-skills", "Vercel: React/Next best practices, deploy, web design guidelines", "vercel-labs/agent-skills", "MIT (declared, no LICENSE file)",
          link=("any agent: npx skills add vercel-labs/agent-skills",),
          why_link="the repo has no LICENSE file, so keelyard links to it instead of copying"),
    Addon("genkit", "Genkit skills (JS, Go, Dart, Python)", "genkit-ai/skills", "none",
          link=("any agent: npx skills add genkit-ai/skills",),
          why_link="the repo has no license, so it cannot be copied; install it from the source"),
)}


def _pack_root():
    return resources.files("keelyard.pack") / "skills"


def bundled_skills(pack: str) -> list[str]:
    root = _pack_root() / pack
    return sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def startup_tokens(pack: str) -> int:
    """What the agent reads before using any of the pack's skills: the frontmatter (chars/4, like bench/overhead.py)."""
    n = 0
    for s in bundled_skills(pack):
        text = (_pack_root() / pack / s / "SKILL.md").read_text(encoding="utf-8")
        n += len(text.split("\n---", 1)[0]) // 4
    return n


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_state(root: Path) -> dict:
    path = root / STATE
    if not path.exists():
        return {"version": 1, "addons": {}}
    data = _read_json(path)
    data.setdefault("addons", {})
    return data


def _save_state(root: Path, state: dict) -> None:
    path = root / STATE
    if not state["addons"]:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_json(path, state)


def get(name: str) -> Addon:
    if name not in CATALOG:
        near = [n for n in CATALOG if name in n or n in name]
        raise InstallError(f"unknown add-on {name!r}. Hint: keelyard add --list" + (f" (did you mean {near[0]}?)" if near else ""))
    return CATALOG[name]


def _owned(state: dict) -> dict[str, str]:
    """relative path -> add-on, for every file keelyard placed."""
    return {rel: n for n, rec in state["addons"].items() for ag in rec["agents"].values() for rel in ag.get("files", {})}


def _skill_dirs(agents: list[str]) -> dict[str, str]:
    """agent -> skills folder. OpenCode also reads .claude/skills and .agents/skills, so it reuses one of those."""
    out = {a: SKILL_DIRS[a] for a in agents if a != "opencode"}
    if "opencode" in agents:
        out["opencode"] = next(iter(out.values()), SKILL_DIRS["opencode"])
    return out


def _codex_block(name: str, spec: dict) -> str:
    body = f"[mcp_servers.{name}]\n"
    if "url" in spec:
        body += f"url = {json.dumps(spec['url'])}\n"
    else:
        cmd = spec["command"]
        body += f"command = {json.dumps(cmd[0])}\nargs = {json.dumps(cmd[1:])}\n"
    return f"# keelyard-add:{name}:start\n{body}# keelyard-add:{name}:end\n"


def _codex_set(path: Path, name: str, block: str | None) -> None:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    pat = re.compile(rf"# keelyard-add:{re.escape(name)}:start\n.*?# keelyard-add:{re.escape(name)}:end\n?", re.S)
    text = pat.sub("", text)
    if block:
        text = (text.rstrip("\n") + "\n\n" if text.strip() else "") + block
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _mcp_entry(agent: str, spec: dict) -> dict:
    if agent == "claude":
        return {"type": "http", "url": spec["url"]} if "url" in spec else {"command": spec["command"][0], "args": spec["command"][1:]}
    return {"type": "remote", "url": spec["url"], "enabled": True} if "url" in spec else {"type": "local", "command": spec["command"], "enabled": True}


def _write_mcp(agent: str, root: Path, name: str, spec: dict, *, dry_run: bool = False) -> tuple[str, str]:
    """Returns (what was done, warning)."""
    rel = MCP_FILES[agent]
    path = root / rel
    if agent == "codex":
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if re.search(rf"^\[mcp_servers\.{re.escape(name)}\]", re.sub(r"# keelyard-add:.*?:end\n?", "", text, flags=re.S), re.M):
            return "", f"{rel} already has [mcp_servers.{name}]; left it alone"
        if not dry_run:
            _codex_set(path, name, _codex_block(name, spec))
        return f"{rel} (MCP server {name}; Codex reads it once you trust this project)", ""
    key = "mcpServers" if agent == "claude" else "mcp"
    data = _read_json(path)
    want = _mcp_entry(agent, spec)
    have = data.get(key, {}).get(name)
    if have is not None and have != want:
        return "", f"{rel} already has an MCP server named {name}; left it alone"
    if not dry_run:
        data.setdefault(key, {})[name] = want
        _write_json(path, data)
    return f"{rel} (MCP server {name})", ""


def _remove_mcp(agent: str, root: Path, name: str, rec: dict) -> str:
    rel = MCP_FILES[agent]
    path = root / rel
    if not path.exists():
        return ""
    if agent == "codex":
        _codex_set(path, name, None)
        if rec.get("created") and not path.read_text(encoding="utf-8").strip():
            path.unlink()
        return rel
    key = "mcpServers" if agent == "claude" else "mcp"
    data = _read_json(path)
    if data.get(key, {}).get(name) != rec.get("entry"):
        return f"{rel}: MCP server {name} was edited, left it"
    del data[key][name]
    if not data[key]:
        del data[key]
    if rec.get("created") and not data:
        path.unlink()
    else:
        _write_json(path, data)
    return rel


def add(
    name: str, root: Path, agents: list[str], skills: bool = True, mcp: bool = True, *, dry_run: bool = False
) -> dict:
    """Install or preview an add-on for these agents. Returns {"done": [...], "warn": [...], "next": [...], "link": [...]}"""
    addon = get(name)
    if addon.link:
        return {"done": [], "warn": [], "next": [], "link": list(addon.link), "why": addon.why_link}
    for a in agents:
        if a not in AGENTS:
            raise InstallError(f"unknown agent {a!r}. Hint: choose one of {', '.join(AGENTS)}.")
    for a in agents:  # validate configs first, so a broken file never leaves a half install
        if a != "codex" and mcp and addon.mcp_for(a):
            _read_json(root / MCP_FILES[a])
    state = load_state(root)
    owned = _owned(state)
    rec = state["addons"].setdefault(name, {"agents": {}})
    done, warn = [], []
    if skills and addon.skills:
        src_root = _pack_root() / addon.skills
        lic = (resources.files("keelyard.pack") / "licenses" / f"{addon.skills}.txt").read_bytes()
        for agent, sdir in _skill_dirs(agents).items():
            arec = rec["agents"].setdefault(agent, {})
            files = arec.setdefault("files", {})
            if sdir in [SKILL_DIRS[x] for x in agents if x != agent and x != "opencode"] and agent == "opencode":
                arec["shared"] = sdir
                done.append(f"opencode reads {sdir}")
                continue
            made = [m for m in (sdir, sdir.split("/")[0]) if not (root / m).exists()]
            placed = 0
            for skill in bundled_skills(addon.skills):
                dest = root / sdir / skill
                if dest.exists() and f"{sdir}/{skill}/SKILL.md" not in files:
                    who = owned.get(f"{sdir}/{skill}/SKILL.md")
                    warn.append(f"{sdir}/{skill} already exists" + (f" (from {who})" if who else "") + "; skipped")
                    continue
                for src in _walk(src_root / skill):
                    rel_in = src[0]
                    data = src[1].read_bytes()
                    rel = f"{sdir}/{skill}/{rel_in}"
                    if not dry_run:
                        _put(root / rel, data, executable=_is_exec(src[1]))
                    files[rel] = _sha(data)
                rel = f"{sdir}/{skill}/LICENSE.txt"
                if not dry_run:
                    _put(root / rel, lic)
                files[rel] = _sha(lic)
                placed += 1
            if placed:
                arec["made"] = sorted(set(arec.get("made", [])) | set(made))
                done.append(f"{sdir}/ ({placed} skills)")
    if mcp:
        for agent in agents:
            spec = addon.mcp_for(agent)
            if not spec:
                continue
            arec = rec["agents"].setdefault(agent, {})
            if "mcp" in arec:
                continue
            created = not (root / MCP_FILES[agent]).exists()
            what, w = _write_mcp(agent, root, name, spec, dry_run=dry_run)
            if w:
                warn.append(w)
                continue
            arec["mcp"] = {"created": created, "entry": _mcp_entry(agent, spec) if agent != "codex" else None}
            done.append(what)
    rec["agents"] = {a: r for a, r in rec["agents"].items() if r.get("files") or r.get("mcp") or r.get("shared")}
    if not rec["agents"]:
        del state["addons"][name]
    if not dry_run:
        _save_state(root, state)
    return {"done": done, "warn": warn, "next": list(addon.hint), "link": []}


def _walk(base: Traversable) -> list[tuple[str, Traversable]]:
    out = []

    def rec(node: Traversable, prefix: str) -> None:
        for child in sorted(node.iterdir(), key=lambda c: c.name):
            rel = f"{prefix}{child.name}"
            if child.is_dir():
                rec(child, rel + "/")
            else:
                out.append((rel, child))
    rec(base, "")
    return out


def _is_exec(src: Traversable) -> bool:
    try:
        return bool(Path(str(src)).stat().st_mode & 0o111)
    except OSError:
        return False


def _put(path: Path, data: bytes, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if executable:
        path.chmod(path.stat().st_mode | 0o111)


def remove(name: str, root: Path, agents: list[str] | None = None) -> dict:
    """Undo `add`: delete unchanged files and our MCP entries; keep anything you edited."""
    get(name)
    state = load_state(root)
    rec = state["addons"].get(name)
    if not rec:
        return {"done": [], "warn": [f"{name} is not added here"]}
    done, warn = [], []
    for agent in list(rec["agents"]):
        if agents and agent not in agents:
            continue
        arec = rec["agents"].pop(agent)
        kept = 0
        dirs = set()
        for rel, sha in arec.get("files", {}).items():
            p = root / rel
            dirs.add(p.parent)
            try:
                if _sha(p.read_bytes()) == sha:
                    p.unlink()
                else:
                    kept += 1
            except FileNotFoundError:
                pass
            except OSError:
                kept += 1
        for d in sorted(dirs, key=lambda d: len(d.parts), reverse=True):
            _prune(d, root, arec.get("made", []))
        if arec.get("files"):
            done.append(f"{agent}: skills removed" + (f" ({kept} edited files kept)" if kept else ""))
            if kept:
                warn.append(f"{agent}: kept {kept} file(s) you edited")
        if arec.get("mcp"):
            r = _remove_mcp(agent, root, name, arec["mcp"])
            (warn if "edited" in r else done).append(r or f"{agent}: MCP config already gone")
    if not rec["agents"]:
        del state["addons"][name]
    _save_state(root, state)
    return {"done": done, "warn": warn}


def remove_agent(agent: str, root: Path) -> list[str]:
    """Used by `keelyard uninstall <agent>`: drop every add-on for that agent."""
    out = []
    for name in list(load_state(root)["addons"]):
        r = remove(name, root, [agent])
        out += [f"{name}: {d}" for d in r["done"]]
    return out


def _prune(d: Path, root: Path, made: list[str]) -> None:
    """Remove empty folders up to the skills folder; that one and its parent only if `add` created them."""
    top = {root / m for m in made}
    while d != root and d.is_dir() and not any(d.iterdir()):
        if d.name == "skills" or d.parent == root:
            if d not in top:
                return
        d.rmdir()
        d = d.parent


def exclude_lines(root: Path) -> list[str]:
    """Paths `keelyard rewind` must not touch: the skill folders add-ons placed."""
    try:
        state = load_state(root)
    except (OSError, ValueError, InstallError):
        return []
    dirs = set()
    for rel in _owned(state):
        parts = rel.split("/")
        if len(parts) >= 3:
            dirs.add("/" + "/".join(parts[:3]) + "/")
    return sorted(dirs)


def status(root: Path) -> list[tuple[str, str, str]]:
    """(name, state, detail) for each add-on in this project, for doctor."""
    out = []
    for name, rec in load_state(root)["addons"].items():
        addon = CATALOG.get(name)
        missing = [rel for ag in rec["agents"].values() for rel in ag.get("files", {}) if not (root / rel).exists()]
        detail = ", ".join(sorted(rec["agents"]))
        if addon and addon.skills:
            detail += f"; skills ~{startup_tokens(addon.skills)} tokens at startup"
        if addon and (addon.command or addon.url):
            detail += "; MCP server adds its tool list to every session"
        if missing:
            out.append((name, "warn", f"{len(missing)} file(s) missing. Hint: keelyard add {name}"))
        elif addon and addon.command and any("mcp" in agent for agent in rec["agents"].values()) and not shutil.which(addon.command[0]):
            hint = f" Hint: {addon.hint[0]}" if addon.hint else ""
            out.append((name, "warn", f"MCP command {addon.command[0]} not found on PATH.{hint}"))
        else:
            out.append((name, "ok" if addon else "warn", detail))
    return out
