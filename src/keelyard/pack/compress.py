"""Lossless markdown compression for agent skills.

Only layout is removed: trailing spaces, repeated blank lines, horizontal rules, table padding and alignment
rows, runs of spaces inside prose, and editor directives such as ``<!-- prettier-ignore -->``. Every word,
number, code block, link and emphasis marker is kept, in order. ``words(original) == words(compressed)``
after dropping the same editor directives is the guarantee tests check.
"""

from __future__ import annotations

import re

_FENCE = re.compile(r"^\s*(```|~~~)")
_HR = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
_LIST = re.compile(r"^\s*([-*+]|\d+[.)])\s")
_DIRECTIVE = re.compile(r"<!--\s*(prettier-ignore(-start|-end)?|markdownlint-[a-z-]+[^>]*|toc|/toc|vale [^>]*)\s*-->", re.I)
_TABLE_SEP = re.compile(r"^\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?$")
_WORD = re.compile(r"[^\W_]+", re.UNICODE)


def strip_directives(text: str) -> str:
    return _DIRECTIVE.sub("", text)


def _table_row(line: str) -> str:
    s = line.strip()
    if _TABLE_SEP.match(s):
        n = s.strip("|").count("|") + 1
        return "|" + "|".join(["-"] * n) + "|"
    # split on unescaped pipes outside inline code
    cells, cur, code = [], [], False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "`":
            code = not code
        if ch == "\\" and i + 1 < len(s):
            cur.append(s[i:i + 2])
            i += 2
            continue
        if ch == "|" and not code:
            cells.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    cells.append("".join(cur))
    return "|".join(re.sub(r" {2,}", " ", c.strip()) for c in cells)


def _split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n") or text.startswith("---\r\n"):
        m = re.match(r"\A---\r?\n.*?\r?\n---\r?\n", text, re.S)
        if m:
            return m.group(0), text[m.end():]
    return "", text


def compress_markdown(text: str) -> str:
    text = text.replace("\r\n", "\n")
    front, body = _split_frontmatter(text)
    body = strip_directives(body)
    out: list[str] = []
    fence: str | None = None
    for raw in body.split("\n"):
        line = raw.rstrip()
        m = _FENCE.match(line)
        if fence is not None:
            out.append(line)
            if m and m.group(1) == fence:
                fence = None
            continue
        if m:
            fence = m.group(1)
            out.append(line)
            continue
        if _HR.match(line):
            continue
        if line.lstrip().startswith("|"):
            line = _table_row(line)
        elif line.strip():
            indent = len(line) - len(line.lstrip(" "))
            line = " " * indent + re.sub(r"(?<=\S) {2,}(?=\S)", " ", line.lstrip(" "))
        out.append(line)
    # blank-line policy: at most one; none right after a heading or between list items / table rows
    res: list[str] = []
    in_fence = False
    for i, line in enumerate(out):
        if _FENCE.match(line):
            in_fence = not in_fence
        if line == "" and not in_fence:
            prev = res[-1] if res else ""
            nxt = next((x for x in out[i + 1:] if x != ""), "")
            if not res or prev == "" or prev.lstrip().startswith("#"):
                continue
            if _LIST.match(prev) and (_LIST.match(nxt) or nxt.startswith("  ")):
                continue
        res.append(line)
    while res and res[-1] == "":
        res.pop()
    return front + "\n".join(res) + "\n"


def words(text: str) -> list[str]:
    _, body = _split_frontmatter(text.replace("\r\n", "\n"))
    return _WORD.findall(strip_directives(body))


def lossless(original: str, compressed: str) -> bool:
    """True when every word of the original body survives, in order, and the frontmatter is unchanged."""
    fo, _ = _split_frontmatter(original.replace("\r\n", "\n"))
    fc, _ = _split_frontmatter(compressed.replace("\r\n", "\n"))
    return fo == fc and words(original) == words(compressed)
