#!/usr/bin/env python3
"""Zero-dependency mechanical AI-slop prose linter for Horus Super Agent."""
from __future__ import annotations

import argparse
import json
import locale
import re
import sys
from pathlib import Path

BANNED_WORDS = [
    "delve", "delves", "delving", "tapestry", "testament", "landscape", "realm",
    "nuanced", "pivotal", "paramount", "multifaceted", "holistic", "synergy",
    "leverage", "leveraging", "utilize", "utilizing", "facilitate", "spearhead",
    "foster", "garner", "underscore", "elevate", "embark", "unlock", "unleash",
    "harness", "revolutionize", "transformative", "game-changer", "game-changing",
    "cutting-edge", "groundbreaking", "seamless", "seamlessly", "robust",
    "comprehensive", "vibrant", "meticulous", "intricate", "beacon", "myriad",
    "plethora", "bustling", "ever-evolving", "fast-paced", "unparalleled",
    "unrivaled", "bespoke", "paradigm", "cornerstone", "catalyst", "supercharge",
    "reimagine", "demystify",
]

BANNED_PHRASES = [
    "in today's fast-paced", "in today's digital age", "in the ever-evolving",
    "in a world where", "it's worth noting", "it is worth noting",
    "it is important to note", "at the end of the day", "in conclusion",
    "to summarize", "let's dive in", "dive deep into", "without further ado",
    "stands as a testament", "plays a pivotal role", "plays a crucial role",
    "pave the way", "bridge the gap", "double-edged sword", "a rich tapestry",
    "shed light on", "look no further", "rest assured", "that being said",
    "having said that", "with that in mind", "needless to say",
    "it goes without saying", "i hope this email finds you well",
    "please don't hesitate to reach out", "excited to announce",
    "thrilled to share", "humbled and honored", "moreover,", "furthermore,",
    "additionally,",
    # Arabic AI clichés
    "في عالمنا المتسارع", "في عصرنا الرقمي", "لا يقتصر الأمر على",
    "يلعب دوراً محورياً", "يلعب دورا محوريا", "في الختام", "مما لا شك فيه",
    "علاوة على ذلك", "فضلاً عن ذلك", "تجربة سلسة", "حلول مبتكرة", "نقلة نوعية",
]

PASSIVE_PATTERNS = [
    re.compile(r"\b(?:is|are|was|were)\s+being\s+\w+ed\b", re.I),
    re.compile(r"\b(?:was|were|is|are)\s+(?:found|considered|seen|believed)\s+to\s+be\b", re.I),
]


def split_sentences(text: str) -> list[str]:
    clean = re.sub(r"```.*?```", " ", text, flags=re.S)
    clean = re.sub(r"\s+", " ", clean).strip()
    if not clean:
        return []
    parts = re.split(r"(?<=[.!?])\s+", clean)
    return [p.strip() for p in parts if len(re.findall(r"\w+", p)) >= 2]


def analyze(text: str, mode: str = "prose") -> dict:
    findings: list[dict] = []
    words = re.findall(r"\b[\w']+\b", text)
    word_count = len(words)

    lines = text.splitlines()
    for idx, line in enumerate(lines, 1):
        low = line.lower()
        for w in BANNED_WORDS:
            if re.search(rf"\b{re.escape(w)}\b", low):
                findings.append({"rule": "banned-word", "line": idx, "detail": w})
        for ph in BANNED_PHRASES:
            if ph in low:
                findings.append({"rule": "banned-phrase", "line": idx, "detail": ph})
        for pat in PASSIVE_PATTERNS:
            m = pat.search(line)
            if m:
                findings.append({"rule": "passive-voice", "line": idx, "detail": m.group(0)})

    # Punctuation budgets
    em_dashes = text.count("—") + len(re.findall(r"(?<!-)\s--\s(?!-)", text))
    em_limit = max(1, word_count // 500) if word_count else 1
    if em_dashes > em_limit:
        findings.append({"rule": "em-dash-budget", "line": 0, "detail": f"{em_dashes} em dashes (max {em_limit} for {word_count} words)"})

    excl = text.count("!")
    excl_limit = max(1, word_count // 1000) if word_count else 1
    if excl > excl_limit:
        findings.append({"rule": "exclamation-budget", "line": 0, "detail": f"{excl} exclamation marks (max {excl_limit} for {word_count} words)"})

    ellipses = text.count("…") + len(re.findall(r"\.\.\.", text))
    if ellipses > 1:
        findings.append({"rule": "ellipsis-budget", "line": 0, "detail": f"{ellipses} ellipses (max 1)"})

    # Sentence rhythm & parataxis
    sents = split_sentences(text)
    lens = [len(re.findall(r"\b[\w']+\b", s)) for s in sents]
    for i in range(len(lens) - 2):
        window = lens[i : i + 3]
        if max(window) - min(window) <= 2 and min(window) >= 6:
            findings.append({"rule": "uniform-sentence-length", "line": 0, "detail": f"3 consecutive sentences near {window} words"})
            break
    for i in range(len(lens) - 2):
        window = lens[i : i + 3]
        if max(window) <= 8:
            findings.append({"rule": "parataxis", "line": 0, "detail": f"3 consecutive short sentences ({window} words)"})
            break

    # Mode-specific formatting checks
    if mode in ("email", "plain"):
        if re.search(r"(^|\n)#{1,6}\s+", text) or re.search(r"\*\*[^*\n]+\*\*", text):
            findings.append({"rule": "markdown-in-plain-text", "line": 0, "detail": "Markdown headers/bold found in plain-text/email mode"})
    if mode == "social":
        if re.search(r"(^|\n)#{1,6}\s+", text):
            findings.append({"rule": "markdown-header-in-social", "line": 0, "detail": "Markdown header found in social mode"})
        if re.search(r"(?m)^\s*(?:🧵|Thread:)", text):
            findings.append({"rule": "thread-opener", "line": 0, "detail": "Avoid Thread:/🧵 opener"})
        hashtags = re.findall(r"(?<!\w)#[A-Za-z0-9_]+", text)
        if len(hashtags) > 2:
            findings.append({"rule": "hashtag-stack", "line": 0, "detail": f"{len(hashtags)} hashtags (max 2)"})

    return {"word_count": word_count, "mode": mode, "ok": len(findings) == 0, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mechanical AI-slop prose linter (zero dependencies).")
    ap.add_argument("file", nargs="?", help="Path to draft file (reads stdin if omitted)")
    ap.add_argument("--mode", choices=["prose", "email", "plain", "social", "docs"], default="prose")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    # Drafts are UTF-8, but stdin/stdout use the console code page (cp1252 on
    # Windows) when piped from another program. Try UTF-8 first and fall back to
    # the locale codec so neither path mangles the punctuation being checked.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        buffer = getattr(sys.stdin, "buffer", None)
        if buffer is None:
            text = sys.stdin.read()
        else:
            raw = buffer.read()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode(locale.getpreferredencoding(False), errors="replace")
    res = analyze(text, mode=args.mode)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res["ok"]:
            print(f"SLOP CHECK PASSED ({res['word_count']} words, mode={res['mode']})")
        else:
            print(f"SLOP CHECK FAILED ({len(res['findings'])} issue(s), {res['word_count']} words, mode={res['mode']}):")
            for f in res["findings"]:
                loc = f"L{f['line']} " if f["line"] else ""
                print(f"  - [{f['rule']}] {loc}{f['detail']}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
