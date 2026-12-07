"""`keelyard gain`: what keelyard did for you, counted on your machine.

Every time keelyard shortens something before the model reads it (a filtered shell
result, a repeat read it skipped, a diff sent instead of a whole file) it appends one
line to a small local ledger. `keelyard gain` adds those lines up and puts them next to
the proof and rewind records the project already keeps.

Token numbers are estimates (about 4 characters per token, the same rule keelyard uses
everywhere else); they compare what the model would have read with what it did read.
Nothing leaves the machine.
"""

from __future__ import annotations

import json
import os
import time
from collections import defaultdict
from pathlib import Path

from .config import Config, data_home

LEDGER = "gain.jsonl"

SOURCES = {
    "filter": "shell output filtered",
    "run": "keelyard run / run_compact",
    "read-skip": "repeat reads skipped",
    "read-diff": "diffs sent instead of rereads",
}


def _append(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = (json.dumps(rec, separators=(",", ":")) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)  # one short O_APPEND write: safe across hooks
    try:
        os.write(fd, line)
    finally:
        os.close(fd)


def record(state: Path, source: str, before: int, after: int) -> None:
    """Note that `before` estimated tokens reached the model as `after`. Never raises."""
    if before <= after or os.environ.get("KEELYARD_NO_GAIN"):
        return
    rec = {"ts": round(time.time(), 1), "src": source, "before": int(before), "after": int(after)}
    try:
        _append(state / LEDGER, rec)
        _append(data_home() / LEDGER, {**rec, "project": str(state.parent)})
    except OSError:
        pass  # counting must never break the agent's tool call


def _read(path: Path) -> list[dict]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    out = []
    for ln in text.splitlines():
        try:
            r = json.loads(ln)
        except ValueError:
            continue  # a torn or hand-edited line: skip it, keep counting the rest
        if isinstance(r, dict) and isinstance(r.get("before"), int) and isinstance(r.get("after"), int):
            out.append(r)
    return out


def _savings(rows: list[dict], since: float = 0.0) -> dict:
    by: dict[str, dict] = defaultdict(lambda: {"events": 0, "before": 0, "after": 0})
    for r in rows:
        if r.get("ts", 0) < since:
            continue
        b = by[str(r.get("src", "other"))]
        b["events"] += 1
        b["before"] += r["before"]
        b["after"] += r["after"]
    total = {"events": sum(b["events"] for b in by.values()), "before": sum(b["before"] for b in by.values()),
             "after": sum(b["after"] for b in by.values())}
    total["saved"] = total["before"] - total["after"]
    total["percent"] = round(100 * total["saved"] / total["before"], 1) if total["before"] else 0.0
    for b in by.values():
        b["saved"] = b["before"] - b["after"]
    return {"total": total, "by_source": dict(by)}


def _midnight() -> float:
    t = time.localtime()
    return time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))


def _proof_stats(cfg: Config) -> dict:
    sessions = runs = passed = blocked = proven = 0
    for f in sorted((cfg.state / "proof").glob("*/bundle.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        tr = [r for r in d.get("test_runs", []) if isinstance(r, dict)]
        gate = [g for g in d.get("gate", []) if isinstance(g, dict)]
        if not tr and not gate and not d.get("requirements"):
            continue
        sessions += 1
        runs += len(tr)
        passed += sum(1 for r in tr if r.get("exit") == 0)
        blocked += sum(1 for g in gate if g.get("blocked"))
        proven += any(not g.get("blocked") and not g.get("open") for g in gate)
    return {"sessions": sessions, "test_runs": runs, "test_runs_passed": passed, "test_runs_failed": runs - passed,
            "done_blocked": blocked, "sessions_proven": proven}


def _rewind_stats(cfg: Config) -> dict:
    try:
        from .snapshot import Shadow

        steps = Shadow(cfg).steps()
    except Exception:  # noqa: BLE001 - no git, or no snapshots yet: report zero, don't fail
        steps = []
    return {"steps": len(steps), "rewinds": sum(1 for s in steps if s.tool == "rewind")}


def report(cfg: Config, everywhere: bool = False) -> dict:
    if everywhere:
        rows = _read(data_home() / LEDGER)
        per: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            per[str(r.get("project", "?"))].append(r)
        return {"scope": "all projects", "all_time": _savings(rows), "today": _savings(rows, _midnight()),
                "projects": {p: _savings(rs)["total"] for p, rs in sorted(per.items())}}
    rows = _read(cfg.state / LEDGER)
    return {"scope": str(cfg.root), "all_time": _savings(rows), "today": _savings(rows, _midnight()),
            "proof": _proof_stats(cfg), "rewind": _rewind_stats(cfg)}
