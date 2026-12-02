"""Vendor third-party agent skills into keelyard's opt-in pack, compressed losslessly.

Usage: python scripts/vendor_skills.py SRC_DIR
SRC_DIR holds clones named <owner>_<repo> at the SHAs recorded below (the script checks them).
Only permissively licensed repos with a license file are copied. Markdown goes through
keelyard.pack.compress (layout only, word-for-word lossless, verified here); every other file is copied
byte for byte. Writes src/keelyard/pack/{skills,licenses,bundled.json} and third_party/skills/{NOTICE,REPORT,QUALITY}.md.
Needs tiktoken for the token report.
"""

from __future__ import annotations

import difflib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from keelyard.pack.compress import compress_markdown, lossless  # noqa: E402

PACKS = {
    "agent-skills": ("addyosmani/agent-skills", "e997ac5b9a74eab332d5e9793bb38a38c8cfdd74", "MIT", "LICENSE", "skills", None, ()),
    "superpowers": ("obra/superpowers", "22f0b463e7a5e579904dd6211a520321035526f7", "MIT", "LICENSE", "skills", None, ("diagnosing-superpowers",)),
    "context7": ("upstash/context7", "e8d84b8ebcc82866703f7ea86a61c7261dbc07d4", "MIT", "LICENSE", "skills", None, ()),
    "nextjs": ("vercel/next.js", "91488f9db32a19b02e6756a4bcdb34fa487ef52f", "MIT", "license.md", "skills", None, ()),
    "chrome-devtools": ("ChromeDevTools/chrome-devtools-mcp", "597b029dc9f1c1bbb48b71dc3d8abf25efec6f8c", "Apache-2.0", "LICENSE", "skills", None, ()),
    "gemini": ("google-gemini/gemini-skills", "c4d0c62c1240e08a90546186bf320600ab6a039a", "Apache-2.0", "LICENSE", "skills", None, ()),
    "agents-cli": ("google/agents-cli", "ea7a3c9003d11514c5ba5a46a7ceaffb333e5b76", "Apache-2.0", "LICENSE", "skills", None, ()),
    "qmd": ("tobi/qmd", "8be0c42395c02ff73bce6d6c2e67d7905b0a771c", "MIT", "LICENSE", "skills", ("qmd",), ()),
    "exa": ("exa-labs/exa-mcp-server", "81d687e7669b3769007ad46b4fd6839f7c2b6414", "MIT", "LICENSE", "skills", None, ()),
    "playwright": ("microsoft/playwright-cli", "dc5f4d5616ab5a28ded12fd7101a4d49bd59a820", "Apache-2.0", "LICENSE", "skills", ("playwright-cli",), ()),
}
SKIP_SUFFIX = {".zip", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".mp4", ".woff", ".woff2"}
QUALITY_SAMPLES = [("superpowers", "systematic-debugging"), ("agent-skills", "code-review-and-quality"), ("chrome-devtools", "a11y-debugging")]


def main(src: Path) -> int:
    import tiktoken

    enc = tiktoken.get_encoding("o200k_base")
    tok = lambda s: len(enc.encode(s, disallowed_special=()))  # noqa: E731
    out = ROOT / "src/keelyard/pack/skills"
    lic_dir = ROOT / "src/keelyard/pack/licenses"
    for d in (out, lic_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    manifest: dict[str, dict] = {}
    rows, notices, quality, seen = [], [], [], {}
    total = [0, 0, 0]
    for pack, (repo, sha, lic, lic_file, base, only, skip) in PACKS.items():
        clone = src / repo.replace("/", "_")
        head = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if head != sha:
            print(f"{repo}: clone is at {head or '?'}, manifest pins {sha}", file=sys.stderr)
            return 1
        shutil.copyfile(clone / lic_file, lic_dir / f"{pack}.txt")
        skills = sorted(p.name for p in (clone / base).iterdir() if (p / "SKILL.md").is_file())
        skills = [s for s in skills if (only is None or s in only) and s not in skip]
        entry: dict = {"repo": repo, "sha": sha, "license": lic, "skills": {}}
        p_before = p_after = p_desc = 0
        for name in skills:
            if name in seen:
                print(f"skill name clash: {name} in {seen[name]} and {pack}", file=sys.stderr)
            seen.setdefault(name, pack)
            sdir, ddir = clone / base / name, out / pack / name
            files, skipped = [], []
            for f in sorted(sdir.rglob("*")):
                if not f.is_file():
                    continue
                rel = f.relative_to(sdir)
                if f.suffix.lower() in SKIP_SUFFIX:
                    skipped.append(str(rel))
                    continue
                dst = ddir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                if f.suffix.lower() == ".md":
                    orig = f.read_text(encoding="utf-8")
                    comp = compress_markdown(orig)
                    if not lossless(orig, comp):
                        print(f"not lossless: {f}", file=sys.stderr)
                        return 1
                    dst.write_text(comp, encoding="utf-8", newline="\n")
                    p_before += tok(orig)
                    p_after += tok(comp)
                    if rel.as_posix() == "SKILL.md":
                        front = comp.split("\n---", 1)[0]
                        p_desc += tok(front)
                    if (pack, name) in QUALITY_SAMPLES and rel.as_posix() == "SKILL.md":
                        diff = list(difflib.unified_diff(orig.splitlines(), comp.splitlines(), "upstream", "keelyard", n=0, lineterm=""))
                        quality.append((pack, name, tok(orig), tok(comp), diff[:60], len(diff)))
                else:
                    shutil.copy2(f, dst)
                files.append(rel.as_posix())
            (ddir / "NOTICE.keelyard").write_text(
                f"From https://github.com/{repo}/tree/{sha}/{base}/{name}\n"
                f"License: {lic} (copy installed as LICENSE.txt next to this file).\n"
                "Modified by keelyard: Markdown layout only (trailing spaces, blank lines, rules, table padding,\n"
                "editor directives). Every word is kept in order; other files are unchanged.\n",
                encoding="utf-8",
            )
            entry["skills"][name] = {"files": files, "skipped": skipped}
        manifest[pack] = entry
        pct = 100 * (1 - p_after / p_before) if p_before else 0.0
        rows.append(f"| {pack} | {repo} | {lic} | {len(skills)} | {p_before} | {p_after} | {pct:.1f}% | {p_desc} |")
        notices.append(f"- **{pack}**: https://github.com/{repo} @ `{sha[:12]}`, {lic}. License text: `src/keelyard/pack/licenses/{pack}.txt`. Skills: {', '.join(skills)}.")
        total[0] += p_before
        total[1] += p_after
        total[2] += p_desc
    (ROOT / "src/keelyard/pack/bundled.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tp = ROOT / "third_party/skills"
    tp.mkdir(parents=True, exist_ok=True)
    (tp / "NOTICE.md").write_text(
        "# Third-party skills bundled in keelyard\n\n"
        "keelyard ships these skills for opt-in install (`keelyard add <pack>`). Nothing is installed by default.\n"
        "Markdown files were re-laid-out by `keelyard.pack.compress` (layout only, every word kept in order);\n"
        "all other files are byte-for-byte copies. Each installed skill gets `LICENSE.txt` and `NOTICE.keelyard`.\n\n"
        + "\n".join(notices) + "\n\nGenerated by `scripts/vendor_skills.py`.\n",
        encoding="utf-8",
    )
    pct = 100 * (1 - total[1] / total[0])
    (tp / "REPORT.md").write_text(
        "# Skill compression report\n\nTokens: tiktoken `o200k_base`, all Markdown files in each bundled skill.\n"
        "`startup` = frontmatter tokens of every SKILL.md: the only part an agent loads before a skill is used.\n\n"
        "| pack | upstream | license | skills | before | after | saved | startup |\n|-|-|-|-|-|-|-|-|\n"
        + "\n".join(rows)
        + f"\n| **total** | | | | {total[0]} | {total[1]} | {pct:.1f}% | {total[2]} |\n\n"
        "Compression is lossless by construction and by check (`tests/test_pack.py`), so it only removes layout.\n"
        "The big saving is loading: until a skill is used, an agent reads only its name and description.\n",
        encoding="utf-8",
    )
    q = ["# Quality check: upstream vs keelyard\n", "Every changed line in three SKILL.md files (first 60 diff lines each). Only layout differs.\n"]
    for pack, name, b, a, diff, n in quality:
        q.append(f"\n## {pack}/{name}: {b} -> {a} tokens, {n} diff lines\n\n```diff\n" + "\n".join(diff) + "\n```\n")
    (tp / "QUALITY.md").write_text("".join(q), encoding="utf-8")
    print(f"{total[0]} -> {total[1]} tokens ({pct:.1f}% saved), startup {total[2]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
