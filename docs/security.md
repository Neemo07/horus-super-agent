# Security Model & Threat Notes

Companion to [SECURITY.md](../SECURITY.md) (reporting policy). This document
states the trust assumptions Horus is built on, so the defaults below are a
choice — not an accident.

## Trust boundary: the workspace is code

Horus executes things **authored inside your workspace** by design:

- `plan.py` proof commands (`--run`, `accept:` pins in `task_plan.md`) run
  through a shell. That is the evidence-gate mechanism: the command in the
  plan *is* the test. **Treat `task_plan.md` like source code** — anyone who
  can edit it can run code as you when the primary agent verifies.
- Skills, commands, agents, and hooks in `.opencode/` are executable
  instructions to your coding agent. Only install Horus into workspaces whose
  contents you trust, and review third-party skill additions before running
  `/horus-init`.

This is the standard local-agent trust model (same as shell scripts); Horus
does not attempt to sandbox a hostile workspace from itself.

## Installers

- Global installs write to user-level locations (`~/.config/opencode`,
  `~/.gemini`, `$DSH_HOME`). The installer backs up every replaced file to
  `horus-backup/<timestamp>/`, never writes through symlinks, and never
  deletes overlay files.
- `-ForceConfig` / `--force-config` overwrites existing `AGENTS.md` /
  `opencode.json(c)` (with a `.bak` first). Prefer the default merge/warn
  behaviour unless you intend to replace your config wholesale.
- DSH MCP wiring (`--apply-dsh-profiles`) edits your existing Cordis profiles;
  it is opt-in for exactly this reason.

## MCP servers & local surfaces

- `horus-context-mode` executes code snippets (`ctx_execute`) on a local MCP
  server and serves a dashboard. It is a **local code-execution surface by
  design**: keep it bound to localhost, don't expose the port, and remember
  anything a prompt can reach, the server can run.
- Optional MCPs you add (graphify-mcp, ai-memory, Figma, browser…) follow
  their own trust models — Horus's validator only guarantees agent
  permission rules for read-only subagents (deny rules for `ctx_execute`/
  `ctx_batch`/`ctx_purge` are enforced by `validate_horus.py`).

## Safer starting posture (recommended)

1. **Project install first** (`-Mode project`), not global — blast radius is
   one repo.
2. **Start with `-Profile minimal`** (core skills only) and widen to
   `web`/`systems`/`full` when a workflow actually needs them.
3. Run `scripts/doctor.py` after install and fix every `FAIL` before the
   first wave; `WARN` items are optional-companion notices.
4. Keep `--apply-dsh-profiles` off until you have reviewed what it patches.

## Out of scope

Prompt injection from content the *user* pastes (web pages, issues, files) is
the model's problem to resist with the always-on critical-thinking rules;
Horus provides the reviewer/evidence structure, not a content firewall.
Vulnerabilities in optional companions (graphifyy, ai-memory) belong upstream.
