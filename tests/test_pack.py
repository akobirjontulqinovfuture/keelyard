"""Opt-in add-ons: lossless skill compression, license handling, and add/remove for every agent."""

import json
from importlib import resources

import pytest

from keelyard import pack
from keelyard.adapters import install as inst
from keelyard.pack.compress import compress_markdown, lossless, words

SAMPLE = ("""---
name: demo
description: A demo skill.   Keep   this.
---

# Title


Some   text with **bold**   and `code  spaced`.{trail}

<!-- prettier-ignore -->
| Col A   |   Col B |
| :------ | ------: |
| `a|b`   | x  y    |

---

- one

- two
  continued

```python
def f():{trail}
    return  1   # spacing inside code stays
```
""").replace("{trail}", "   ")


def test_compress_keeps_every_word_and_code():
    out = compress_markdown(SAMPLE)
    assert lossless(SAMPLE, out)
    assert out.startswith("---\nname: demo\ndescription: A demo skill.   Keep   this.\n---\n")  # frontmatter untouched
    assert "|-|-|" in out and "|Col A|Col B|" in out and "|`a|b`|x y|" in out
    assert "    return  1   # spacing inside code stays" in out and "def f():\n" in out
    assert "prettier-ignore" not in out and "\n\n\n" not in out
    assert "- one\n- two\n  continued" in out
    assert compress_markdown(out) == out
    assert len(out) < len(SAMPLE)


def test_lossless_catches_a_dropped_word():
    assert not lossless(SAMPLE, SAMPLE.replace("bold", ""))
    assert words("a  b\n\nc") == ["a", "b", "c"]


def _bundled():
    return json.loads((resources.files("keelyard.pack") / "bundled.json").read_text(encoding="utf-8"))


def test_bundled_skills_are_compressed_licensed_and_attributed():
    root = resources.files("keelyard.pack")
    manifest = _bundled()
    assert manifest, "bundled.json is empty"
    for name, entry in manifest.items():
        assert entry["license"] in {"MIT", "Apache-2.0"}, name
        assert len(entry["sha"]) == 40
        assert (root / "licenses" / f"{name}.txt").read_text(encoding="utf-8").strip()
        assert sorted(entry["skills"]) == pack.bundled_skills(name)
        for skill, info in entry["skills"].items():
            d = root / "skills" / name / skill
            assert "SKILL.md" in info["files"]
            notice = (d / "NOTICE.keelyard").read_text(encoding="utf-8")
            assert entry["repo"] in notice and entry["sha"] in notice
            for rel in info["files"]:
                if rel.endswith(".md"):
                    text = (d / rel).read_text(encoding="utf-8")
                    assert compress_markdown(text) == text, f"{name}/{skill}/{rel} is not in compressed form"


def test_link_only_and_unlicensed_addons_are_never_vendored():
    vendored = set(_bundled())
    for a in pack.CATALOG.values():
        if a.link:
            assert a.skills is None and a.name not in vendored and a.why_link
        if a.skills:
            assert a.skills in vendored
    for name in ("genkit", "vercel-skills", "impeccable", "ui-ux-pro-max", "planning-with-files", "egm"):
        assert pack.CATALOG[name].link
    assert not any(a.name == "serena" and a.skills for a in pack.CATALOG.values())  # GPL app: config only


def test_add_and_remove_for_claude(project, monkeypatch):
    monkeypatch.setattr(pack.shutil, "which", lambda command: "/tools/npx" if command == "npx" else None)
    (project / ".mcp.json").write_text(json.dumps({"mcpServers": {"mine": {"command": "x"}}}), encoding="utf-8")
    res = pack.add("context7", project, ["claude"])
    assert not res["warn"] and res["next"]
    skill = project / ".claude" / "skills" / "context7-mcp"
    assert (skill / "SKILL.md").is_file() and (skill / "LICENSE.txt").is_file() and (skill / "NOTICE.keelyard").is_file()
    servers = json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert servers["context7"] == {"command": "npx", "args": ["-y", "@upstash/context7-mcp@latest"]} and "mine" in servers
    assert pack.status(project)[0][1] == "ok"
    pack.remove("context7", project)
    assert not (project / ".claude" / "skills").exists()
    assert json.loads((project / ".mcp.json").read_text(encoding="utf-8")) == {"mcpServers": {"mine": {"command": "x"}}}
    assert not (project / ".keelyard" / "pack.json").exists()


def test_add_codex_writes_named_toml_block_and_agents_skills(project):
    cfg = project / ".codex" / "config.toml"
    cfg.parent.mkdir()
    cfg.write_text('model = "gpt-5"\n', encoding="utf-8")
    pack.add("exa", project, ["codex"])
    pack.add("serena", project, ["codex"])
    text = cfg.read_text(encoding="utf-8")
    assert text.startswith('model = "gpt-5"\n')
    assert '[mcp_servers.exa]\nurl = "https://mcp.exa.ai/mcp"' in text
    assert '"--context=codex"' in text
    assert (project / ".agents" / "skills" / "search" / "SKILL.md").is_file()
    pack.remove("exa", project)
    pack.remove("serena", project)
    assert cfg.read_text(encoding="utf-8").strip() == 'model = "gpt-5"'
    assert not (project / ".agents").exists()


def test_add_opencode_shares_skills_with_claude_and_uses_remote_type(project):
    pack.add("exa", project, ["claude", "opencode"])
    oc = json.loads((project / "opencode.json").read_text(encoding="utf-8"))
    assert oc["mcp"]["exa"] == {"type": "remote", "url": "https://mcp.exa.ai/mcp", "enabled": True}
    assert not (project / ".opencode" / "skills").exists()  # OpenCode reads .claude/skills
    claude = json.loads((project / ".mcp.json").read_text(encoding="utf-8"))
    assert claude["mcpServers"]["exa"] == {"type": "http", "url": "https://mcp.exa.ai/mcp"}
    pack.remove("exa", project)
    assert not (project / "opencode.json").exists() and not (project / ".mcp.json").exists()


def test_remove_keeps_edited_files_and_user_skills(project):
    mine = project / ".claude" / "skills" / "brainstorming" / "SKILL.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("my own skill\n", encoding="utf-8")
    res = pack.add("superpowers", project, ["claude"])
    assert any("brainstorming" in w for w in res["warn"])
    assert mine.read_text(encoding="utf-8") == "my own skill\n"
    edited = project / ".claude" / "skills" / "systematic-debugging" / "SKILL.md"
    edited.write_text(edited.read_text(encoding="utf-8") + "\nmy note\n", encoding="utf-8")
    res = pack.remove("superpowers", project)
    assert edited.exists() and res["warn"]
    assert mine.exists()
    assert not (project / ".claude" / "skills" / "writing-plans").exists()


def test_clashing_skill_names_across_packs_are_not_overwritten(project):
    pack.add("agent-skills", project, ["claude"])
    tdd = project / ".claude" / "skills" / "test-driven-development" / "SKILL.md"
    before = tdd.read_bytes()
    res = pack.add("superpowers", project, ["claude"])
    assert any("test-driven-development" in w and "agent-skills" in w for w in res["warn"])
    assert tdd.read_bytes() == before
    pack.remove("superpowers", project)
    assert tdd.read_bytes() == before


def test_link_only_addon_changes_nothing(project):
    before = sorted(p.name for p in project.iterdir())
    res = pack.add("genkit", project, [])
    assert res["link"] and "license" in res["why"]
    assert sorted(p.name for p in project.iterdir()) == before


def test_mcp_entry_that_is_not_ours_is_left_alone(project):
    (project / ".mcp.json").write_text(json.dumps({"mcpServers": {"tavily": {"url": "https://mine"}}}), encoding="utf-8")
    res = pack.add("tavily", project, ["claude"])
    assert res["warn"] and not res["done"]
    pack.remove("tavily", project)
    assert json.loads((project / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["tavily"] == {"url": "https://mine"}


def test_uninstall_agent_drops_its_addons(project, monkeypatch):
    from keelyard.cli import main

    monkeypatch.chdir(project)
    inst.install("claude", project)
    assert main(["add", "qmd", "--agent", "claude", "--json"]) == 0
    assert (project / ".claude" / "skills" / "qmd" / "SKILL.md").is_file()
    assert main(["uninstall", "claude", "--json"]) == 0
    assert not (project / ".claude" / "skills" / "qmd").exists()
    assert not (project / ".keelyard" / "pack.json").exists()


def test_rewind_never_reverts_addon_skills(project):
    from keelyard import config, snapshot

    pack.add("qmd", project, ["claude"])
    assert "/.claude/skills/qmd/\n" in snapshot.Shadow(config.load(project)).excludes()


def test_unknown_addon_has_a_hint(project):
    with pytest.raises(inst.InstallError, match="keelyard add --list"):
        pack.add("nope", project, ["claude"])


def test_list_reports_startup_cost(project, monkeypatch, capsys):
    from keelyard.cli import main

    monkeypatch.chdir(project)
    assert main(["add", "--list", "--json"]) == 0
    rows = {r["name"]: r for r in json.loads(capsys.readouterr().out)["addons"]}
    assert rows["superpowers"]["startup_tokens"] > 0 and rows["serena"]["kind"] == "mcp" and rows["genkit"]["kind"] == "link"


def test_add_dry_run_matches_install_without_writing(project):
    cfg = project / ".codex" / "config.toml"
    cfg.parent.mkdir()
    cfg.write_text('model = "gpt-5"\n', encoding="utf-8")
    before = set(project.rglob("*"))

    preview = pack.add("exa", project, ["codex", "opencode"], dry_run=True)

    assert preview["done"]
    assert set(project.rglob("*")) == before
    assert cfg.read_text(encoding="utf-8") == 'model = "gpt-5"\n'
    assert preview == pack.add("exa", project, ["codex", "opencode"])


def test_add_cli_dry_run_reports_plan_without_writing(project, monkeypatch, capsys):
    from keelyard.cli import main

    monkeypatch.chdir(project)
    before = set(project.rglob("*"))

    assert main(["add", "exa", "--agent", "codex", "--dry-run", "--json"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["dry_run"] is True
    assert plan["done"]
    assert set(project.rglob("*")) == before


def test_doctor_warns_if_stdio_mcp_command_is_missing(project, monkeypatch):
    pack.add("qmd", project, ["codex"])
    looked_up = []

    def missing(command):
        looked_up.append(command)
        return None

    monkeypatch.setattr(pack.shutil, "which", missing)
    [(name, state, detail)] = pack.status(project)
    assert (name, state) == ("qmd", "warn")
    assert looked_up == ["qmd"]
    assert "npm install -g @tobilu/qmd" in detail


def test_doctor_warns_when_one_skill_sits_in_two_folders(project, capsys):
    from keelyard.cli import main

    for folder in (".claude/skills/x", ".opencode/skills/x"):
        (project / folder).mkdir(parents=True)
        (project / folder / "SKILL.md").write_text("---\nname: x\n---\n")
    (project / ".opencode" / "plugins").mkdir(parents=True)
    (project / ".opencode" / "plugins" / "keelyard.js").write_text("// keelyard\n")
    main(["doctor", "--json"])  # exit code depends on this machine's optional deps; the rows are what matter
    checks = json.loads(capsys.readouterr().out)["checks"]
    [row] = [c for c in checks if c["check"] == "x" and c["state"] == "warn"]
    assert ".claude/skills" in row["detail"] and ".opencode/skills" in row["detail"]


def test_doctor_skips_duplicate_check_without_opencode(project, capsys):
    from keelyard.cli import main

    for folder in (".claude/skills/x", ".agents/skills/x"):  # claude + codex: one copy per agent, not a warning
        (project / folder).mkdir(parents=True)
        (project / folder / "SKILL.md").write_text("---\nname: x\n---\n")
    main(["doctor", "--json"])
    checks = json.loads(capsys.readouterr().out)["checks"]
    assert not [c for c in checks if c["check"] == "x" and c["state"] == "warn"]


def test_doctor_ignores_stdio_command_for_skills_only(project, monkeypatch):
    pack.add("qmd", project, ["codex"], mcp=False)
    monkeypatch.setattr(pack.shutil, "which", lambda command: None)
    [(name, state, _)] = pack.status(project)
    assert (name, state) == ("qmd", "ok")
