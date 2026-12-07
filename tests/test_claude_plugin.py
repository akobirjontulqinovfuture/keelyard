"""The Claude Code plugin in plugins/keelyard: manifests, hooks and the launcher script."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from keelyard import __version__, hooks
from keelyard.adapters.install import CLAUDE_EVENTS
from keelyard.cli import _parser

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins" / "keelyard"


def test_manifests_point_at_the_plugin_and_match_the_package_version():
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
    assert [p["source"] for p in market["plugins"]] == ["./plugins/keelyard"]
    assert json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"] == __version__


def test_plugin_hooks_match_the_project_install():
    got = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]
    assert set(got) == set(CLAUDE_EVENTS)
    for event, matcher in CLAUDE_EVENTS.items():
        (entry,) = got[event]
        assert entry.get("matcher") == matcher
        (h,) = entry["hooks"]
        assert h["command"].endswith(f"scripts/keelyard.sh\" hook claude {event}")
        assert h["timeout"] == (900 if event == "Stop" else 30)


def test_slash_commands_only_call_real_cli_commands():
    names = set(_parser()._subparsers._group_actions[0].choices)  # type: ignore[union-attr]
    used = set()
    for f in (PLUGIN / "commands").glob("*.md"):
        used |= set(re.findall(r'keelyard\.sh" (\w+)', f.read_text()))
    assert used and used <= names


@pytest.mark.skipif(shutil.which("sh") is None or os.name == "nt", reason="needs a POSIX sh")
def test_launcher_prefers_the_installed_cli_and_marks_plugin_calls(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "keelyard"
    fake.write_text('#!/bin/sh\necho "args=$* plugin=$KEELYARD_PLUGIN"\n')
    fake.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    r = subprocess.run(["sh", str(PLUGIN / "scripts" / "keelyard.sh"), "hook", "claude", "Stop"],
                       capture_output=True, text=True, env=env, timeout=30)
    assert r.stdout.strip() == "args=hook claude Stop plugin=1"


@pytest.mark.skipif(shutil.which("sh") is None or os.name == "nt", reason="needs a POSIX sh")
def test_launcher_without_keelyard_never_breaks_the_session(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    sh = shutil.which("sh")
    r = subprocess.run([sh, str(PLUGIN / "scripts" / "keelyard.sh"), "hook", "claude", "Stop"],
                       capture_output=True, text=True, env={"PATH": str(empty)}, timeout=30)
    assert r.returncode == 0 and "pipx install keelyard" in r.stderr


def test_plugin_hook_stays_quiet_when_the_project_is_already_wired(project, monkeypatch, capsys):
    monkeypatch.setenv("KEELYARD_PLUGIN", "1")
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO(json.dumps({"cwd": str(project)})))
    assert hooks.main("claude", "SessionStart") == 0
    assert "keelyard" in capsys.readouterr().out  # not wired yet: the plugin does the work

    from keelyard.adapters.install import install

    install("claude", project)
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO(json.dumps({"cwd": str(project)})))
    assert hooks.main("claude", "SessionStart") == 0
    assert capsys.readouterr().out == ""  # the project's own hooks fire instead; never twice
