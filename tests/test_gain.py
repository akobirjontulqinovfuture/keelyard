"""`keelyard gain`, the savings ledger behind it, and rewind preview/undo."""

import json
import subprocess

from test_global import home, ky  # noqa: F401  (fixture re-export)

from keelyard import gain
from keelyard.filters import run_filtered
from keelyard.saver import ReadCache
from keelyard.snapshot import Shadow


def _proj(tmp_path):
    p = tmp_path / "p"
    p.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=p, check=True)
    return p


def test_run_records_what_the_model_did_not_read(cfg, project):
    script = "for i in range(300): print('tests/test_x.py::test_%d PASSED' % i)"
    code, out = run_filtered(f'python -c "{script}"', project, cfg.state / "raw")
    assert code == 0
    r = gain.report(cfg)
    tot = r["all_time"]["total"]
    assert tot["events"] == 1 and tot["saved"] > 0
    assert tot["after"] >= len(out) // 4  # the footer the model reads is counted, not hidden
    assert r["all_time"]["by_source"]["run"]["events"] == 1
    assert gain.report(cfg, everywhere=True)["projects"][str(project)]["saved"] == tot["saved"]


def test_small_output_records_nothing(cfg, project):
    run_filtered("python -c \"print(1)\"", project, cfg.state / "raw")
    assert gain.report(cfg)["all_time"]["total"]["events"] == 0


def test_repeat_and_changed_reads_are_counted(cfg, project):
    big = project / "big.py"
    big.write_text("".join(f"def f{i}():\n    return {i}\n" for i in range(200)))
    rc = ReadCache(cfg, "s1")
    rc.read("big.py")
    rc.read("big.py")  # unchanged: one-line notice
    big.write_text(big.read_text().replace("return 7\n", "return 8\n"))
    rc.read("big.py")  # changed: diff only
    by = gain.report(cfg)["all_time"]["by_source"]
    assert by["read-skip"]["events"] == 1 and by["read-diff"]["events"] == 1
    assert by["read-skip"]["saved"] > 0 and by["read-diff"]["saved"] > 0


def test_ledger_survives_torn_lines_and_can_be_switched_off(cfg, project, monkeypatch):
    (cfg.state / gain.LEDGER).write_text('{"ts": 1, "src": "run", "before": 100, "after": 10}\n{"ts": 2, "src"\nnot json\n')
    assert gain.report(cfg)["all_time"]["total"]["saved"] == 90
    monkeypatch.setenv("KEELYARD_NO_GAIN", "1")
    gain.record(cfg.state, "run", 500, 5)
    assert gain.report(cfg)["all_time"]["total"]["saved"] == 90


def test_gain_cli_reports_proof_and_rewind(home, tmp_path):  # noqa: F811
    p = _proj(tmp_path)
    assert ky("init", "--no-agents", cwd=p).returncode == 0
    r = ky("gain", cwd=p)
    assert r.returncode == 0 and "no savings recorded yet" in r.stdout
    bundle = p / ".keelyard" / "proof" / "s1" / "bundle.json"
    bundle.parent.mkdir(parents=True)
    bundle.write_text(json.dumps({"session": "s1", "test_runs": [{"exit": 1}, {"exit": 0}],
                                  "gate": [{"blocked": True, "open": 1}, {"blocked": False, "open": 0}]}))
    d = json.loads(ky("gain", "--json", cwd=p).stdout)
    assert d["proof"] == {"sessions": 1, "test_runs": 2, "test_runs_passed": 1, "test_runs_failed": 1,
                          "done_blocked": 1, "sessions_proven": 1}
    assert "1 \"done\" claims held back until proven" in ky("gain", cwd=p).stdout
    assert ky("gain", "--global", "--json", cwd=p).returncode == 0


def test_rewind_dry_run_touches_nothing_and_undo_takes_a_rewind_back(cfg, project):
    sh = Shadow(cfg)
    first = sh.snapshot("manual")
    (project / "app.py").write_text("def add(a, b):\n    return a - b\n")
    (project / "new.py").write_text("x = 1\n")
    sh.snapshot("Edit")
    (project / "app.py").write_text("def add(a, b):\n    return 0\n")  # not snapshotted yet
    before = len(sh.steps())
    plan = sh.preview(first.step)
    assert plan["restore"] == ["app.py"] and plan["remove"] == ["new.py"] and plan["unsnapshotted"]
    assert len(sh.steps()) == before and (project / "new.py").exists()
    assert "return 0" in (project / "app.py").read_text()

    sh.rewind(first.step)
    assert not (project / "new.py").exists()
    sh.rewind(sh.last_rewind_safety())
    assert (project / "new.py").exists() and "return 0" in (project / "app.py").read_text()


def test_rewind_undo_without_a_rewind_explains(home, tmp_path):  # noqa: F811
    p = _proj(tmp_path)
    assert ky("init", "--no-agents", cwd=p).returncode == 0
    r = ky("rewind", "undo", cwd=p)
    assert r.returncode == 1 and "no rewind to undo yet" in r.stderr
