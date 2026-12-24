import json

from keelyard.adapters.install import install


def test_install_claude_idempotent(project):
    (project / ".claude").mkdir()
    (project / ".claude" / "settings.json").write_text(json.dumps(
        {"permissions": {"allow": ["Bash(ls)"]}, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "say done"}]}]}}))
    install("claude", project)
    install("claude", project)
    s = json.loads((project / ".claude" / "settings.json").read_text())
    assert s["permissions"]["allow"] == ["Bash(ls)"]
    stop_cmds = [h["command"] for g in s["hooks"]["Stop"] for h in g["hooks"]]
    assert stop_cmds.count("say done") == 1 and sum("keelyard" in c for c in stop_cmds) == 1
    assert s["hooks"]["PreToolUse"][0]["matcher"] .startswith("Read|")
    assert json.loads((project / ".mcp.json").read_text())["mcpServers"]["keelyard"]["args"] == ["mcp"]


def test_install_codex_and_opencode(project, monkeypatch):
    monkeypatch.setenv("KEELYARD_OPENCODE_MCP", "1")
    install("codex", project)
    h = json.loads((project / ".codex" / "hooks.json").read_text())
    assert "Stop" in h["hooks"] and "PostToolUse" in h["hooks"]
    install("opencode", project)
    assert "session.idle" in (project / ".opencode" / "plugins" / "keelyard.js").read_text()
    assert json.loads((project / "opencode.json").read_text())["mcp"]["keelyard"]["type"] == "local"


def _tree(root):
    return {str(p.relative_to(root)): (p.read_bytes() if p.is_file() else None)
            for p in sorted(root.rglob("*")) if ".git" not in p.parts and ".keelyard" not in p.parts}


def test_uninstall_restores_project_byte_for_byte(project):
    from keelyard.adapters.install import uninstall

    (project / "CLAUDE.md").write_text("# mine\n")
    (project / ".claude").mkdir()
    (project / ".claude" / "settings.json").write_text('{"permissions":{"allow":["Bash(ls)"]},"env":{"X":"1"}}\n')
    (project / "opencode.json").write_text('{"model":"m"}\n')
    before = _tree(project)
    for a in ("claude", "codex", "opencode"):
        install(a, project, preset="lean")
    assert _tree(project) != before
    for a in ("claude", "codex", "opencode"):
        uninstall(a, project)
    assert _tree(project) == before  # no leftover {} files, empty folders, or reformatted JSON


def test_uninstall_keeps_user_edits_made_after_install(project):
    from keelyard.adapters.install import uninstall

    install("claude", project)
    s = json.loads((project / ".claude" / "settings.json").read_text())
    s["env"] = {"MINE": "1"}
    (project / ".claude" / "settings.json").write_text(json.dumps(s))
    uninstall("claude", project)
    assert json.loads((project / ".claude" / "settings.json").read_text()).get("env", {}).get("MINE") == "1"


def test_uninstall_restores_crlf_and_trailing_newlines_exactly(project):
    from keelyard.adapters.install import uninstall

    (project / "CLAUDE.md").write_bytes(b"# mine\r\nline two\r\n\r\n")
    (project / "AGENTS.md").write_bytes(b"# agents\n\n\n")
    for a in ("claude", "codex", "opencode"):
        install(a, project)
    uninstall("codex", project)  # opencode still uses AGENTS.md: its block must stay
    assert b"keelyard:start" in (project / "AGENTS.md").read_bytes()
    for a in ("claude", "opencode"):
        uninstall(a, project)
    assert (project / "CLAUDE.md").read_bytes() == b"# mine\r\nline two\r\n\r\n"
    assert (project / "AGENTS.md").read_bytes() == b"# agents\n\n\n"


def test_terse_rule_in_every_preset_and_opt_out(project, monkeypatch):
    from keelyard.adapters.install import _guide, uninstall

    rule = _guide("terse.md").strip()
    for preset in ("lean", "balanced", "max-quality"):
        for agent, f in (("claude", "CLAUDE.md"), ("codex", "AGENTS.md")):
            install(agent, project, preset=preset)
            assert rule in (project / f).read_text(), (preset, agent)
            uninstall(agent, project)
    install("claude", project, terse=False)
    assert rule not in (project / "CLAUDE.md").read_text()
    uninstall("claude", project)
    monkeypatch.setenv("KEELYARD_TERSE", "0")
    install("codex", project)
    assert rule not in (project / "AGENTS.md").read_text()


def test_terse_rule_is_short():
    from keelyard.adapters.install import _guide

    assert len(_guide("terse.md")) // 4 <= 40  # measured to save more output tokens than it costs (bench/terse.py)


def test_doctor_flags_claude_hooks_from_an_older_keelyard(project, capsys):
    from keelyard.adapters.install import install, missing_claude_events
    from keelyard.cli import main

    assert missing_claude_events(project) == []  # not wired at all: nothing to flag
    install("claude", project)
    assert missing_claude_events(project) == []
    path = project / ".claude" / "settings.json"
    data = json.loads(path.read_text())
    del data["hooks"]["PostToolUseFailure"]
    path.write_text(json.dumps(data))
    assert missing_claude_events(project) == ["PostToolUseFailure"]
    main(["doctor", "--json"])
    checks = json.loads(capsys.readouterr().out)["checks"]
    assert [c for c in checks if c["check"] == "claude hooks" and "PostToolUseFailure" in c["detail"]]


def test_new_claude_md_keeps_the_projects_agents_md_in_force(project):
    from keelyard.adapters.install import install, uninstall

    (project / "AGENTS.md").write_text("# Rules\nUse tabs.\n")
    for _ in range(2):  # and again on a rerun
        install("claude", project)
        assert (project / "CLAUDE.md").read_text().count("@AGENTS.md") == 1
    uninstall("claude", project)
    assert not (project / "CLAUDE.md").exists() and (project / "AGENTS.md").read_text() == "# Rules\nUse tabs.\n"
    (project / "CLAUDE.md").write_text("mine\n")  # the user already chose what Claude Code reads
    install("claude", project)
    assert "@AGENTS.md" not in (project / "CLAUDE.md").read_text()


def test_no_agents_md_import_when_it_only_holds_keelyards_block(project):
    from keelyard.adapters.install import install

    install("codex", project)
    install("claude", project)
    assert "@AGENTS.md" not in (project / "CLAUDE.md").read_text()
