#!/usr/bin/env python3
"""Zero-dependency mechanical AI code-slop scanner for Horus Super Agent (Windows UTF-8 safe)."""
from __future__ import annotations

import argparse
import json
import locale
import re
import subprocess
import sys
from pathlib import Path

SLOP_COMMENT_PATTERNS = [
    re.compile(r"^\s*(?://|#)\s*(?:increment|decrement)\s+(?:the\s+)?\w+", re.I),
    re.compile(r"^\s*(?://|#)\s*(?:return|returns)\s+(?:the\s+)?(?:result|value|output|response|data)\b", re.I),
    re.compile(r"^\s*(?://|#)\s*(?:loop|iterate)\s+(?:through|over)\s+(?:all\s+|each\s+|the\s+)?\w+", re.I),
    re.compile(r"^\s*(?://|#)\s*(?:check|verify)\s+if\s+(?:the\s+)?\w+\s+is\s+(?:null|nil|none|empty|valid)\b", re.I),
    re.compile(r"^\s*(?://|#)\s*(?:initialize|define|declare|create|set)\s+(?:the\s+)?(?:variable|variables|result|list|array|map|dict|counter)\b", re.I),
    re.compile(r"^\s*(?://|#)\s*(?:helper|utility)\s+function\s+to\b", re.I),
]

SWALLOWED_ERROR_PATTERNS = [
    re.compile(r"catch\s*(?:\([^)]*\))?\s*\{\s*\}"),
    re.compile(r"^\s*except(?:\s+\w+(?:\s+as\s+\w+)?)?:\s*pass\s*$"),
]

STUB_OR_LEFTOVER_PATTERNS = [
    ("todo-stub", re.compile(r"(?://|#)\s*(?:TODO|FIXME|XXX)\b")),
    ("debug-print", re.compile(r"\b(?:console\.log|print)\s*\(\s*['\"]\[?DEBUG\b", re.I)),
]


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _decode_bytes(raw: bytes) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode(locale.getpreferredencoding(False), errors="replace")


def scan_lines(lines: list[tuple[str, int, str]]) -> list[dict]:
    findings: list[dict] = []
    for path, lineno, line in lines:
        for pat in SLOP_COMMENT_PATTERNS:
            if pat.search(line):
                findings.append({"rule": "syntax-restating-comment", "file": path, "line": lineno, "detail": line.strip()[:100]})
                break
        for pat in SWALLOWED_ERROR_PATTERNS:
            if pat.search(line):
                findings.append({"rule": "swallowed-error", "file": path, "line": lineno, "detail": line.strip()[:100]})
                break
        for rule, pat in STUB_OR_LEFTOVER_PATTERNS:
            if pat.search(line):
                findings.append({"rule": rule, "file": path, "line": lineno, "detail": line.strip()[:100]})
    return findings


def lines_from_diff(staged: bool = False) -> list[tuple[str, int, str]]:
    cmd = ["git", "diff", "--unified=0"] + (["--cached"] if staged else [])
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(_decode_bytes(r.stderr).strip() or "git diff failed")
    text = _decode_bytes(r.stdout)
    out: list[tuple[str, int, str]] = []
    cur_file = "<diff>"
    cur_line = 0
    for ln in text.splitlines():
        if ln.startswith("+++ b/"):
            cur_file = ln[6:]
        elif ln.startswith("@@ "):
            m = re.search(r"\+(\d+)", ln)
            cur_line = int(m.group(1)) if m else 0
        elif ln.startswith("+") and not ln.startswith("+++"):
            out.append((cur_file, cur_line, ln[1:]))
            cur_line += 1
    return out


def lines_from_files(paths: list[str]) -> list[tuple[str, int, str]]:
    out: list[tuple[str, int, str]] = []
    for p_str in paths:
        p = Path(p_str)
        text = _decode_bytes(p.read_bytes())
        for idx, ln in enumerate(text.splitlines(), 1):
            out.append((p_str, idx, ln))
    return out


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    ap = argparse.ArgumentParser(description="Mechanical AI code-slop scanner (zero dependencies).")
    ap.add_argument("files", nargs="*", help="Source files to scan (or use --diff / --staged / stdin)")
    ap.add_argument("--diff", action="store_true", help="Scan added lines in unstaged git diff")
    ap.add_argument("--staged", action="store_true", help="Scan added lines in staged git diff")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    if args.diff or args.staged:
        lines = lines_from_diff(staged=args.staged)
    elif args.files:
        lines = lines_from_files(args.files)
    else:
        raw = sys.stdin.buffer.read()
        lines = [("<stdin>", idx, ln) for idx, ln in enumerate(_decode_bytes(raw).splitlines(), 1)]

    findings = scan_lines(lines)
    res = {"checked_lines": len(lines), "ok": len(findings) == 0, "findings": findings}
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif res["ok"]:
        print(f"CODE SLOP CHECK PASSED ({len(lines)} lines scanned)")
    else:
        print(f"CODE SLOP CHECK FAILED ({len(findings)} issue(s) across {len(lines)} lines):")
        for f in findings:
            print(f"  - [{f['rule']}] {f['file']}:{f['line']} {f['detail']}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
