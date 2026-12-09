#!/usr/bin/env python3
"""gen_skills_index: drift guard between README claims and the skills tree.

Computes ground truth from .opencode/skills/*/SKILL.md frontmatter
(count, total description chars) and verifies the numbers stated in
README.md (heading "The N Skills", the "`X` chars total" claim, and the
skills badge). Run in CI so counts cannot silently rot as skills change.

Usage:
  python scripts/gen_skills_index.py           # print computed stats
  python scripts/gen_skills_index.py --check   # exit 1 on README drift

Standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".opencode" / "skills"
README = ROOT / "README.md"


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    block = text.split("---\n", 2)[1]
    fields: dict[str, str] = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def skill_stats() -> tuple[int, int, list[str]]:
    names: list[str] = []
    total_chars = 0
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        names.append(fm.get("name", skill_md.parent.name))
        total_chars += len(fm.get("description", ""))
    return len(names), total_chars, names


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Skills catalog drift guard.")
    parser.add_argument("--check", action="store_true", help="Verify README claims against the tree")
    args = parser.parse_args(argv)

    count, total_chars, _names = skill_stats()
    print(f"skills: {count} | total description chars: {total_chars:,}")

    if not args.check:
        return 0

    readme = README.read_text(encoding="utf-8")
    problems: list[str] = []

    m = re.search(r"## The (\d+) Skills", readme)
    if not m:
        problems.append("README: '## The N Skills' heading not found")
    elif int(m.group(1)) != count:
        problems.append(f"README heading claims {m.group(1)} skills, tree has {count}")

    m = re.search(r"`([\d,]+)` chars total", readme)
    if not m:
        problems.append("README: description-char total claim not found")
    elif int(m.group(1).replace(",", "")) != total_chars:
        problems.append(
            f"README claims {m.group(1)} description chars, computed {total_chars:,}")

    m = re.search(r"badge/skills-(\d+)", readme)
    if m and int(m.group(1)) != count:
        problems.append(f"README skills badge says {m.group(1)}, tree has {count}")

    if problems:
        for p in problems:
            print(f"DRIFT: {p}", file=sys.stderr)
        return 1
    print("skills index check: README claims match the tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
