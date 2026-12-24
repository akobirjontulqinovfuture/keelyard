from keelyard import hooks
from keelyard.filters import filter_output, git_status

CARGO = """running 3 tests
test tests::ok_1 ... ok
test tests::ok_2 ... ok
test tests::bad_sum ... FAILED

failures:

---- tests::bad_sum stdout ----

thread 'tests::bad_sum' panicked at src/lib.rs:6:25:
assertion `left == right` failed: sum mismatch
  left: 4
 right: 5
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::bad_sum

test result: FAILED. 2 passed; 1 failed; 0 ignored
"""

RUFF_FULL = """E501 Line too long (86 > 79)
  --> django/utils/_os.py:33:80
   |
33 |                     head, mode=parent_mode, exist_ok=exist_ok
   |                                                                ^^^^^
   |

E501 Line too long (90 > 79)
  --> django/utils/html.py:12:80
   |

Found 2 errors.
"""


def test_cargo_keeps_whole_failure_block():
    out = filter_output("cargo test", CARGO)
    for must in ["bad_sum", "sum mismatch", "left: 4", "right: 5", "test result: FAILED"]:
        assert must in out
    assert "ok_1" not in out and "RUST_BACKTRACE" not in out


def test_ruff_full_format_grouped_with_locations():
    out = filter_output("ruff check .", RUFF_FULL)
    assert "E501" in out and "_os.py:33:80" in out and "html.py:12:80" in out
    assert "^^^^" not in out


def test_pytest_failures_only():
    raw = "\n".join([f"test_x.py::test_ok[{i}] PASSED" for i in range(200)] + [
        "=================================== FAILURES ===================================",
        "___________________________________ test_bad ___________________________________",
        ">       assert parse('{}') == [1]", "E       KeyError: 'items'", "test_x.py:7: KeyError",
        "=========================== short test summary info ============================",
        "FAILED test_x.py::test_bad - KeyError: 'items'", "========================= 1 failed, 200 passed in 0.31s ========================="])
    out = filter_output("pytest -v", raw)
    assert "test_ok[5]" not in out
    for must in ["KeyError: 'items'", "test_x.py:7", "FAILED test_x.py::test_bad", "1 failed, 200 passed"]:
        assert must in out


def test_git_status_long_and_porcelain():
    long = "On branch main\nChanges not staged for commit:\n\tmodified:   a.py\n\tdeleted:    b.py\n\nUntracked files:\n\tc.md\n"
    assert git_status(long) == "branch main\nmodified (1): a.py\ndeleted (1): b.py\nuntracked (1): c.md"
    assert "untracked (1): n.txt" in git_status("## main\n M x.py\n?? n.txt\n")


def test_never_grows():
    assert filter_output("git status", "tiny") == "tiny"


def test_codex_string_tool_response_is_filtered_without_updated_tool_output(cfg, project, capsys, monkeypatch):
    """Codex CLI 0.165 sends tool_response as text and rejects updatedToolOutput."""
    import io
    import json
    import sys

    big = "\n".join(f"tests/test_a.py::test_{i} PASSED" for i in range(300))
    big += "\nFAILED tests/test_a.py::test_9 - boom\n= 1 failed, 299 passed ="
    ev = {"session_id": "s", "cwd": str(project), "tool_name": "Bash", "tool_input": {"command": "pytest -v"},
          "tool_response": big}
    out = hooks.handle("PostToolUse", ev, cfg)
    assert "FAILED tests/test_a.py::test_9" in out["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
    warn = {"systemMessage": "rm -rf", "hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "rm -rf"}}
    assert hooks._codex_output(warn) == warn  # brief and the destructive guard stay as Codex already accepts them
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(ev)))
    assert hooks.main("codex", "PostToolUse") == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["continue"] is False and "updatedToolOutput" not in json.dumps(printed)
    assert "FAILED tests/test_a.py::test_9" in printed["stopReason"] and len(printed["stopReason"]) < len(big) / 5


def test_claude_bash_posttooluse_replaces_output(cfg, project):
    big = "\n".join(f"tests/test_a.py::test_{i} PASSED" for i in range(300))
    big += "\nFAILED tests/test_a.py::test_9 - boom\n= 1 failed, 299 passed ="
    ev = {"session_id": "s", "tool_name": "Bash", "tool_input": {"command": "pytest -v"},
          "tool_response": {"stdout": big, "stderr": "", "interrupted": False, "isImage": False}}
    out = hooks.handle("PostToolUse", ev, cfg)
    new = out["hookSpecificOutput"]["updatedToolOutput"]
    assert set(new) == {"stdout", "stderr", "interrupted", "isImage"}
    assert "FAILED tests/test_a.py::test_9" in new["stdout"] and len(new["stdout"]) < len(big) / 5
    rid = new["stdout"].rsplit("keelyard recall ", 1)[1].rstrip("]")
    assert (cfg.state / "raw" / rid).read_text().startswith("tests/test_a.py::test_0")
    small = dict(ev, tool_response={"stdout": "ok", "stderr": "", "interrupted": False, "isImage": False})
    assert hooks.handle("PostToolUse", small, cfg) is None


def test_pytest_drops_library_frames_and_shrinks_banners():
    from keelyard.filters import pytest as f
    out = ("==================================== ERRORS ====================================\n"
           "__________________________ ERROR collecting test_m.py __________________________\n"
           "/x/.venv/lib/python3.13/site-packages/_pytest/python.py:508: in importtestmodule\n"
           "/usr/lib/python3.13/importlib/__init__.py:88: in import_module\n"
           "test_m.py:1: in <module>\n"
           "E   SyntaxError: expected ':'\n"
           "=========================== short test summary info ============================\n"
           "ERROR test_m.py\n")
    got = f(out)
    assert "site-packages" not in got and "importlib" not in got
    assert "test_m.py:1: in <module>" in got and "SyntaxError" in got
    assert "== ERRORS ==" in got and "__ ERROR collecting test_m.py __" in got
    assert len(got) < len(out) / 2


def test_run_never_makes_small_output_bigger(tmp_path):
    import sys

    from keelyard.filters import run_filtered
    code, out = run_filtered(f'{sys.executable} -c "print(42)"', tmp_path, tmp_path / "raw")
    assert code == 0 and out == "42"
    assert not (tmp_path / "raw").exists()


def test_type_checkers_keep_every_location_and_error_code():
    """Issue #1: real mypy and pyright output; every path:line and every error code must survive."""
    import re
    from pathlib import Path

    corpus = Path(__file__).parent / "corpus"
    for cmd, name, code_re in [("mypy src", "mypy", r"\[([a-z-]+)\]$"), ("pyright src", "pyright", r"\((report\w+)\)$")]:
        raw = (corpus / f"{name}.log").read_text(encoding="utf-8")
        out = filter_output(cmd, raw)
        locs = re.findall(r"(src/bad\.py:\d+(?::\d+)?)(?::| -) error", raw)
        codes = [m.group(1) for ln in raw.splitlines() if (m := re.search(code_re, ln.strip()))]
        assert locs and codes
        assert all(loc in out for loc in locs), (name, out)
        assert all(c in out for c in codes), (name, out)


def test_filter_is_found_behind_the_prefixes_agents_type():
    from keelyard import filters as f

    for cmd in ("pytest -q", ".venv/bin/python -m pytest -v", "/usr/bin/python3.12 -m pytest", "cd app && pytest -v",
                "PYTHONPATH=src FOO='a b' pytest", "timeout 60 pytest", "uv run pytest", "poetry run python -m pytest",
                "pytest -v 2>&1 | tail -50", "cd app; export X=1; .venv/bin/pytest -k 'a and b'", "pytest; true",
                r"C:\proj\.venv\Scripts\python -m pytest", "pytest tests/a.py && pytest tests/b.py"):
        assert f.pick(cmd) is f.pytest, cmd
    assert f.pick("npx jest") is f.pick("cd web && yarn test") is f.pick("pnpm exec vitest run") is f.generic_tests
    assert f.pick("python -m ruff check src") is f.pick("npx --yes eslint .") is f.lint


def test_no_specific_filter_when_programs_share_the_output():
    from keelyard import filters as f

    for cmd in ("pytest && ruff check .", "git status && git diff", "pytest | grep foo", "echo pytest", "cat pytest.log",
                "python -c 'import os; print(1)'", "echo 'x && pytest'", "pytest; ./deploy.sh", "", "x" * 5000):
        assert f.pick(cmd) is None, cmd
    both = "\n".join(f"t.py::test_{i} PASSED" for i in range(200)) + "\n== 200 passed in 1s ==\napp.py:3:1: F401 unused import"
    assert "F401 unused import" in filter_output("pytest -v && ruff check .", both)


def test_long_output_is_read_from_the_file_claude_code_keeps(cfg, project, tmp_path):
    """Claude Code 2.1.358 cuts stdout and stores the whole output in persistedOutputPath."""
    from keelyard.proof import Proof

    full = "\n".join(f"tests/test_a.py::test_{i} PASSED" for i in range(3000)) + "\n===== 3000 passed in 9.1s ====="
    saved = tmp_path / "out.txt"
    saved.write_text(full)
    ev = {"session_id": "s", "tool_name": "Bash", "tool_input": {"command": ".venv/bin/pytest -v"},
          "tool_response": {"stdout": full[:12000], "stderr": "", "persistedOutputPath": str(saved)}}
    out = hooks.handle("PostToolUse", ev, cfg)
    assert "3000 passed" in out["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
    assert Proof(cfg, "s").load().test_runs[-1]["exit"] == 0
    ev["tool_response"]["persistedOutputPath"] = str(tmp_path / "gone.txt")
    assert hooks.handle("PostToolUse", ev, cfg) is None  # never present a cut-off head as the filtered whole
