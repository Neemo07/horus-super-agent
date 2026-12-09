#!/usr/bin/env python3
"""doctor: actionable diagnostics for a Horus installation (project or global).

Checks Python/Node/git, detects harness layouts (OpenCode V1/V2 project and
global, Antigravity, DSH), sanity-checks horus-manifest.json (profile, core
skills, installed files), verifies context-mode entry points, and probes
optional companion tools. Every finding is PASS/WARN/FAIL with an exact fix.

Usage:
  python scripts/doctor.py [--root DIR] [--home DIR] [--json]
Exit codes: 0 = no FAIL, 1 = at least one FAIL, 2 = bad arguments.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

KNOWN_PROFILES = {"full", "minimal", "web", "systems"}
PROFILE_CORE_SKILLS = [
    "planning-with-evidence", "subagent-driven-dev", "brainstorming",
    "anti-hallucination-harness", "autonomous-critical-thinking",
    "writing-skills", "systematic-debugging", "test-driven-development",
    "finishing-a-development-branch", "using-git-worktrees",
    "horus-context-mode", "horus-memory",
]


@dataclass
class Finding:
    level: str  # PASS | WARN | FAIL
    check: str
    detail: str
    fix: str = ""


def version_tuple(text: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", text)
    return tuple(int(p) for p in parts[:3]) or (0,)


def probe_version(cmd: list[str]) -> str | None:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def check_python(findings: list[Finding]) -> None:
    v = sys.version_info
    rendered = f"{v.major}.{v.minor}.{v.micro}"
    if v >= (3, 10):
        findings.append(Finding("PASS", "python", f"Python {rendered} (CI-tested range 3.10–3.15)"))
    elif v >= (3, 8):
        findings.append(Finding("WARN", "python",
                                f"Python {rendered} is below the CI-tested range (3.10–3.15)",
                                "Upgrade to Python 3.10+ for the tested configuration."))
    else:
        findings.append(Finding("FAIL", "python", f"Python {rendered} is too old",
                                "Install Python 3.10+ and re-run."))


def check_node(findings: list[Finding]) -> None:
    raw = probe_version(["node", "--version"]) if shutil.which("node") else None
    if raw is None:
        findings.append(Finding("WARN", "node",
                                "Node.js not found — only needed for horus-context-mode MCP/dashboard",
                                "Install Node.js 22.5+ from https://nodejs.org if you use context-mode."))
        return
    if version_tuple(raw) >= (22, 5, 0):
        findings.append(Finding("PASS", "node", f"Node.js {raw} (>= 22.5 for node:sqlite)"))
    else:
        findings.append(Finding("FAIL", "node", f"Node.js {raw} < 22.5 — context-mode node:sqlite will not load",
                                "Upgrade Node.js to 22.5+ (see engines in .opencode/context-mode/package.json)."))


def check_tool(findings: list[Finding], name: str, binary: str, required: bool, fix: str) -> None:
    path = shutil.which(binary)
    if path:
        findings.append(Finding("PASS", name, f"found at {path}"))
    else:
        level = "FAIL" if required else "WARN"
        findings.append(Finding(level, name, f"{binary} not on PATH (optional)" if not required
                                else f"{binary} not on PATH", fix))


def detect_layouts(root: Path, home: Path) -> list[dict]:
    dsh_home = Path(os.environ.get("DSH_HOME") or (home / ".dsh"))
    candidates = [
        {"harness": "opencode", "mode": "project", "base": root / ".opencode",
         "skills": root / ".opencode" / "skills", "ctx": root / ".opencode" / "context-mode" / "server.js",
         "marker": root / "opencode.jsonc"},
        {"harness": "opencode", "mode": "global", "base": home / ".config" / "opencode",
         "skills": home / ".config" / "opencode" / "skills",
         "ctx": home / ".config" / "opencode" / "context-mode" / "server.js",
         "marker": home / ".config" / "opencode" / "agents"},
        {"harness": "antigravity", "mode": "project", "base": root / ".agents",
         "skills": root / ".agents" / "skills", "ctx": root / ".agents" / "context-mode" / "server.js",
         "marker": root / ".agents" / "skills"},
        {"harness": "antigravity", "mode": "global", "base": home / ".gemini" / "config",
         "skills": home / ".gemini" / "config" / "skills",
         "ctx": home / ".gemini" / "config" / "context-mode" / "server.js",
         "marker": home / ".gemini" / "config" / "skills"},
        {"harness": "dsh", "mode": "project", "base": root / ".dsh",
         "skills": root / "skills", "ctx": root / ".dsh" / "context-mode" / "server.js",
         "marker": root / ".dsh"},
        {"harness": "dsh", "mode": "global", "base": dsh_home / "horus",
         "skills": dsh_home / "skills", "ctx": dsh_home / "horus" / "context-mode" / "server.js",
         "marker": dsh_home / "skills"},
    ]
    return [c for c in candidates if c["marker"].exists() or c["skills"].is_dir()]


def check_layout(findings: list[Finding], layout: dict, repo_root: Path) -> None:
    label = f"{layout['harness']}/{layout['mode']}"
    base: Path = layout["base"]
    manifest_path = base / "horus-manifest.json"
    profile = "full"
    if manifest_path.is_file():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            findings.append(Finding("FAIL", f"manifest[{label}]", f"unparseable horus-manifest.json: {exc}",
                                    "Re-run the installer to regenerate the manifest."))
            data = {}
        if isinstance(data, dict):
            profile = str(data.get("profile", "full"))
            if profile not in KNOWN_PROFILES:
                findings.append(Finding("FAIL", f"manifest-profile[{label}]", f"unknown profile {profile!r}",
                                        f"Reinstall with --profile one of {sorted(KNOWN_PROFILES)}."))
            version = data.get("version", "?")
            findings.append(Finding("PASS", f"manifest[{label}]",
                                    f"profile={profile} version={version} skills={len(data.get('skills', []))}"))
            if profile != "full":
                installed = set(data.get("skills", []))
                missing_core = [s for s in PROFILE_CORE_SKILLS if s not in installed]
                if missing_core:
                    findings.append(Finding("FAIL", f"profile-core[{label}]",
                                            f"profile {profile!r} manifest lacks core skills: {missing_core}",
                                            "Reinstall (installers keep backups of anything replaced)."))
                present_on_disk = {p.name for p in layout["skills"].iterdir() if p.is_dir()} \
                    if layout["skills"].is_dir() else set()
                missing_on_disk = sorted(installed - present_on_disk)
                if missing_on_disk:
                    findings.append(Finding("FAIL", f"profile-files[{label}]",
                                            f"manifest lists skills not on disk: {missing_on_disk[:5]}",
                                            "Re-run the installer for this profile to restore them."))
    elif layout["mode"] == "project" and (repo_root / ".opencode" / "skills").is_dir() \
            and base == repo_root / ".opencode":
        findings.append(Finding("WARN", f"manifest[{label}]",
                                "running from the Horus repo itself (no install manifest expected)",
                                "None needed for repo development."))
    else:
        findings.append(Finding("WARN", f"manifest[{label}]", f"no horus-manifest.json at {manifest_path}",
                                "Install Horus (install.ps1/install.sh) so validator/doctor can scope checks."))
    ctx: Path = layout["ctx"]
    if ctx.is_file():
        findings.append(Finding("PASS", f"context-mode[{label}]", f"server entry present: {ctx}"))
    else:
        findings.append(Finding("WARN", f"context-mode[{label}]", f"server entry missing: {ctx}",
                                "Reinstall, or ignore if you do not use the context-mode MCP."))


def run_checks(root: Path, home: Path) -> list[Finding]:
    findings: list[Finding] = []
    check_python(findings)
    check_node(findings)
    check_tool(findings, "git", "git", required=False,
               fix="Install Git — horus-foundry worktrees and git-tracked todos need it.")
    for name, binary, fix in (
        ("opencode", "opencode", "Install OpenCode: https://opencode.ai"),
        ("dsh", "dsh", "Install DeepSeek Harness if you use the dsh layout."),
        ("agy (Antigravity CLI)", "agy", "Optional Antigravity CLI."),
        ("graphify", "graphify", "Optional: uv tool install --upgrade 'graphifyy[mcp]'"),
        ("ai-memory", "ai-memory", "Optional companion: see README 'Optional Companion Tools'."),
    ):
        check_tool(findings, name, binary, required=False, fix=fix)
    try:
        import yaml  # noqa: F401
        findings.append(Finding("PASS", "pyyaml", "PyYAML importable (validator/tests)"))
    except ImportError:
        findings.append(Finding("WARN", "pyyaml", "PyYAML not installed (tests/validator need it)",
                                "python -m pip install pyyaml==6.0.4"))
    layouts = detect_layouts(root, home)
    if not layouts:
        findings.append(Finding("WARN", "layout", "no Horus harness layout detected (project or global)",
                                "Run install.ps1/install.sh, or run doctor inside the Horus repo."))
    for layout in layouts:
        check_layout(findings, layout, root)
    return findings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Horus installation/runtime diagnostics.")
    parser.add_argument("--root", default=None, help="Project/repo root (default: repo containing this script, else cwd)")
    parser.add_argument("--home", default=None, help="Home directory to inspect (default: current user's)")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    args = parser.parse_args(argv)

    script_dir = Path(__file__).resolve().parent
    default_root = script_dir.parent if script_dir.name == "scripts" else Path.cwd()
    root = Path(args.root).resolve() if args.root else default_root
    home = Path(args.home).expanduser().resolve() if args.home else Path.home()

    findings = run_checks(root, home)
    summary = {lvl: sum(1 for f in findings if f.level == lvl) for lvl in ("PASS", "WARN", "FAIL")}

    if args.json:
        print(json.dumps({"summary": summary, "findings": [asdict(f) for f in findings]},
                         ensure_ascii=False, indent=2))
    else:
        for f in findings:
            suffix = f"  -> fix: {f.fix}" if f.fix and f.level != "PASS" else ""
            print(f"[{f.level}] {f.check}: {f.detail}{suffix}")
        print(f"\ndoctor: {summary['PASS']} PASS, {summary['WARN']} WARN, {summary['FAIL']} FAIL")
    return 1 if summary["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
