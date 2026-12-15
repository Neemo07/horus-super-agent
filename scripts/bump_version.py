#!/usr/bin/env python3
"""bump_version: single-source version handling for Horus.

The repo-root VERSION file is the source of truth. This script:
  --check          verify VERSION == install_harness.py fallback/docstring
                   == .opencode/agents/horus.md == newest CHANGELOG release
                   heading; exit 1 on drift.
  --new-version X  apply a bump: VERSION file, install_harness.py fallback
                   constant + docstring, horus.md version strings, and a
                   fresh dated CHANGELOG heading
                   under [Unreleased]. Does NOT commit or tag — the
                   maintainer still cuts the release.

Usage:
  python scripts/bump_version.py --check
  python scripts/bump_version.py --new-version 0.12.0
Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


def read_version(root: Path = ROOT) -> str:
    return (root / "VERSION").read_text(encoding="utf-8").strip().splitlines()[0].strip()


def _harness_text(root: Path) -> str:
    return (root / "scripts" / "install_harness.py").read_text(encoding="utf-8")


def check_consistency(root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    try:
        version = read_version(root)
    except (OSError, IndexError) as exc:
        return [f"cannot read VERSION: {exc}"]
    if not SEMVER_RE.match(version):
        problems.append(f"VERSION {version!r} is not X.Y.Z semver")

    harness = _harness_text(root)
    m = re.search(r'return "(\d+\.\d+\.\d+)"  # fallback', harness)
    if not m:
        problems.append("install_harness.py: fallback version line not found")
    elif m.group(1) != version:
        problems.append(f"install_harness.py fallback is {m.group(1)}, VERSION says {version}")

    m = re.search(r"Horus Super Agent v(\d+\.\d+\.\d+)\.", harness)
    if m and m.group(1) != version:
        problems.append(f"install_harness.py docstring says v{m.group(1)}, VERSION says {version}")

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", changelog, flags=re.M)
    if not headings:
        problems.append("CHANGELOG.md: no release heading found")
    elif headings[0] != version:
        problems.append(f"CHANGELOG newest release is {headings[0]}, VERSION says {version} "
                        "(expected before release cut: newest heading may lag — bump before tagging)")

    agent_path = root / ".opencode" / "agents" / "horus.md"
    if agent_path.exists():
        agent = agent_path.read_text(encoding="utf-8")
        if f"v{version}" not in agent:
            problems.append(f".opencode/agents/horus.md never names v{version}")
        stale = sorted({v for v in re.findall(r"\bv(\d+\.\d+\.\d+)\b", agent) if v != version})
        for v in stale:
            problems.append(f".opencode/agents/horus.md still names v{v}, VERSION says {version}")
    return problems


def apply_bump(root: Path, new_version: str) -> None:
    if not SEMVER_RE.match(new_version):
        raise ValueError(f"not a X.Y.Z version: {new_version!r}")
    old = read_version(root)
    (root / "VERSION").write_text(new_version + "\n", encoding="utf-8")

    harness_path = root / "scripts" / "install_harness.py"
    harness = harness_path.read_text(encoding="utf-8")
    harness = re.sub(r'return "\d+\.\d+\.\d+"  # fallback',
                     f'return "{new_version}"  # fallback', harness, count=1)
    harness = harness.replace(f"Horus Super Agent v{old}.", f"Horus Super Agent v{new_version}.", 1)
    harness_path.write_text(harness, encoding="utf-8")

    agent_path = root / ".opencode" / "agents" / "horus.md"
    if agent_path.exists():
        agent = agent_path.read_text(encoding="utf-8")
        agent = re.sub(rf"\bv{re.escape(old)}\b", f"v{new_version}", agent)
        agent_path.write_text(agent, encoding="utf-8")

    changelog_path = root / "CHANGELOG.md"
    changelog = changelog_path.read_text(encoding="utf-8")
    today = datetime.date.today().isoformat()
    if "## [Unreleased]" in changelog:
        changelog = changelog.replace(
            "## [Unreleased]",
            f"## [Unreleased]\n\n## [{new_version}] - {today}",
            1,
        )
    else:
        changelog = f"## [{old}]\n\n## [{new_version}] - {today}\n\n" + changelog
    changelog_path.write_text(changelog, encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Version single-source-of-truth helper.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Verify VERSION consistency")
    group.add_argument("--new-version", default=None, help="Apply a bump to X.Y.Z")
    args = parser.parse_args(argv)

    if args.check:
        problems = check_consistency()
        if problems:
            for p in problems:
                print(f"DRIFT: {p}", file=sys.stderr)
            return 1
        print(f"version check: VERSION={read_version()} consistent across files")
        return 0

    apply_bump(ROOT, args.new_version)
    print(f"bumped VERSION -> {args.new_version} "
          "(install_harness.py fallback/docstring + CHANGELOG heading updated; review and commit, then tag)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
