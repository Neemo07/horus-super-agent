# Security Policy

## Supported Versions

Security fixes land on the latest `v0.11.x` line (and newer). Older minor
lines receive fixes only at maintainer discretion — upgrade to the latest
release if you are running an older Horus.

| Version | Supported |
| :--- | :--- |
| v0.11.x (latest) | ✅ |
| < v0.11.0 | ❌ (please upgrade) |

## Reporting a Vulnerability

**Do not open a public issue for security vulnerabilities** — especially
anything touching the installers, MCP servers, or the evidence store, where
exploit details would put other users at risk before a fix exists.

Report privately via [GitHub Security Advisories](https://github.com/Neemo07/horus-super-agent/security/advisories/new)
("Report a vulnerability"). Include:

- Affected component (installer harness mode, MCP server, `plan.py`, dashboard…)
- Version (release tag) and operating system
- Minimal reproduction steps and impact

You can expect an acknowledgment within a few days. Fixes are released as a
new patch version with a changelog entry crediting reporters (unless you
prefer to stay anonymous).

## Scope Notes for Reporters

In-scope surfaces worth extra scrutiny: the global/project installers
(`install.ps1`, `install.sh`, `scripts/install_harness.py` — they write to
user config locations like `~/.config/opencode`, `~/.gemini`, `$DSH_HOME`),
the `horus-context-mode` MCP server and dashboard, `scripts/migrate-opencode-db.py`
(it touches a live SQLite database — hence its backup-first design), and
`horus_foundry.py` (spawns subprocesses/worktrees).

Out of scope: prompt-injection via user-authored skills/prompts in your own
workspace (Horus treats workspace files as trusted input by design), and
vulnerabilities in optional companion tools (graphify, ai-memory) — report
those upstream.
