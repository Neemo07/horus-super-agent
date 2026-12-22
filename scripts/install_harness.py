#!/usr/bin/env python3
"""
Multi-harness standalone & project adapter installer for Horus Super Agent v0.12.1.

Ensures every skill, command/workflow, agent brief, plugin/hook reference, and script
(`plan.py`, `horus_todo.py`, `horus_foundry.py`, `validate_horus.py`, `context-mode`)
works standalone from ANY project directory across:
  - OpenCode (V1/V2): `~/.config/opencode/` (global standalone) or `.opencode/` (project)
  - Google Antigravity (IDE & `agy` CLI): `~/.gemini/config/` + `~/.gemini/GEMINI.md` + `~/.gemini/antigravity/mcp_config.json` (global standalone) or `.agents/` (project)
  - DeepSeek Harness Desktop App / Web UI (`dsh`): `$DSH_HOME/skills/` + `$DSH_HOME/horus/` + `$DSH_HOME/AGENTS.md` + `$DSH_HOME/profiles/*/cordis.patch.yml` (global standalone) or `skills/` + `.dsh/` (project)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def _load_version() -> str:
    """Single source of truth: repo-root VERSION file (kept in sync by bump_version.py)."""
    here = Path(__file__).resolve()
    for candidate in (here.parent.parent / "VERSION", here.parent / "VERSION"):
        try:
            text = candidate.read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if text:
            return text.splitlines()[0].strip()
    return "0.12.1"  # fallback for installed copies (bump_version.py keeps this in sync)


VERSION = _load_version()
MARKER_BEGIN = "<!-- HORUS:BEGIN -->"
MARKER_END = "<!-- HORUS:END -->"
HELPER_SCRIPTS = [
    "sync_upstream.py",
    "validate_horus.py",
    "migrate-opencode-db.py",
    "horus_foundry.py",
    "horus_todo.py",
    "install_harness.py",
    "doctor.py",
    "gen_skills_index.py",
    "benchmark_catalog.py",
    "bump_version.py",
]

# Install profiles: `full` is the historical behaviour (everything).
# Other profiles filter SKILLS ONLY — agents, commands, context-mode and the
# dashboard always install in full, because the safety rules in AGENTS.md
# reference skills by name and a missing core skill would break the harness.
MINIMAL_SKILLS = [
    "planning-with-evidence",
    "subagent-driven-dev",
    "brainstorming",
    "anti-hallucination-harness",
    "autonomous-critical-thinking",
    "writing-skills",
    "systematic-debugging",
    "test-driven-development",
    "finishing-a-development-branch",
    "using-git-worktrees",
    "horus-context-mode",
    "horus-memory",
]
WEB_SKILLS = MINIMAL_SKILLS + [
    "speed-engineer",
    "vercel-react-best-practices",
    "supabase-postgres-best-practices",
    "webapp-testing",
    "frontend-design",
    "design-engineering",
    "ui-ux-design-systems",
    "mcp-builder",
    "modern-web-guidance",
    "horus-browser",
    "graphify",
]
SYSTEMS_SKILLS = MINIMAL_SKILLS + [
    "modern-c-mastery",
    "cpp20-win32-re",
    "native-gui-architecture",
    "security-audit",
    "senior-engineering-partner",
    "horusrea",
    "agent-architecture-reference",
    "graphify",
]
PROFILES: dict[str, list[str] | None] = {
    "full": None,
    "minimal": MINIMAL_SKILLS,
    "web": WEB_SKILLS,
    "systems": SYSTEMS_SKILLS,
}


def profile_skills(profile: str, src_opencode: Path) -> list[str]:
    """Skill names a profile installs (intersected with what actually exists)."""
    all_names = sorted(
        d.name for d in (src_opencode / "skills").iterdir()
        if d.is_dir() and (d / "SKILL.md").is_file()
    )
    wanted = PROFILES[profile]
    if wanted is None:
        return all_names
    return sorted(set(wanted) & set(all_names))


BACKUP_DIR_NAME = "horus-backup"
MANIFEST_NAME = "horus-manifest.json"
RULES_HEADING = re.compile(r"Horus Super Agent Harness Rules[^\n]*v(\d+\.\d+\.\d+)\)")


def write_lf(path: Path, text: str) -> None:
    """Write UTF-8 with LF endings. (Path.write_text only takes `newline` from Python 3.10.)"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def next_backup_path(path: Path) -> Path:
    """`<path>.bak`, then `.bak1`, `.bak2`... so an earlier backup is never overwritten."""
    candidate = Path(f"{path}.bak")
    n = 1
    while candidate.exists():
        candidate = Path(f"{path}.bak{n}")
        n += 1
    return candidate


def _ignored(p: Path) -> bool:
    return p.name in ("__pycache__", ".DS_Store") or p.suffix == ".pyc"


class SafeCopier:
    """Overlay Horus files onto a directory that may hold the user's own work.

    Nothing is ever deleted. A file that already exists with different content is
    copied into a timestamped backup folder before it is replaced. Symlinks are
    never written through.
    """

    def __init__(self, anchor: Path, backup_parent: Path):
        self.anchor = anchor
        self.backup_parent = backup_parent
        self.backup_root: Path | None = None
        self.backed_up: list[Path] = []
        self.skipped: list[str] = []

    def _backup(self, dst: Path) -> None:
        if self.backup_root is None:
            self.backup_parent.mkdir(parents=True, exist_ok=True)
            ignore = self.backup_parent / ".gitignore"
            if not ignore.exists():
                ignore.write_text("*\n", encoding="utf-8")
            stamp = time.strftime("%Y%m%d-%H%M%S")
            candidate, n = self.backup_parent / stamp, 1
            while candidate.exists():
                candidate, n = self.backup_parent / f"{stamp}-{n}", n + 1
            candidate.mkdir()
            self.backup_root = candidate
        try:
            rel = dst.relative_to(self.anchor)
        except ValueError:
            rel = Path("outside-target") / dst.name
        target = self.backup_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, target)
        self.backed_up.append(rel)

    def copy_file(self, src: Path, dst: Path, transform=None) -> None:
        data = src.read_bytes()
        if transform is not None and src.suffix == ".md":
            text = data.decode("utf-8").replace("\r\n", "\n")
            new_text = transform(src, text)
            if new_text != text:
                data = new_text.encode("utf-8")
        if dst.is_symlink():
            self.skipped.append(f"{dst} (symlink)")
            return
        if dst.exists():
            if not dst.is_file():
                self.skipped.append(f"{dst} (not a regular file)")
                return
            if dst.read_bytes() == data:
                return
            self._backup(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        shutil.copymode(src, dst)

    def copy_tree(self, src: Path, dst: Path, transform=None, only_top=None) -> None:
        # only_top (profile skill filtering) applies to this level only;
        # recursive calls deliberately do not propagate it.
        if dst.is_symlink():
            self.skipped.append(f"{dst} (symlink)")
            return
        if dst.exists() and not dst.is_dir():
            self.skipped.append(f"{dst} (a file is in the way)")
            return
        dst.mkdir(parents=True, exist_ok=True)
        for entry in sorted(src.iterdir()):
            if _ignored(entry):
                continue
            if only_top is not None and entry.name not in only_top:
                continue
            if entry.is_dir():
                self.copy_tree(entry, dst / entry.name, transform)
            else:
                self.copy_file(entry, dst / entry.name, transform)

    def report(self) -> None:
        if self.backed_up:
            print(f"Backed up {len(self.backed_up)} existing file(s) that differed to {self.backup_root}:")
            for rel in self.backed_up[:10]:
                print(f"  {rel.as_posix()}")
            if len(self.backed_up) > 10:
                print(f"  ... and {len(self.backed_up) - 10} more")
        for item in self.skipped:
            print(f"WARNING: left untouched: {item}")
        if any("(symlink)" in str(item) for item in self.skipped):
            print("Horus never writes through symlinks. Copy those files yourself, or replace the link and re-run.")


def source_inventory(src_opencode: Path, profile: str = "full", harness: str = "", mode: str = "") -> dict:
    return {
        "version": VERSION,
        "profile": profile,
        "harness": harness,
        "mode": mode,
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "skills": profile_skills(profile, src_opencode),
        "agents": sorted(f.name for f in (src_opencode / "agents").glob("*.md")),
        "commands": sorted(f.name for f in (src_opencode / "commands").glob("*.md")),
    }


def write_manifest(base: Path, inventory: dict) -> None:
    """Record what Horus owns so the validator does not judge the user's own skills."""
    base.mkdir(parents=True, exist_ok=True)
    write_lf(base / MANIFEST_NAME, json.dumps(inventory, indent=2) + "\n")


def copy_helper_scripts(repo_root: Path, scripts_dst: Path, copier: SafeCopier) -> None:
    scripts_dst.mkdir(parents=True, exist_ok=True)
    for name in HELPER_SCRIPTS:
        src = repo_root / "scripts" / name
        if src.exists():
            copier.copy_file(src, scripts_dst / name)


def rewrite_paths_in_text(
    text: str,
    *,
    skills_root: str,
    ctx_root: str,
    scripts_root: str | None = None,
) -> str:
    """Rewrite relative `.opencode/` and Horus `scripts/*.py` paths to exact installed locations."""
    out = (
        text.replace(".opencode/skills/", f"{skills_root}/")
        .replace(".opencode/context-mode/", f"{ctx_root}/")
        .replace(".opencode/dashboard/", f"{ctx_root.rsplit('/', 1)[0]}/dashboard/")
    )
    if scripts_root:
        for script_name in HELPER_SCRIPTS:
            # Replace standalone `scripts/<name>` without double-prefixing already absolute paths
            out = re.sub(
                rf"(?<![A-Za-z0-9_./\\-])scripts/{re.escape(script_name)}\b",
                f"{scripts_root}/{script_name}",
                out,
            )
    return out


def rewrite_markdown_text(
    raw: str,
    *,
    skills_root: str,
    ctx_root: str,
    scripts_root: str | None = None,
) -> str:
    """Rewrite paths in a markdown body, leaving YAML frontmatter byte-for-byte intact.

    Frontmatter is preserved so catalog descriptions stay <= 150 chars however deep $HOME is.
    """
    kwargs = {"skills_root": skills_root, "ctx_root": ctx_root, "scripts_root": scripts_root}
    if raw.startswith("---\n"):
        parts = re.split(r"(\n---\n)", raw[4:], maxsplit=1)
        if len(parts) == 3:
            return raw[:4] + parts[0] + parts[1] + rewrite_paths_in_text(parts[2], **kwargs)
    return rewrite_paths_in_text(raw, **kwargs)


def markdown_rewriter(*, skills_root: str, ctx_root: str, scripts_root: str | None = None):
    def transform(_src: Path, text: str) -> str:
        return rewrite_markdown_text(text, skills_root=skills_root, ctx_root=ctx_root, scripts_root=scripts_root)

    return transform


def stale_rules_warning(dst: Path, content: str) -> str:
    """Say so when a kept AGENTS.md is not this release's rules (older Horus, or the user's own)."""
    new = RULES_HEADING.search(content)
    if dst.name != "AGENTS.md" or not new:
        return ""
    old = dst.read_text(encoding="utf-8", errors="replace")
    if new.group(1) in RULES_HEADING.findall(old):
        return ""
    if "Horus" not in old:
        return f"\nWARNING: {dst} is your own file and has no Horus rules, so the always-on behaviour is not active. Append the Horus AGENTS.md to it by hand."
    return f"\nWARNING: {dst} is from an older Horus and lacks the always-on rules of this release. Copy the new AGENTS.md over it by hand. (--force-config also does this, but replaces your other config files too, keeping .bak copies.)"


def write_with_backup(dst: Path, content: str, *, force: bool) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if not force:
            return (
                f"Kept existing {dst} (pass --force-config / -ForceConfig to upgrade with .bak backup)"
                + stale_rules_warning(dst, content)
            )
        if dst.read_text(encoding="utf-8", errors="replace") == content:
            return f"Already current: {dst}"
        backup = next_backup_path(dst)
        shutil.copy2(dst, backup)
        write_lf(dst, content)
        return f"Updated {dst} (backup saved to {backup})"
    write_lf(dst, content)
    return f"Wrote {dst}"


def upsert_marked_block(dst: Path, block_body: str) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    marked = f"{MARKER_BEGIN}\n{block_body.strip()}\n{MARKER_END}\n"
    if not dst.exists():
        write_lf(dst, marked)
        return f"Created {dst} with Horus standalone block"
    existing = dst.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(MARKER_BEGIN) + r".*?" + re.escape(MARKER_END) + r"\r?\n?", re.S)
    if pattern.search(existing):
        updated = pattern.sub(lambda _m: marked, existing, count=1)
        if updated != existing:
            write_lf(dst, updated)
            return f"Updated Horus standalone block in {dst}"
        return f"Horus standalone block already current in {dst}"
    sep = "\n" if existing.endswith("\n") else "\n\n"
    write_lf(dst, existing + sep + marked)
    return f"Appended Horus standalone block to {dst} (preserved existing content)"


def split_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return "", text.strip()
    parts = re.split(r"\r?\n---\r?\n", text[4:], maxsplit=1)
    if len(parts) != 2:
        return "", text.strip()
    return parts[0], parts[1].strip()


def adapt_text_for_harness(
    text: str,
    harness: str,
    *,
    skills_root: str,
    ctx_root: str,
    scripts_root: str | None = None,
) -> str:
    out = rewrite_paths_in_text(
        text,
        skills_root=skills_root,
        ctx_root=ctx_root,
        scripts_root=scripts_root,
    )
    if harness == "antigravity":
        note = (
            "\n> **Antigravity Runtime Adapter Note:** Whenever a Horus rule or skill references "
            "OpenCode's `question` tool, use Antigravity's native interactive prompt/confirmation UI "
            "(presenting concise recommended options with rationale) and wait for the user's choice.\n"
        )
        out = out.replace("\n## 1.", note + "\n## 1.", 1)
    elif harness == "dsh":
        note = (
            "\n> **DeepSeek Harness (DSH) Desktop App Adapter Note:** Whenever a Horus rule or skill "
            "references OpenCode's `question` tool, use DeepSeek Harness's native interactive approval/choice "
            "prompt (presenting concise recommended options with rationale) and wait for the user's choice. "
            "Skills live under `skills/` (project) or `$DSH_HOME/skills/` (global standalone), and MCP servers "
            "are wired via `@deepseek-ai/dsh-mcp-client` in `$DSH_HOME/profiles/<profile>/cordis.patch.yml`.\n"
        )
        out = out.replace("\n## 1.", note + "\n## 1.", 1)
    return out


def convert_command_to_antigravity_workflow(
    cmd_path: Path,
    *,
    skills_root: str,
    ctx_root: str,
    scripts_root: str | None = None,
) -> str:
    fm, body = split_frontmatter(cmd_path.read_text(encoding="utf-8"))
    name = cmd_path.stem
    dm = re.search(r"^description:\s*(.+)$", fm, re.M)
    desc = dm.group(1).strip() if dm else f'"Horus workflow: {name}"'
    if not (desc.startswith('"') or desc.startswith("'")):
        desc = f'"{desc}"'
    body = rewrite_paths_in_text(
        body,
        skills_root=skills_root,
        ctx_root=ctx_root,
        scripts_root=scripts_root,
    )
    body = (
        body.replace("OpenCode's native `question` tool", "Antigravity's native interactive confirmation/choice prompt")
        .replace("OpenCode's built-in `question` tool", "Antigravity's native interactive confirmation/choice prompt")
    )
    return f"---\nname: {name}\ndescription: {desc}\n---\n\n# Workflow: /{name}\n\n{body}\n"


def merge_antigravity_mcp_config(cfg_path: Path, server_js: str) -> str:
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"command": "node", "args": [server_js]}
    manual = json.dumps({"mcpServers": {"horus-context-mode": entry}})

    def untouched(reason: str) -> str:
        return (
            f"WARNING: {cfg_path} was left untouched ({reason}), so your other MCP servers are safe. "
            f"Add this entry yourself: {manual}"
        )

    data: dict = {}
    if cfg_path.exists():
        raw = cfg_path.read_text(encoding="utf-8-sig", errors="replace")
        if raw.strip():
            try:
                data = json.loads(raw)
            except ValueError:
                return untouched("it is not valid JSON")
            if not isinstance(data, dict):
                return untouched("its top level is not an object")
    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        return untouched("mcpServers is not an object")
    if servers.get("horus-context-mode") == entry:
        return f"horus-context-mode already current in {cfg_path}"
    if cfg_path.exists():
        shutil.copy2(cfg_path, next_backup_path(cfg_path))
    servers["horus-context-mode"] = entry
    write_lf(cfg_path, json.dumps(data, indent=2) + "\n")
    return f"Merged horus-context-mode into {cfg_path}"


def render_dsh_cordis_entry(server_js: str) -> str:
    escaped = server_js.replace("'", "''")
    return (
        "- insert:\n"
        "    - id: horus-context-mode\n"
        "      name: '@deepseek-ai/dsh-mcp-client'\n"
        "      config:\n"
        "        serverName: 'horus-context-mode'\n"
        "        transport: stdio\n"
        "        command: 'node'\n"
        "        args:\n"
        f"          - '{escaped}'\n"
        "        toolCallTimeoutMs: 120000\n"
    )


def render_dsh_cordis_patch(server_js: str) -> str:
    return (
        f"# Horus Super Agent v{VERSION} — DeepSeek Harness (DSH) Desktop App / Web UI Cordis MCP Patch\n"
        "# Merge into: $DSH_HOME/profiles/<profile>/cordis.patch.yml (DSH reloads live).\n"
        "# Requires Node.js >= 22.5.0 for horus-context-mode built-in node:sqlite.\n"
        + render_dsh_cordis_entry(server_js)
        + "\n"
        "# Optional: uncomment below only on massive repos if you want Graphify MCP in addition to CLI-first mode:\n"
        "#    - id: graphify\n"
        "#      name: '@deepseek-ai/dsh-mcp-client'\n"
        "#      config:\n"
        "#        serverName: 'graphify'\n"
        "#        transport: stdio\n"
        "#        command: 'graphify-mcp'\n"
        "#        args:\n"
        "#          - 'graphify-out/graph.json'\n"
        "#        toolCallTimeoutMs: 120000\n"
        "\n"
        "# Optional: if using ai-memory with DSH, run `ai-memory install-mcp --client dsh` and merge its entry here.\n"
    )


def apply_dsh_profiles(dsh_home: Path, server_js: str) -> list[str]:
    profiles_dir = dsh_home / "profiles"
    if not profiles_dir.is_dir():
        return []
    messages: list[str] = []
    entry = render_dsh_cordis_entry(server_js)
    for pf in sorted(profiles_dir.glob("*/cordis.patch.yml")):
        raw = pf.read_text(encoding="utf-8")
        if "id: horus-context-mode" in raw:
            messages.append(f"DSH profile already wired: {pf}")
            continue
        content = [
            ln for ln in raw.splitlines()
            if ln.strip() and not ln.lstrip().startswith("#") and ln.strip() != "---"
        ]
        body = raw
        if len(content) == 1 and re.match(r"^\[\s*\]\s*(#.*)?$", content[0]):
            # An empty flow list: drop it, otherwise appending a block item breaks the YAML.
            body = "".join(ln for ln in raw.splitlines(keepends=True) if ln.rstrip("\r\n") != content[0])
        elif content and not content[0].startswith("-"):
            messages.append(
                f"WARNING: {pf} is not a top-level block list, left untouched. Merge the Horus entry by hand."
            )
            continue
        backup = next_backup_path(pf)
        shutil.copy2(pf, backup)
        sep = "" if not body else ("\n" if body.endswith("\n") else "\n\n")
        write_lf(pf, body + sep + entry)
        messages.append(f"Wired horus-context-mode into DSH profile {pf} (backup: {backup})")
    return messages


def run_validator(scripts_dst: Path, harness: str, root: Path) -> int:
    val = scripts_dst / "validate_horus.py"
    if not val.exists():
        return 0
    r = subprocess.run([sys.executable, str(val), "--harness", harness, "--root", str(root)])
    return r.returncode


V1_ACTION_NAMES = {"shell": "bash", "subagent": "task"}


def convert_agent_to_opencode_v1(text: str) -> str:
    """Turn an agent file's V2 `permissions:` rule list into a V1 `permission:` map.

    Rule order is preserved because both versions apply the last matching rule.
    """
    if not text.startswith("---\n"):
        return text
    parts = re.split(r"\n---\n", text[4:], maxsplit=1)
    if len(parts) != 2:
        return text
    fm_lines = parts[0].split("\n")
    if "permissions:" not in fm_lines:
        return text
    start = fm_lines.index("permissions:")
    end = start + 1
    while end < len(fm_lines) and (fm_lines[end].startswith(" ") or not fm_lines[end].strip()):
        end += 1
    rules: list[dict] = []
    for line in fm_lines[start + 1:end]:
        m = re.match(r"\s*(-\s+)?(action|resource|effect):\s*(.+?)\s*$", line)
        if not m:
            if line.strip():
                raise ValueError(f"Unsupported permission line: {line!r}")
            continue
        if m.group(1):
            rules.append({})
        rules[-1][m.group(2)] = m.group(3).strip("\"'")
    grouped: dict[str, dict[str, str]] = {}
    for rule in rules:
        action = V1_ACTION_NAMES.get(rule["action"], rule["action"])
        patterns = grouped.setdefault(action, {})
        patterns.pop(rule["resource"], None)
        patterns[rule["resource"]] = rule["effect"]
    out = ["permission:"]
    for action, patterns in grouped.items():
        if list(patterns) == ["*"]:
            out.append(f"  {json.dumps(action)}: {patterns['*']}")
            continue
        out.append(f"  {json.dumps(action)}:")
        out.extend(f"    {json.dumps(res)}: {effect}" for res, effect in patterns.items())
    fm_lines[start:end] = out
    return "---\n" + "\n".join(fm_lines) + "\n---\n" + parts[1]


def install_opencode_files(repo_root: Path, mode: str, target_dir: Path, v1: bool = False, profile: str = "full") -> int:
    """Copy the OpenCode pack without destroying anything (install.sh/ps1 handle the config files)."""
    src_opencode = repo_root / ".opencode"
    if mode == "global":
        base = Path.home() / ".config" / "opencode"
        cfg_root = base
        rewrite = markdown_rewriter(
            skills_root=(base / "skills").as_posix(),
            ctx_root=(base / "context-mode").as_posix(),
            scripts_root=(base / "scripts").as_posix(),
        )
    else:
        base = target_dir / ".opencode"
        cfg_root = target_dir
        rewrite = None

    def agent_transform(src: Path, text: str) -> str:
        if rewrite is not None:
            text = rewrite(src, text)
        return convert_agent_to_opencode_v1(text) if v1 else text

    copier = SafeCopier(cfg_root, base / BACKUP_DIR_NAME)
    skill_filter = None if profile == "full" else set(profile_skills(profile, src_opencode))
    copier.copy_tree(src_opencode / "agents", base / "agents", agent_transform)
    copier.copy_tree(src_opencode / "skills", base / "skills", rewrite, only_top=skill_filter)
    copier.copy_tree(src_opencode / "commands", base / "commands", rewrite)
    copier.copy_tree(src_opencode / "context-mode", base / "context-mode")
    copier.copy_tree(src_opencode / "dashboard", base / "dashboard")
    copy_helper_scripts(repo_root, cfg_root / "scripts", copier)
    write_manifest(base, source_inventory(src_opencode, profile=profile, harness="opencode", mode=mode))
    copier.report()
    return 0


def finalize_opencode_global(base: Path) -> int:
    """Point the installed global AGENTS.md at the global skill/script locations."""
    agents_md = base / "AGENTS.md"
    if agents_md.exists():
        raw = agents_md.read_text(encoding="utf-8")
        # Only touch a Horus rules file; a user's own AGENTS.md stays as written.
        if "Horus Super Agent" in raw:
            updated = rewrite_paths_in_text(
                raw,
                skills_root=(base / "skills").as_posix(),
                ctx_root=(base / "context-mode").as_posix(),
                scripts_root=(base / "scripts").as_posix(),
            )
            if updated != raw:
                write_lf(agents_md, updated)
    return 0


class Layout:
    """Where one install goes, and how its documents refer to those places."""

    def __init__(self, base: Path, cfg_root: Path, skills_rel: str, ctx_root: str, scripts_root: str | None):
        self.base = base
        self.cfg_root = cfg_root
        self.skills_rel = skills_rel
        self.ctx_root = ctx_root
        self.scripts_root = scripts_root
        self.ctx_server = f"{ctx_root}/server.js"

    def roots(self) -> dict:
        return {"skills_root": self.skills_rel, "ctx_root": self.ctx_root, "scripts_root": self.scripts_root}


def finish_install(repo_root: Path, harness: str, mode: str, layout: Layout, inventory: dict, copier: SafeCopier) -> int:
    """Shared tail of an adapter install: helper scripts, manifest, report, validation."""
    scripts_dst = layout.cfg_root / "scripts"
    copy_helper_scripts(repo_root, scripts_dst, copier)
    write_manifest(layout.base, inventory)
    copier.report()

    print(f"Installed Horus v{VERSION} ({harness}/{mode}) to {layout.base}")
    return run_validator(scripts_dst, harness, layout.cfg_root)


def antigravity_layout(mode: str, target_dir: Path) -> Layout:
    if mode == "global":
        base = Path.home() / ".gemini" / "config"
        return Layout(
            base,
            base,
            (base / "skills").as_posix(),
            (base / "context-mode").as_posix(),
            (base / "scripts").as_posix(),
        )
    return Layout(target_dir / ".agents", target_dir, ".agents/skills", ".agents/context-mode", None)


def copy_antigravity_files(src_opencode: Path, layout: Layout, copier: SafeCopier, profile: str = "full") -> None:
    base = layout.base
    rewrite = markdown_rewriter(**layout.roots())
    skill_filter = None if profile == "full" else set(profile_skills(profile, src_opencode))
    copier.copy_tree(src_opencode / "skills", base / "skills", rewrite, only_top=skill_filter)
    copier.copy_tree(src_opencode / "agents", base / "agents", rewrite)
    copier.copy_tree(src_opencode / "context-mode", base / "context-mode")
    if (src_opencode / "dashboard").is_dir():
        copier.copy_tree(src_opencode / "dashboard", base / "dashboard")

    wf_dir = base / "workflows"
    wf_dir.mkdir(parents=True, exist_ok=True)
    for cmd_file in sorted((src_opencode / "commands").glob("*.md")):
        copier.copy_file(
            cmd_file,
            wf_dir / cmd_file.name,
            lambda src, _text: convert_command_to_antigravity_workflow(src, **layout.roots()),
        )


def write_antigravity_rule(repo_root: Path, layout: Layout) -> None:
    rules_dir = layout.base / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    agents_md = (repo_root / "AGENTS.md").read_text(encoding="utf-8")
    horus_rule = (
        "---\n"
        "name: horus\n"
        f'description: "Horus Super Agent v{VERSION} always-on harness rules for Google Antigravity"\n'
        "---\n\n"
        + adapt_text_for_harness(agents_md, "antigravity", **layout.roots())
    )
    write_lf(rules_dir / "horus.md", horus_rule)


# Pointer files get the rule itself: a model may never open the file they point to.
ENHANCER_RULE = (
    "\n**Always on:** for every message the user types (not subagent dispatches), first show it "
    "rewritten as a clear English prompt in a code block, name the reply language, note any "
    "assumptions in the user's language, then carry it out. For coding work include a "
    '"done when" check. Skip only if the user says "skip enhance". '
    "Full rules: `AGENTS.md` section 2 of Horus.\n"
)


def wire_antigravity_project(layout: Layout, inventory: dict, force_config: bool) -> None:
    n_skills, n_workflows, n_agents = (len(inventory[k]) for k in ("skills", "commands", "agents"))
    gemini_md = (
        "# Horus Super Agent (Google Antigravity / Gemini CLI)\n\n"
        "Follow all harness rules in `.agents/rules/horus.md`.\n"
        f"- Skills ({n_skills} zero-bloat progressive-disclosure skills): `.agents/skills/`\n"
        f"- Workflows ({n_workflows} slash commands): `.agents/workflows/`\n"
        f"- Subagent role playbooks ({n_agents}): `.agents/agents/`\n"
        "- Horus Context Mode MCP server: `.agents/context-mode/server.js` (config snippet in `.agents/mcp_config.json`)\n"
        f"{ENHANCER_RULE}"
    )
    print(write_with_backup(layout.cfg_root / "GEMINI.md", gemini_md, force=force_config))
    print(merge_antigravity_mcp_config(layout.base / "mcp_config.json", layout.ctx_server))


def wire_antigravity_global(layout: Layout, inventory: dict) -> None:
    n_skills, n_workflows, n_agents = (len(inventory[k]) for k in ("skills", "commands", "agents"))
    base = layout.base
    global_gemini_block = (
        f"# Horus Super Agent v{VERSION} (Global Standalone — Every Antigravity Workspace)\n\n"
        f"Follow all harness rules in `{(base / 'rules' / 'horus.md').as_posix()}`.\n"
        f"- Global skills ({n_skills}): `{layout.skills_rel}/`\n"
        f"- Global workflows ({n_workflows}): `{(base / 'workflows').as_posix()}/`\n"
        f"- Global subagent playbooks ({n_agents}): `{(base / 'agents').as_posix()}/`\n"
        f"- Global scripts: `{layout.scripts_root}/`\n"
        f"- Global Context Mode MCP: `{layout.ctx_server}`\n"
        f"{ENHANCER_RULE}"
    )
    print(upsert_marked_block(Path.home() / ".gemini" / "GEMINI.md", global_gemini_block))
    print(merge_antigravity_mcp_config(base / "mcp_config.json", layout.ctx_server))
    print(merge_antigravity_mcp_config(Path.home() / ".gemini" / "antigravity" / "mcp_config.json", layout.ctx_server))


def install_antigravity(repo_root: Path, mode: str, target_dir: Path, force_config: bool, profile: str = "full") -> int:
    src_opencode = repo_root / ".opencode"
    layout = antigravity_layout(mode, target_dir)
    inventory = source_inventory(src_opencode, profile=profile, harness="antigravity", mode=mode)
    anchor = Path.home() / ".gemini" if mode == "global" else target_dir
    copier = SafeCopier(anchor, layout.base / BACKUP_DIR_NAME)

    copy_antigravity_files(src_opencode, layout, copier, profile=profile)
    write_antigravity_rule(repo_root, layout)
    if mode == "project":
        wire_antigravity_project(layout, inventory, force_config)
    else:
        wire_antigravity_global(layout, inventory)
    return finish_install(repo_root, "antigravity", mode, layout, inventory, copier)


def dsh_layout(mode: str, target_dir: Path, dsh_home: Path) -> tuple[Layout, Path]:
    """Returns the layout plus the skills directory, which DSH keeps outside `base`."""
    if mode == "global":
        base = dsh_home / "horus"
        skills_dst = dsh_home / "skills"
        layout = Layout(
            base,
            base,
            skills_dst.as_posix(),
            (base / "context-mode").as_posix(),
            (base / "scripts").as_posix(),
        )
        return layout, skills_dst
    layout = Layout(target_dir / ".dsh", target_dir, "skills", ".dsh/context-mode", None)
    return layout, target_dir / "skills"


def copy_dsh_files(src_opencode: Path, layout: Layout, skills_dst: Path, copier: SafeCopier, profile: str = "full") -> None:
    base = layout.base
    rewrite = markdown_rewriter(**layout.roots())
    skill_filter = None if profile == "full" else set(profile_skills(profile, src_opencode))
    copier.copy_tree(src_opencode / "skills", skills_dst, rewrite, only_top=skill_filter)
    copier.copy_tree(src_opencode / "agents", base / "agents", rewrite)
    copier.copy_tree(src_opencode / "commands", base / "commands", rewrite)
    copier.copy_tree(src_opencode / "context-mode", base / "context-mode")
    if (src_opencode / "dashboard").is_dir():
        copier.copy_tree(src_opencode / "dashboard", base / "dashboard")


def write_dsh_rules(repo_root: Path, mode: str, target_dir: Path, layout: Layout, force_config: bool) -> None:
    agents_md = (repo_root / "AGENTS.md").read_text(encoding="utf-8")
    dsh_agents_md = adapt_text_for_harness(agents_md, "dsh", **layout.roots())
    shared = layout.cfg_root / "AGENTS.md"
    if mode == "project" and (target_dir / ".opencode").is_dir() and shared.exists():
        # An OpenCode install already owns the project AGENTS.md; keep the DSH copy beside it.
        print(write_with_backup(layout.base / "AGENTS.md", dsh_agents_md, force=True))
        warning = stale_rules_warning(shared, dsh_agents_md).strip()
        if warning:
            print(warning)
    else:
        print(write_with_backup(shared, dsh_agents_md, force=force_config))


def wire_dsh_global_rules(layout: Layout, dsh_home: Path, inventory: dict) -> None:
    n_skills, n_commands, n_agents = (len(inventory[k]) for k in ("skills", "commands", "agents"))
    base = layout.base
    global_dsh_block = (
        f"# Horus Super Agent v{VERSION} (Global Standalone — Every DeepSeek Harness Workspace)\n\n"
        f"Follow all harness rules in `{(base / 'AGENTS.md').as_posix()}`.\n"
        f"- Global skills ({n_skills}): `{layout.skills_rel}/`\n"
        f"- Global subagent playbooks ({n_agents}): `{(base / 'agents').as_posix()}/`\n"
        f"- Global command playbooks ({n_commands}): `{(base / 'commands').as_posix()}/`\n"
        f"- Global scripts: `{layout.scripts_root}/`\n"
        f"- Global Context Mode MCP: `{layout.ctx_server}` (Cordis patch: `{(base / 'cordis.patch.yml').as_posix()}`)\n"
        f"{ENHANCER_RULE}"
    )
    print(upsert_marked_block(dsh_home / "AGENTS.md", global_dsh_block))


def write_dsh_patch(layout: Layout) -> Path:
    patch_path = layout.base / "cordis.patch.yml"
    patch_path.parent.mkdir(parents=True, exist_ok=True)
    write_lf(patch_path, render_dsh_cordis_patch(layout.ctx_server))
    print(f"Wrote DSH Cordis MCP patch template to {patch_path}")
    return patch_path


def wire_dsh_profiles(dsh_home: Path, server_js: str, patch_path: Path) -> None:
    msgs = apply_dsh_profiles(dsh_home, server_js)
    for m in msgs:
        print(m)
    if not msgs:
        print(f"No existing profiles found under {dsh_home / 'profiles'}; merge {patch_path} after creating your first DSH profile.")


def install_dsh(
    repo_root: Path,
    mode: str,
    target_dir: Path,
    force_config: bool,
    apply_profiles: bool = False,
    profile: str = "full",
) -> int:
    src_opencode = repo_root / ".opencode"
    dsh_home = Path(os.environ.get("DSH_HOME") or (Path.home() / ".dsh"))
    layout, skills_dst = dsh_layout(mode, target_dir, dsh_home)
    inventory = source_inventory(src_opencode, profile=profile, harness="dsh", mode=mode)
    anchor = dsh_home if mode == "global" else target_dir
    copier = SafeCopier(anchor, layout.base / BACKUP_DIR_NAME)

    copy_dsh_files(src_opencode, layout, skills_dst, copier, profile=profile)
    write_dsh_rules(repo_root, mode, target_dir, layout, force_config)
    if mode == "global":
        wire_dsh_global_rules(layout, dsh_home, inventory)
    patch_path = write_dsh_patch(layout)
    wire_now = mode == "global" and apply_profiles
    if wire_now:
        wire_dsh_profiles(dsh_home, layout.ctx_server, patch_path)

    rc = finish_install(repo_root, "dsh", mode, layout, inventory, copier)
    if not wire_now:
        print(
            "Next step (DeepSeek Harness Desktop App / Web UI): merge the entry from "
            f"{patch_path} into $DSH_HOME/profiles/<profile>/cordis.patch.yml (or re-run with --apply-dsh-profiles / -ApplyDshProfiles)."
        )
    return rc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install Horus Super Agent adapters for OpenCode, Antigravity, or DeepSeek Harness.")
    ap.add_argument("--harness", required=True, choices=["opencode", "opencode-global", "antigravity", "dsh"])
    ap.add_argument("--mode", default="project", choices=["project", "global"])
    ap.add_argument("--target-dir", default=".")
    ap.add_argument("--force-config", action="store_true")
    ap.add_argument(
        "--opencode-v1",
        action="store_true",
        help="With --harness opencode: write agent permissions in the OpenCode V1 `permission:` format.",
    )
    ap.add_argument(
        "--apply-dsh-profiles",
        action="store_true",
        help="In global DSH mode, safely append horus-context-mode into existing $DSH_HOME/profiles/*/cordis.patch.yml files.",
    )
    ap.add_argument(
        "--profile",
        choices=sorted(PROFILES),
        default="full",
        help="Install profile: full (all skills, historical behaviour), minimal (core only), web, or systems. Agents/commands/context-mode always install in full; only skills are filtered.",
    )
    args = ap.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    target_dir = Path(args.target_dir).resolve()

    if args.harness == "opencode-global":
        return finalize_opencode_global(target_dir)
    if args.harness == "opencode":
        return install_opencode_files(repo_root, args.mode, target_dir, v1=args.opencode_v1, profile=args.profile)
    if args.harness == "antigravity":
        return install_antigravity(repo_root, args.mode, target_dir, args.force_config, profile=args.profile)
    return install_dsh(repo_root, args.mode, target_dir, args.force_config, apply_profiles=args.apply_dsh_profiles, profile=args.profile)


if __name__ == "__main__":
    raise SystemExit(main())
