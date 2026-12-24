"""How many tokens Claude Code sends to the model, with and without keelyard. No API key, $0.

The real `claude` binary runs against a local scripted model that records every request. The scripted agent takes
the same steps in every setup, on a copy of this repository, so the difference is only what lands in the context:
keelyard's own overhead on one side, filtered output and skipped re-reads on the other.

What this does NOT measure: whether a real model behaves differently with keelyard (more or fewer steps), output
tokens, or answer quality. Tokens are characters / 4, the estimate used everywhere in keelyard.

    python bench/claude_code.py                    # needs claude, keelyard and git on PATH
    python bench/claude_code.py --out bench/claude_code.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import http.server
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
BIG = "src/keelyard/hooks.py"


def bash(cmd: str) -> dict:
    return {"name": "Bash", "input": {"command": cmd, "description": "run"}}


def read(path: str) -> dict:
    return {"name": "Read", "input": {"file_path": path}}


EDIT = {"name": "Edit", "input": {"file_path": "src/keelyard/redact.py", "old_string": "from __future__ import annotations\n",
                                  "new_string": "from __future__ import annotations\n\n# touched by the bench\n"}}
TESTS = "tests/test_filters.py tests/test_saver.py tests/test_trust.py tests/test_codemap_usage_arena.py"
SCENARIOS = {
    # nothing to save here: shows the price of having keelyard on
    "quiet: read, edit, short test run": [
        read("src/keelyard/redact.py"), EDIT, bash(f"{PY} -m pytest -q tests/test_repeat_failure.py")],
    "typical: explore, edit, test twice": [
        bash("git log -n 20"), bash("grep -rn 'def ' src/keelyard/proof.py src/keelyard/hooks.py"), read(BIG),
        read("src/keelyard/redact.py"), EDIT, bash(f"{PY} -m pytest -v {TESTS}"), read(BIG), bash("git diff"),
        bash(f"{PY} -m pytest -v {TESTS}")],
    "noisy: linter and verbose tests": [
        bash("git log -n 40"), bash(f"{PY} -m ruff check --select ALL src/keelyard/hooks.py; true"),
        read("src/keelyard/redact.py"), EDIT, bash(f"{PY} -m pytest -v {TESTS}"),
        bash(f"{PY} -m ruff check --select ALL src/keelyard/hooks.py; true"), bash(f"{PY} -m pytest -v {TESTS}")],
}
SETUPS = {"without": None, "balanced": "balanced", "lean": "lean"}


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    out = []
    for c in content or []:
        if c.get("type") == "text":
            out.append(c["text"])
        elif c.get("type") == "tool_use":
            out.append(json.dumps(c["input"]))
        elif c.get("type") == "tool_result":
            out.append(text_of(c.get("content")))
    return "\n".join(out)


def size(body: dict) -> dict:
    """Tokens in one request. Tools Claude Code marks `defer_loading` are not in the model's context."""
    tools = [t for t in body.get("tools", []) if not t.get("defer_loading")]
    parts = {"system": text_of(body.get("system")), "tools": json.dumps(tools, separators=(",", ":")),
             "messages": "\n".join(text_of(m["content"]) for m in body.get("messages", []))}
    return {k: round(len(v) / 4) for k, v in parts.items()}


def serve(steps: list[dict], proj: Path, seen: list[dict]):
    class Model(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self._head("application/json")
            self.wfile.write(b'{"data":[]}')

        def _head(self, kind: str) -> None:
            self.send_response(200)
            self.send_header("content-type", kind)
            self.end_headers()

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
            if "count_tokens" in self.path:
                self._head("application/json")
                self.wfile.write(b'{"input_tokens":10}')
                return
            step = None
            if body.get("tools"):
                step = steps[len(seen)] if len(seen) < len(steps) else None
                seen.append(body)
            i = len(seen)
            self._head("text/event-stream")

            def ev(kind: str, data: dict) -> None:
                self.wfile.write(f"event: {kind}\ndata: {json.dumps({**data, 'type': kind})}\n\n".encode())

            ev("message_start", {"message": {"id": f"m{i}", "type": "message", "role": "assistant", "content": [],
                                             "model": body.get("model", "scripted"), "stop_reason": None,
                                             "usage": {"input_tokens": 1, "output_tokens": 1}}})
            if step:
                args = dict(step["input"])
                if "file_path" in args:
                    args["file_path"] = str(proj / args["file_path"])
                ev("content_block_start", {"index": 0, "content_block": {"type": "tool_use", "id": f"tu{i}",
                                                                          "name": step["name"], "input": {}}})
                ev("content_block_delta", {"index": 0, "delta": {"type": "input_json_delta", "partial_json": json.dumps(args)}})
            else:
                ev("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}})
                ev("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": "Finished."}})
            ev("content_block_stop", {"index": 0})
            ev("message_delta", {"delta": {"stop_reason": "tool_use" if step else "end_turn"}, "usage": {"output_tokens": 1}})
            ev("message_stop", {})

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def one(scenario: str, setup: str, dump: Path | None = None) -> dict:
    root = Path(tempfile.mkdtemp(prefix="keelyard-bench-"))
    proj, home, seen = root / "proj", root / "home", []
    srv = serve(SCENARIOS[scenario], proj, seen)
    try:
        (home / ".claude").mkdir(parents=True)
        (home / ".claude" / "settings.json").write_text('{"enableAllProjectMcpServers": true}\n')
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_"))}
        env.update(HOME=str(home), ANTHROPIC_API_KEY="unused-local-model", PYTHONDONTWRITEBYTECODE="1",
                   ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}",
                   ENABLE_TOOL_SEARCH="true")  # what Claude Code does by default against Anthropic's own API
        env.pop("XDG_DATA_HOME", None)
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ROOT), str(proj)], check=True, env=env)
        if SETUPS[setup]:
            subprocess.run(["keelyard", "init", "--agent", "claude", "--preset", SETUPS[setup]], cwd=proj, env=env,
                           check=True, capture_output=True)
        subprocess.run(["claude", "-p", "Tidy up redact.py and prove it", "--dangerously-skip-permissions"],
                       cwd=proj, env=env, capture_output=True, timeout=600)
    finally:
        srv.shutdown()
        if dump:
            dump.mkdir(parents=True, exist_ok=True)
            (dump / f"{scenario.split(':')[0]}-{setup}.json").write_text(json.dumps(seen, indent=1))
        shutil.rmtree(root, ignore_errors=True)
    sizes = [size(b) for b in seen]
    totals = [sum(s.values()) for s in sizes]
    # prompt caching: text already sent is read at 0.1x, new text is written at 1.25x of the input price
    cached = sum(1.25 * (t - p) + 0.1 * p for p, t in zip([0, *totals], totals, strict=False))
    return {"scenario": scenario, "setup": setup, "requests": len(totals), "first_request": totals[0],
            "final_context": totals[-1], "input_sum": sum(totals), "input_cache_weighted": round(cached), "first_parts": sizes[0]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    ap.add_argument("--dump", type=Path, help="keep every request here, to read what the model was sent")
    a = ap.parse_args()
    jobs = [(s, x) for s in SCENARIOS for x in SETUPS]
    with ThreadPoolExecutor(3) as ex:
        rows = list(ex.map(lambda j: one(*j, a.dump), jobs))
    ver = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    kv = subprocess.run(["keelyard", "--version"], capture_output=True, text=True).stdout.strip()
    print(f"{ver} · {kv} · tokens = characters / 4\n")
    print(f"{'scenario':38}{'setup':10}{'requests':>9}{'start':>9}{'end':>9}{'sum':>10}{'cached':>9}{'vs without':>12}")
    base = {r["scenario"]: r for r in rows if r["setup"] == "without"}
    for r in rows:
        r["change_pct"] = round(100 * (r["input_sum"] / base[r["scenario"]]["input_sum"] - 1), 1)
        r["change_cached_pct"] = round(100 * (r["input_cache_weighted"] / base[r["scenario"]]["input_cache_weighted"] - 1), 1)
        print(f"{r['scenario']:38}{r['setup']:10}{r['requests']:9}{r['first_request']:9,}{r['final_context']:9,}"
              f"{r['input_sum']:10,}{r['input_cache_weighted']:9,}{r['change_pct']:+7.1f}%{r['change_cached_pct']:+7.1f}%")
    if a.out:
        a.out.write_text(json.dumps({"date": dt.date.today().isoformat(), "claude": ver, "keelyard": kv,
                                     "machine": platform.platform(), "rows": rows}, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
