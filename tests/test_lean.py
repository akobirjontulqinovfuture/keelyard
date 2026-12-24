"""Lean mode: proof from ordinary shell test runs, no MCP for OpenCode by default, a small brief."""

import json
import sys

from keelyard import config, hooks
from keelyard.adapters.install import install
from keelyard.brain import brief
from keelyard.proof import Proof, parse_test_exit

PY_PASS = "tests/test_app.py::test_add PASSED\n" * 40 + "============ 66 passed in 0.20s ============\n"
PY_FAIL = "tests/test_app.py::test_add FAILED\n" + "x PASSED\n" * 40 + "===== 1 failed, 65 passed in 0.3s =====\n"


def ev(event, **kw):
    return {"session_id": "s1", "cwd": ".", **kw}


def test_exit_parsing():
    assert parse_test_exit(PY_PASS) == 0
    assert parse_test_exit(PY_FAIL) == 1
    assert parse_test_exit("ok  \tpkg\t0.1s\n") == 0
    assert parse_test_exit("Tests:       2 failed, 3 passed, 5 total") == 1
    assert parse_test_exit("hello") is None


def test_shell_test_run_is_proof(cfg, project):
    hooks.handle("UserPromptSubmit", ev("UserPromptSubmit", prompt="make add() take 3 args"), cfg)
    (project / "app.py").write_text("def add(a, b, c=0):\n    return a + b + c\n")
    hooks.handle("PostToolUse", ev("PostToolUse", tool_name="edit", tool_input={"filePath": "app.py"}), cfg)
    assert hooks.handle("Stop", ev("Stop"), cfg)["decision"] == "block"
    hooks.handle("PostToolUse", ev("PostToolUse", tool_name="bash", tool_input={"command": "python -m pytest -v"},
                                   tool_response={"stdout": PY_FAIL, "stderr": ""}), cfg)
    out = hooks.handle("Stop", ev("Stop"), cfg)
    assert out["decision"] == "block" and "failed" in out["reason"]
    res = hooks.handle("PostToolUse", ev("PostToolUse", tool_name="bash", tool_input={"command": "python -m pytest -v"},
                                         tool_response={"stdout": PY_PASS, "stderr": ""}), cfg)
    assert len(res["hookSpecificOutput"]["updatedToolOutput"]["stdout"]) < len(PY_PASS) / 3  # filtered too
    assert hooks.handle("Stop", ev("Stop"), cfg) is None
    b = Proof(cfg, "s1").load()
    assert b.requirements and b.requirements[0]["done"] and "66 passed" in b.requirements[0]["evidence"]


def test_non_test_shell_is_not_proof(cfg, project):
    (project / "app.py").write_text("x = 1\n")
    hooks.handle("PostToolUse", ev("PostToolUse", tool_name="edit", tool_input={"filePath": "app.py"}), cfg)
    hooks.handle("PostToolUse", ev("PostToolUse", tool_name="bash", tool_input={"command": "cat log.txt"},
                                   tool_response={"stdout": PY_PASS, "stderr": ""}), cfg)
    assert hooks.handle("Stop", ev("Stop"), cfg)["decision"] == "block"


def test_opencode_install_has_no_mcp_by_default(project):
    install("opencode", project)
    oc = project / "opencode.json"
    assert not oc.exists() or "keelyard" not in json.loads(oc.read_text()).get("mcp", {})
    js = (project / ".opencode" / "plugins" / "keelyard.js").read_text()
    assert "const MCP = false;" in js
    agents = (project / "AGENTS.md").read_text()
    assert "proof_requirements" not in agents and len(agents) < 420  # includes the terse-output rule


def test_opencode_mcp_opt_in(project, monkeypatch):
    monkeypatch.setenv("KEELYARD_OPENCODE_MCP", "1")
    install("opencode", project)
    assert json.loads((project / "opencode.json").read_text())["mcp"]["keelyard"]["type"] == "local"
    assert "const MCP = true;" in (project / ".opencode" / "plugins" / "keelyard.js").read_text()


def test_lean_brief_is_small_and_skips_agent_files(cfg, project):
    install("opencode", project)
    b = brief(cfg, "s1", lean=True)
    assert ".opencode" not in b and "AGENTS.md" not in b
    assert len(b) < 600


def _set(cfg_path, key, value):
    import re
    text = cfg_path.read_text()
    cfg_path.write_text(re.sub(rf"(?m)^{key} = .*$", f"{key} = {value}", text))


def test_brief_inlines_small_project_files(project):
    from keelyard import config

    config.init(project)
    _set(project / ".keelyard" / "config.toml", "inline_files_tokens", "800")
    cfg = config.load(project)
    b = brief(cfg, "s1", lean=True)
    assert "def add(a, b):" in b and "--- app.py" in b and "--- tests/test_app.py" in b


def test_auto_test_after_edit_appends_result_and_proves(project):
    import sys

    from keelyard import config

    config.init(project)
    p = project / ".keelyard" / "config.toml"
    _set(p, "auto_test_after_edit", "true")
    _set(p, "test_cmd", f'"{sys.executable} -m pytest -q"'.replace("\\", "/"))
    cfg = config.load(project)
    hooks.handle("UserPromptSubmit", ev("UserPromptSubmit", prompt="make add() take 3 args"), cfg)
    (project / "app.py").write_text("def add(a, b, c=0):\n    return a + b + c\n")
    out = hooks.handle("PostToolUse", ev("PostToolUse", tool_name="edit", tool_input={"filePath": "app.py"},
                                         tool_response={"stdout": "Edit applied.", "stderr": ""}), cfg)
    text = out["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
    assert text.startswith("Edit applied.") and "1 passed" in text and len(text) < 800
    assert hooks.handle("Stop", ev("Stop"), cfg) is None


def test_session_start_runs_tests_into_brief_when_auto(project):
    import sys

    from keelyard import config

    config.init(project)
    p = project / ".keelyard" / "config.toml"
    _set(p, "auto_test_after_edit", "true")
    _set(p, "test_cmd", f'"{sys.executable} -m pytest -q"'.replace("\\", "/"))
    cfg = config.load(project)
    out = hooks.handle("SessionStart", ev("SessionStart", source="startup", lean=True), cfg)
    text = out["hookSpecificOutput"]["additionalContext"]
    assert "before any edit" in text and "1 passed" in text
    assert Proof(cfg, "s1").load().test_runs[0]["phase"] == "before"


def test_proof_status_says_no_work_when_nothing_changed(cfg, project, capsys):
    from keelyard.cli import main

    assert Proof(cfg, "s1").state() == "no_work"
    assert main(["proof", "status"]) == 0
    out = capsys.readouterr().out
    assert "no work yet" in out and "proven" not in out
    main(["proof", "status", "--json"])
    data = json.loads(capsys.readouterr().out)
    assert data["state"] == "no_work" and data["proven"] is False
    main(["status"])
    assert "no work yet" in capsys.readouterr().out


def test_large_repo_brief_inlines_only_files_the_task_names(project):
    """Too many files for the budget: inline the ones holding the task's identifiers, not the smallest filler."""
    import subprocess

    from keelyard import config
    from keelyard.brain import inline_files

    for i in range(60):
        (project / f"mod_{i:02d}.py").write_text("".join(f"def h{i}_{j}(v):\n    return v * {j}\n\n" for j in range(12)))
    (project / "net.py").write_text("DEFAULT_TIMEOUT = 37\n\n\ndef parse_port(text):\n    return text.strip()\n" + "#\n" * 40)
    subprocess.run(["git", "add", "-A"], cwd=project, check=True)
    config.init(project)
    cfg = config.load(project)
    text = inline_files(cfg, 600, "parse_port() returns a string; it must return an int. Fix it.")
    assert "--- net.py" in text and "--- mod_" not in text and "keelyard searched every project file" in text
    assert approx(text) < 200
    # no task: smallest files first, as before
    assert inline_files(cfg, 600, "") == ""  # no task yet: random small files would be paid for on every request
    # everything fits: all files, whatever the task says
    small = inline_files(cfg, 100_000, "parse_port")
    assert "--- mod_00.py" in small and "--- net.py" in small


def approx(text):
    return len(text) // 4


def test_init_defaults_to_lean_preset():
    from keelyard.cli import _parser

    assert _parser().parse_args(["init"]).preset == "lean"
    assert _parser().parse_args(["init", "--preset", "balanced"]).preset == "balanced"


def test_slow_suite_never_costs_the_brief_or_a_wait_per_edit(project):
    """Claude Code kills a hook after 30 s: the brief and the edit's result must not wait for a long suite."""
    import time

    from keelyard.proof import Proof

    (project / "slow.py").write_text("import time\ntime.sleep(60)\n")
    cfg = config.load(project)
    pf = Proof(cfg, "slow")
    pf.opts["test_cmd"] = f'"{sys.executable}" slow.py' if sys.platform == "win32" else f"{sys.executable} slow.py"
    t0 = time.time()
    assert pf.quick_tests("before", limit=1) is None
    assert time.time() - t0 < 15 and pf.load().test_runs == []  # a cut-off run is no evidence
    t0 = time.time()
    assert pf.quick_tests("after", limit=30) is None and time.time() - t0 < 1  # remembered
    pf.opts["test_cmd"] = pf.opts["test_cmd"].replace("slow.py", "app.py")
    assert pf.quick_tests("after", limit=30)["exit"] == 0  # a new command is tried again
