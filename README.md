<div align="center">

<img src="assets/horus-hero.jpg" alt="Horus Super Agent — OpenCode, Antigravity & DeepSeek Harness" width="100%" />

# Horus Super Agent

**A frontier multi-harness DAG-wave orchestrator and 49-skill engineering suite for [OpenCode](https://opencode.ai), Google Antigravity, and DeepSeek Harness Desktop App (`dsh`).**

Specs before code · File-locked parallel subagents · Mechanical proof-gated task closure · 4-layer zero-overlap memory · Zero catalog bloat.

[![CI](https://github.com/Neemo07/horus-super-agent/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Version](https://img.shields.io/github/v/release/Neemo07/horus-super-agent?style=flat-square)](https://github.com/Neemo07/horus-super-agent/releases)
[![Harnesses](https://img.shields.io/badge/Harnesses-OpenCode%20%7C%20Antigravity%20%7C%20DSH-6e56cf?style=flat-square)](#standalone-global-install-recommended--works-for-every-app)
[![Skills](https://img.shields.io/badge/skills-49%20zero--bloat-3b82f6?style=flat-square)](SKILLS.md)
[![Agents](https://img.shields.io/badge/agents-1%20orchestrator%20%2B%206%20specialists-8b5cf6?style=flat-square)](#the-7-agents)
[![Commands](https://img.shields.io/badge/commands-28%20workflows-06b6d4?style=flat-square)](#slash-commands--workflows)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey?style=flat-square)](#installation)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

</div>

<p align="center">
  <a href="#why-horus-exists">Why Horus</a> ·
  <a href="#60-second-quickstart">Quickstart</a> ·
  <a href="#architecture--execution-engine">Architecture</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#4-layer-memory-context--knowledge-graph">4-Layer Memory</a> ·
  <a href="#the-7-agents">Agents</a> ·
  <a href="#slash-commands--workflows">Commands</a> ·
  <a href="#the-49-skills">Skills</a> ·
  <a href="#tooling--scripts">Tooling</a> ·
  <a href="#configuration--verification">Config & Verify</a>
</p>

---

## 60-Second Quickstart

1. **Install one harness first** (omit `-Profile` for the full 49-skill set; `minimal` is the recommended first run):
```powershell
# Windows — OpenCode, minimal core profile
.\install.ps1 -Mode global -Harness opencode -Profile minimal
```
```bash
# Linux / macOS
bash install.sh global --harness opencode --profile minimal
```
2. **Check the install** — doctor prints `PASS`/`WARN`/`FAIL` with the exact fix for every finding:
```bash
python scripts/doctor.py
```
3. **Open any project in OpenCode and run `/horus-init`.** Expect kickoff questions (execution mode, per-subagent models, Graphify index), then `plan.py init` creates `task_plan.md`. Profiles: `minimal` (core safety set) · `web` · `systems` · `full` (default, historical behaviour) — agents/commands/context-mode always install in full; only skills are filtered. Full options: [Installation](#installation).

### When to use Horus / when not to

| ✅ Use Horus when | ⛔ Skip Horus when |
| :--- | :--- |
| Multi-file features/refactors that benefit from parallel disjoint workers + proof | One-line fixes or throwaway prototypes you will delete (overhead > task) |
| Legacy/binary work needing spec-first resurrection or audits | The workspace is untrusted — skills are executable instructions (see [docs/security.md](docs/security.md)) |
| You want every "done" backed by a re-runnable command + SHA-256 evidence | You need a guaranteed-capped token bill (waves/subagents multiply calls by design) |

---

## Why Horus Exists

Most coding-agent setups break down in the same predictable ways: they write code before locking requirements, check off tasks without proof, burn context re-reading raw files, overwrite each other in parallel runs, or bloat the system prompt with dozens of overlapping skills.

Horus makes those failure modes structurally hard — across **OpenCode (V1/V2)**, **Google Antigravity (IDE & `agy` CLI)**, and **DeepSeek Harness Desktop App (`dsh`)**:

| Failure Mode | How Horus Prevents It |
| :--- | :--- |
| **Code before specs** | Adaptive kickoff gate + `vibe-grill` / `brainstorming` locks `PRD.md` and vertical slices before editing |
| **Hand-ticked "done"** | `plan.py done <id> --run "<cmd>"` requires exit code `0` and writes SHA-256 / log proofs to `evidence/`; hand-edited `[x]` fails `plan.py verify` as `UNPROVEN` |
| **Checks that prove nothing** | No-op commands are refused, a backticked `accept:` pins the command, and `[T3]` tasks need a hypothesis plus two different passing checks (`autonomous-critical-thinking`) |
| **Context window drift & bloat** | 4-layer stack: `graphify` AST queries + `horus-context-mode` SQLite FTS5 sandbox + `horus-memory` wiki + `HANDOFF.md` |
| **Parallel edit collisions** | Every wave task declares `OWNED_FILES`; only strictly disjoint file sets execute concurrently |
| **Skill catalog bloat & overlap** | Hard mechanical cap enforced by `validate_horus.py`: every skill description ≤ 150 chars (`5,137` chars total across 49 skills), **0** duplicate sub-playbooks |
| **Sycophantic self-review** | Read-only `reviewer` runs deterministic linters/typecheckers/tests (`mypy`, `ruff`, `bandit`, `semgrep`, `pytest`, `tsc`, `playwright`) and returns `PASS`/`FAIL` with `file:line` evidence |
| **Bureaucratic friction on simple tasks** | Smart autonomy executes clear, scoped existing-repo tasks directly and reserves interactive polls for greenfield kickoffs, architectural forks, and destructive actions |

---

## Architecture & Execution Engine

```mermaid
flowchart TD
    U([User Request]) --> H["horus<br/><i>primary orchestrator</i>"]
    H <-->|"native interactive polls"| P(["Clickable choice cards"])
    H --> G{Scope & Risk Gate}

    G -->|Greenfield Production / MVP| V["vibe-grill → PRD.md<br/>vibe-spec-plan → IMPLEMENTATION_PLAN.md"]
    G -->|Open-ended feature| B["brainstorming"]
    G -->|Clear existing-repo task| W

    V --> W["DAG Wave Scheduler<br/>plan.py start + OWNED_FILES locks"]
    B --> W

    W --> A["architect (read-only)"]
    W --> CE["c-engineer (C17/23, C++20/Win32)"]
    W --> WE["web-engineer (React/Next/Supabase)"]
    W --> UI["ui-gui-engineer (Win32/D2D, Web UI)"]
    W --> RE["re-analyst (Ghidra/IDA, read-only)"]

    A --> R{{"reviewer (read-only)<br/>deterministic verifiers"}}
    CE --> R
    WE --> R
    UI --> R
    RE --> R

    R -->|"FAIL (max 3 escalating retries)"| W
    R -->|"PASS"| E[("plan.py done --run<br/>evidence/ proof")]
    E --> H
```

### Adaptive Pipeline Routing

Horus picks the smallest pipeline that satisfies the request — `TRIVIAL` (≤ 1 file), `STANDARD`, `REVERSE-ENGINEERING`, `WEB`, `CORE + UI`, or `AUDIT / HARDENING` — and escalates reviewer failures through a 3-attempt circuit breaker (fix at `file:line` → refresh context and challenge the hypothesis → block & poll). Full routing table and retry protocol: [docs/architecture.md](docs/architecture.md).

---

## Installation

**Requirements:** Python 3.10+ (zero third-party dependencies for Horus scripts; CI-tested on 3.10–3.15), PowerShell 5.1+ or Bash, and Node.js 22.5+ (only if enabling `horus-context-mode` MCP's built-in `node:sqlite`; pinned via `engines` in `.opencode/context-mode/package.json`).

**Install profiles** (`-Profile` in PowerShell / `--profile` in Bash, default `full` = historical all-49-skills behaviour): `minimal` (12 core skills: evidence gates, orchestration, memory/context, safety), `web` (minimal + web/design/browser stack), `systems` (minimal + C/C++/Win32, RE and security stack). Agents, commands, context-mode and dashboard always install in full — only the skills set is filtered, and the choice is recorded in `horus-manifest.json` (`profile`, `harness`, `mode`, `installed_at`) which the validator and `doctor.py` understand. Recommended first run: a single harness with `-Profile minimal`, then widen.

### Standalone Global Install (Recommended — Works for EVERY App)

Install Horus **once** and have every skill, agent, workflow, hook template, MCP server, and Python script resolve standalone from **any project or empty workspace** across **OpenCode**, **Google Antigravity (IDE & CLI)**, and **DeepSeek Harness Desktop App (`dsh`)**:

```powershell
# Windows PowerShell — install standalone globally for ALL 3 apps
.\install.ps1 -Mode global -Harness all -ApplyDshProfiles
```

```bash
# Linux / macOS — install standalone globally for ALL 3 apps
bash install.sh global --harness all --apply-dsh-profiles
```

You can also target a single app (`-Harness opencode`, `-Harness antigravity`, or `-Harness dsh`):

```powershell
.\install.ps1 -Mode global -Harness opencode
.\install.ps1 -Mode global -Harness antigravity
.\install.ps1 -Mode global -Harness dsh -ApplyDshProfiles
```

### Per-Project Install (Single Repository)

```powershell
# Windows PowerShell (OpenCode default, or pass -Harness antigravity | dsh | all)
.\install.ps1 -Mode project -TargetDir "C:\path\to\your\repo"
.\install.ps1 -Mode project -TargetDir "C:\path\to\your\repo" -Harness all
```

```bash
# Linux / macOS
bash install.sh project /path/to/your/repo
bash install.sh project /path/to/your/repo --harness all
```

### Multi-Harness Layout Matrix

Horus maintains a **single canonical source of truth** in `.opencode/` and adapts paths, frontmatter, and MCP configs automatically via `scripts/install_harness.py`:

| Harness | Standalone Global Layout | Per-Project Layout | Rules & MCP Integration |
| :--- | :--- | :--- | :--- |
| **OpenCode (V1/V2)** | `~/.config/opencode/{agents,skills,commands,context-mode,scripts}` | `.opencode/{agents,skills,commands,context-mode}` | Strict `opencode.json` (global) / `opencode.jsonc` (project) + `AGENTS.md` |
| **Google Antigravity** | `~/.gemini/config/{skills,workflows,rules,agents,context-mode,scripts}` | `.agents/{skills,workflows,rules,agents,context-mode}` | Marked `<!-- HORUS:BEGIN -->` block in `~/.gemini/GEMINI.md` (or project `GEMINI.md`) + non-destructive merge into **both** `~/.gemini/config/mcp_config.json` & `~/.gemini/antigravity/mcp_config.json` |
| **DeepSeek Harness (`dsh`)** | `$DSH_HOME/skills/` + `$DSH_HOME/horus/{agents,commands,context-mode,scripts}` | `skills/` + `.dsh/{agents,commands,context-mode}` | Marked block in `$DSH_HOME/AGENTS.md` (or project `AGENTS.md`) + validated `@deepseek-ai/dsh-mcp-client` Cordis YAML patch (`cordis.patch.yml`, auto-wired into existing profiles with `-ApplyDshProfiles`) |

> **Upgrading safely:** Installs overlay your existing folders and never delete files. A file that differs from the incoming one is first copied to `horus-backup/<timestamp>/` next to the install. A kept `AGENTS.md` from an older release lacks the always-on rules, so copy the new one over it. Symlinked files and folders are never written through: the installer warns and skips them, and validation reports what is missing. Pass `-ForceConfig` / `--force-config` only when you want to overwrite existing `AGENTS.md` or `opencode.jsonc` (saves a `.bak` backup first). If you use `ai-memory`, upgrade OpenCode globally **without** `-ForceConfig` so your global `opencode.json` MCP entries stay intact.

### Optional Companion Tools

```bash
# 1. Local AST knowledge graph + optional graphify-mcp server
uv tool install --upgrade "graphifyy[mcp]"

# 2. Cross-session / cross-project Markdown wiki memory daemon (ai-memory)
# Linux / macOS:
curl -fsSL https://github.com/akitaonrails/ai-memory/releases/latest/download/install.sh | sh
# Windows (PowerShell):
# irm https://github.com/akitaonrails/ai-memory/releases/latest/download/install.ps1 | iex
ai-memory setup --yes --agent opencode2        # OpenCode V2 (--agent opencode for V1)
ai-memory setup --yes --agent antigravity-cli  # Google Antigravity CLI/IDE
ai-memory install-mcp --client dsh             # DeepSeek Harness (prints Cordis YAML patch)

# 4. Playwright browser verification for webapp-testing
pip install playwright && python -m playwright install chromium
```

---

## 4-Layer Memory, Context & Knowledge Graph

Horus separates code topology, cross-session memory, ephemeral log sandboxing, and execution proofs into **four strictly non-overlapping layers**:

| Layer | Skill / Engine | Responsibility | Storage & Concurrency |
| :--- | :--- | :--- | :--- |
| **1. Codebase Topology** | `graphify` (`graphifyy` v0.9.115) | Static AST graph: symbols, callers, god nodes, shortest paths, blast radius | `<repo>/graphify-out/graph.json` (per-repo, 0 LLM tokens via `--code-only`) |
| **2. Cross-Session Memory** | `horus-memory` (`ai-memory`) | Cross-session, cross-project & cross-agent durable Markdown wiki, decisions, gotchas, handoffs, inbox | `~/.local/share/ai-memory/` (git-backed wiki + `127.0.0.1:49374` Rust daemon) |
| **3. Output Sandbox** | `horus-context-mode` | SQLite FTS5 (BM25 + Trigram RRF) & sandboxed `ctx_execute` to keep huge logs/dumps out of context | `~/.horus-context-mode/context.db` (`WAL` + 5s `busy_timeout`, safe across all 3 apps) |
| **4. Execution Proof** | `planning-with-evidence` (`plan.py`) | Current repo DAG wave plan, file locks, SHA-256/command proof logs, and `HANDOFF.md` | `<repo>/task_plan.md`, `evidence/`, `HANDOFF.md` |

### `horus-memory` (`ai-memory`) + `graphify` Best-of-Both Setup

**Keep both** — they solve orthogonal problems with zero port/storage/hook/MCP conflicts: `ai-memory` always-on via plugin+MCP (consolidate its generated skills into the single `horus-memory` entry point), `graphify` CLI-first for 0 extra MCP tokens per turn, and never `graphify opencode install` (its first-command reminder pollutes tool capture). Full setup notes: [docs/memory-stack.md](docs/memory-stack.md).

---

## The 7 Agents

| Agent | Role | Step Budget | Writes? |
| :--- | :--- | :---: | :---: |
| **`horus`** | Primary orchestrator: first-principles planning, parallel waves, native polls, proof gates, escalations | Primary | Coordinates |
| **`architect`** | Systems, web, cloud & UI architect: Graphify mapping, frozen contracts, disjoint DAG plans | 25 | Read-only |
| **`c-engineer`** | Modern C17/C23 and C++20/Win32 systems engineering, zero-UB, ABI `static_assert` checks | 40 | Owned files |
| **`ui-gui-engineer`** | Win32/Direct2D, Dear ImGui, GTK4, SDL3, Clay, and accessible modern web UI craft | 40 | Owned files |
| **`web-engineer`** | React/Next.js, Supabase/Postgres, `speed-engineer`, Playwright browser-verified delivery | 40 | Owned files |
| **`re-analyst`** | Ghidra/IDA binary analysis into VA/RVA-grounded specs and golden test vectors | 30 | Read-only |
| **`reviewer`** | Adversarial spec, security, memory-safety, ABI, file-lock, and deterministic linter/test audit | 25 | Read-only |

No agent ships a hardcoded `model:`. Models are inherited from your active session or assigned per subagent in `.horus/STATE.md` during kickoff.

---

## Slash Commands & Workflows

Available as `/command` in OpenCode, `.agents/workflows/` in Antigravity, and `.dsh/commands/` in DeepSeek Harness:

| Command | Purpose |
| :--- | :--- |
| `/horus-init` | Kickoff wizard: execution mode, lifecycle tier, per-subagent models, Graphify index, `plan.py init` |
| `/horus-status` | Compact progress report: `plan.py verify` audit, active wave, git status |
| `/horus-resume` | Cold-start or post-compaction recovery from `HANDOFF.md`, `task_plan.md`, and `.horus/STATE.md` |
| `/horus-review` | Adversarial read-only review + deterministic verifiers + anti-test-theater audit |
| `/rigor` | Run or audit work with risk tiers, checks that can fail, and a proved / not-proved report |
| `/vibe` | Enter the 7-stage Vibe Engineering Playbook (EN & AR templates + handbooks) |
| `/graphify` | Official Graphify v0.9.115 AST knowledge graph build, query, path, explain, update & wiki |
| `/browser` | Drive `horus-browser` Rust CLI (CDP/BiDi, `@eN` snapshots, `axe` a11y, dogfood QA, WebMCP, Electron) |
| `/re` | Unified `horusrea`: Lane 1 zero-MCP CLI RE (24 targets) + Lane 2 byte-exact matching decomp (`Horus-Decompiler`) |
| `/diagnose` | 6-phase hard-bug & perf diagnosis loop (tight red repro, delta minimisation, 3–5 hypotheses, `[DEBUG-xxxx]` probes) |
| `/humanize` | Write or rewrite human-sounding prose (`anti-ai-slop-writing` + `check_slop.py` linter, EN/AR banlists) |
| `/deslop` | Minimal-delta code cleanup (`anti-ai-slop-writing` Lane 2 + `check_code_slop.py`: inline 1-use helpers, reachable errors) |
| `/figma` | Official Figma MCP hub (20 playbooks: design-to-code, canvas writes, FigJam, Slides, Code Connect, motion) |
| `/diagram` | Editorial HTML+SVG diagrams (`diagram-design`, 52 types, `.drawio`/Mermaid/Excalidraw/PlantUML import, SVG/PNG/PDF export) |
| `/ocr-review` | Cross-model AI code review (`ocr` native, LLM-free delegate 65+ language rules, GitHub PR `review_pr.py`, SARIF) |
| `/modernize` | Scan & modernize legacy HTML/CSS/JS patterns with Google Chrome Modern Web Guidance + Baseline fallbacks |
| `/portfolio` | Launch the upgraded local multi-project Horus + TaskMasterProMax portfolio dashboard (`127.0.0.1:8917`) |
| `/reach` | Read-only multi-platform web/content CLI & MCP (`agent-reach`: YouTube subtitles, Reddit, X, GitHub, Bilibili, V2EX) |
| `/horus-context` | Horus Context Mode token-savings stats (`ctx_stats`), `ctx_doctor`, JIT FTS5 search, or dashboard |
| `/horus-memory` | Cross-session/cross-project `ai-memory` wiki retrieval, durable pages, handoffs, inbox & lint |
| `/horus-foundry` | Launch, dry-run, or inspect Linear-orchestrated parallel background worktree workers |
| `/horus-todo` | Git-tracked `.todo.md` checklist, 1-click AI Requirement Analysis, `plan.py` promote, or live sidebar |
| `/design` | Design Engineering 24-playbook suite (animations, gestures, `break-ui`, Stageshow, Design Hillclimb, Swift) |
| `/hillclimb` | Blind multi-model screenshot council review & reversible UI hillclimb (OpenCode Desktop App native, `delegate-skills`, or `--manual`) |
| `/enhance` | Bilingual AR/EN Prompt Enhancer in Prompt-Only Mode (copy-ready English prompt without executing; also always-on by default in `horus` on every message) |
| `/craft` | Engineering Craft 18-playbook suite (deep modules, domain modeling, wayfinder, PR/triage/retro, bug diagnosis) |
| `/partner` | Senior Engineering Partner: `AUDIT:` report-first audit, Tier 0–2 rigor ladder, Cloud/K8s/Terraform/SRE/DR & toolchains |
| `/security` | Defensive AppSec, OWASP/API/Auth/RLS, C/C++ mitigations & CI/CD supply-chain hardening audit |

---

## The 49 Skills

All 49 top-level skills enforce a strict **≤ 150-character description budget** (`5,137` chars total, `0` overlapping sub-playbooks). Heavy suites use **progressive disclosure** so only the exact reference handbook needed is ever loaded into context. Full upstream provenance lives in [SKILLS.md](SKILLS.md).

<details>
<summary><b>Orchestration, Memory, Reach, Security & Systems (18 skills)</b></summary>

| Skill | Use It For |
| :--- | :--- |
| `subagent-driven-dev` | DAG wave scheduling, `OWNED_FILES` write locks, Dispatch/Result envelopes, 3-retry circuit breaker |
| `planning-with-evidence` | Mechanical `plan.py` progress tracking, SHA-256/command proofs, `HANDOFF.md` |
| `anti-hallucination-harness` | Evidence-backed claims, signal-only output, honest blockers |
| `autonomous-critical-thinking` | **ALWAYS ON**: risk tiers, checks that can fail, proved / not-proved report; full playbook for high-stakes or unattended work |
| `graphify` | Official Graphify v0.9.115 OpenCode skill + 8 references (AST graph, query/path/explain, wiki, MCP) |
| `horus-context-mode` | SQLite FTS5 (BM25 + Trigram RRF) & sandboxed `ctx_execute` MCP server + local dashboard |
| `horus-memory` | Cross-session/cross-project Markdown wiki memory (`ai-memory` 5 handbooks + OpenCode/Antigravity/DSH hooks) |
| `horus-next-steps` | State-aware 1-click follow-up polls after substantive waves (primary agent only) |
| `horus-foundry` | Linear-orchestrated parallel background worktree pods (`--runner opencode\|antigravity\|dsh`) |
| `horus-todo` | Git-tracked `.todo.md` checklist with AI Requirement Analysis, `plan.py` promoter & live sidebar UI |
| `agent-reach` | Read-only multi-platform web/content CLI & MCP (YouTube subtitles, GitHub, Reddit, X, Bilibili, Xiaohongshu, LinkedIn, V2EX) |
| `security-audit` | Defensive AppSec, OWASP/API/Auth, C/C++ mitigations & CI/CD hardening (CWE-grounded) |
| `agent-architecture-reference` | 17-chapter bilingual (EN/ZH) coding-agent architecture reference (queried via `ctx_search`) |
| `horusrea` | Unified CLI RE (24 targets, no MCP) + byte-exact matching decomp (`Horus-Decompiler`, 20 arch/compiler guides) |
| `cpp20-win32-re` | PE32/PE32+ analysis into clean C++20 `_WIN64` with ABI `static_assert` checks |
| `modern-c-mastery` | C11/17/23 UB elimination, arenas, strict warnings, sanitizers |
| `native-gui-architecture` | Per-Monitor DPI v2, 120 fps rendering, Win32/Direct2D/ImGui/GTK4/SDL3/Clay, threading |
| `ui-ux-design-systems` | Spatial grids, OKLCH semantic tokens, WCAG/APCA contrast + Audit, Document & Extend modes |

</details>

<details>
<summary><b>Vibe Engineering Playbook (6 skills + 4 templates + 8 EN/AR handbooks)</b></summary>

| Skill | Stage |
| :--- | :--- |
| `vibe` | Master router across all 7 stages |
| `vibe-grill` | Socratic requirements interview → `PRD.md` |
| `vibe-spec-plan` | Edge-case matrix → phased `IMPLEMENTATION_PLAN.md` |
| `vibe-scoped-build` | Single-slice diffs, root-cause fixes, clean checkpoints |
| `vibe-critique` | Anti-sycophancy review with confidence scores & receiving feedback |
| `vibe-test-gate` | Anti-test-theater audit + 16-point production launch gate |

Templates (`PRD`, `IMPLEMENTATION_PLAN`, `AGENTS` EN/AR) and bilingual handbooks (`workflow-7-stages`, `checklists`, `anti-patterns`, `prompt-blueprints` EN/AR) live in `.opencode/skills/vibe/`.

</details>

<details>
<summary><b>Web, Data, MCP, Design Engineering & Documents (11 skills)</b></summary>

| Skill | Use It For |
| :--- | :--- |
| `speed-engineer` | Size-tiered (S/M/L) indexes, N+1, pagination, caching, image optimization, skeleton states |
| `anti-ai-slop-writing` | **ALWAYS ON** 2-lane anti-slop: human prose (EN/AR banlist, `check_slop.py`) + minimal idiomatic code (`anti-slop-code.md`, `check_code_slop.py`) |
| `diagram-design` | Editorial HTML+SVG diagrams (52 types, 71 refs, 9 scripts: `.drawio`/Mermaid/Excalidraw/PlantUML import, SVG/PNG/PDF export, `self_check.py`) |
| `figma-mcp` | Official Figma MCP hub (20 progressive-disclosure playbooks: design-to-code, canvas writes, FigJam, Slides, Code Connect) |
| `horus-browser` | Hardened Rust browser CLI (CDP/BiDi, `@eN` snapshots, auth vault, WebMCP, `axe` a11y, dogfood, Electron) |
| `open-code-review` | Alibaba OpenCodeReview (`ocr`): cross-model review, LLM-free 65-lang delegate, GitHub PRs, SARIF, V1/V2 plugin |
| `modern-web-guidance` | Google Chrome/MDN native HTML/CSS/JS APIs, Baseline fallbacks, `legacy-scan` & offline cheatsheet |
| `vercel-react-best-practices` | Full v1.0.0 React/Next.js waterfall & bundle optimization (70 rules) |
| `supabase-postgres-best-practices` | Full v1.1.1 schema, RLS, indexing, locking & connection management (31 rules) |
| `frontend-design` | Distinctive, non-generic visual direction & typography |
| `design-engineering` | 24 Design Engineering playbooks (motion, choreography, gestures, `break-ui`, Stageshow kit, `design-hillclimb` multi-model council, Swift) + 2 cheatsheets |
| `webapp-testing` | Real-browser Playwright verification, screenshots, console & assertion gates |
| `mcp-builder` | Building high-quality TypeScript & Python MCP servers |
| `pdf` / `docx` / `xlsx` / `pptx` | Full document, spreadsheet, presentation & PDF engineering + validation scripts |

</details>

<details>
<summary><b>Engineering Discipline & Production Standards (8 skills)</b></summary>

| Skill | Use It For |
| :--- | :--- |
| `brainstorming` | Full Superpowers v7.0.2 design exploration + visual companion |
| `test-driven-development` | Iron-law RED → GREEN → REFACTOR + `writing-good-tests.md` |
| `systematic-debugging` | Root-cause tracing, defense-in-depth, condition-based waiting, `find-polluter.sh` |
| `using-git-worktrees` | Clean isolated worktree workflows |
| `finishing-a-development-branch` | Verified branch integration, PR, or cleanup |
| `writing-skills` | Skill authoring, bulletproofing, and catalog discipline |
| `engineering-craft` | 18 curated playbooks (deep modules, domain modeling, wayfinder, PR/triage/retro, bug diagnosis, pre-commit) |
| `senior-engineering-partner` | Phase-aware Tier 0–2 rigor ladder, `AUDIT:` report-first mode, 39 unique Cloud/K8s/Terraform/SRE/DR/BC/compliance/toolchain refs + 5 scripts |

</details>

---

## Tooling & Scripts

### Evidence Gates (`plan.py`)
```bash
python .opencode/skills/planning-with-evidence/scripts/plan.py init
python .opencode/skills/planning-with-evidence/scripts/plan.py start T1.1 --hypothesis "race between check and insert"
python .opencode/skills/planning-with-evidence/scripts/plan.py done  T1.1 --run "pytest -q" --proved "..." --not-proved "..."
python .opencode/skills/planning-with-evidence/scripts/plan.py decide "keep SQLite" --why "single writer"
python .opencode/skills/planning-with-evidence/scripts/plan.py verify --rerun
python .opencode/skills/planning-with-evidence/scripts/plan.py handoff --note "next: wire auth middleware"
```

### Parallel Background Pods (`horus_foundry.py`)
Zero-dependency Linear GraphQL orchestrator with isolated `git worktree` per ticket and multi-harness runner support (`--runner opencode|antigravity|dsh`):
```bash
python scripts/horus_foundry.py status
python scripts/horus_foundry.py run --workers 3 --runner opencode --once --dry-run
```
Merge modes: `pr` opens a pull request; `merge` and `auto` merge locally with `git merge --no-ff` and never push.

### Git-Tracked Todo & Live Sidebar (`horus_todo.py`)
```bash
python scripts/horus_todo.py add "Wire OAuth callback" --note "verify PKCE state"
python scripts/horus_todo.py promote --to task_plan.md
python scripts/horus_todo.py serve --port 4178
```

### OpenCode DB Repair (`migrate-opencode-db.py`)
Safely repairs a locked or V2→V1 mismatched `opencode.db` with dynamic column intersection, automatic backups, and `--dry-run`. Windows shortcut: `finish-db-migration.ps1` (repo root) wraps it with a running-app check — close OpenCode fully, then run it; safe to re-run.

---

## Troubleshooting (short version)

Run `python scripts/doctor.py` first — it names the exact fix for every finding. The frequent ones:

| Symptom | Fix |
| :--- | :--- |
| Doctor `FAIL node` | Upgrade Node.js to ≥ 22.5 (context-mode `node:sqlite`), or ignore if you don't use context-mode |
| `opencode.db` locked / migration stalls | Close OpenCode completely, then `finish-db-migration.ps1` (backs up first) |
| Validator: missing Vibe/Graphify references after a non-`full` profile install | Expected — those suites aren't in `minimal`/`systems`; reinstall `--profile full` if you need them |
| Proof command fails on a spaced Python path (`'C:\Users\<Name>' is not recognized`) | Quote the executable in `--run` strings: `"C:\\...\\python.exe" -c "..."` (tests already do) |

Deeper runbook: [docs/troubleshooting.md](docs/troubleshooting.md) · Security model: [docs/security.md](docs/security.md) · Reporting: [SECURITY.md](SECURITY.md).

---

## Configuration & Verification

### Repository Structure
```text
horus-super-agent/
├─ AGENTS.md                       # Frontier reasoning, parallel-first & 4-layer memory rules
├─ opencode.jsonc                  # OpenCode V2 config (permissions array + MCP)
├─ opencode.v1.json                # OpenCode V1 config (permission map + MCP)
├─ install.ps1 / install.sh        # Project & standalone global installers (OpenCode, Antigravity, DSH, All)
├─ finish-db-migration.ps1         # One-shot friendly wrapper: finish a pending OpenCode DB migration (see Tooling)
├─ adapters/
│  ├─ antigravity/mcp_config.json  # Google Antigravity MCP template
│  └─ dsh/cordis.patch.yml         # DeepSeek Harness Desktop App Cordis YAML MCP patch template
├─ assets/
│  └─ horus-hero.jpg               # README hero banner
├─ .opencode/                      # Single canonical source of truth
│  ├─ agents/                      # horus + 6 specialist subagents
│  ├─ commands/                    # 28 slash commands / workflows
│  ├─ dashboard/                   # Multi-project local portfolio console (Node 22+, zero deps)
│  ├─ context-mode/                # Horus Context Mode SQLite FTS5 MCP server + dashboard
│  └─ skills/                      # 49 zero-bloat skills (progressive-disclosure hubs)
├─ scripts/
│  ├─ validate_horus.py            # Tri-harness auto-detecting integrity validator
│  ├─ install_harness.py           # Antigravity & DeepSeek Harness adapter + global path resolver
│  ├─ horus_foundry.py             # Linear-orchestrated parallel worktree workers (opencode/agy/dsh)
│  ├─ horus_todo.py                # Git-tracked .todo.md checklist + live local sidebar
│  ├─ sync_upstream.py             # Upstream skill sync with customized-skill protection
│  ├─ migrate-opencode-db.py       # Safe OpenCode SQLite schema migration helper
│  ├─ gen_skills_index.py          # Drift guard: README skill counts/chars vs the tree (--check in CI)
│  ├─ benchmark_catalog.py         # Regenerates docs/BENCHMARKS.md from live measurements
│  ├─ doctor.py                    # PASS/WARN/FAIL install & runtime diagnostics with exact fixes
│  └─ bump_version.py              # VERSION single-source-of-truth bump + drift check (--check in CI)
├─ docs/                             # architecture.md · memory-stack.md · troubleshooting.md · security.md · BENCHMARKS.md
└─ tests/
   ├─ test_horus.py                # Integrity & multi-harness install tests
   ├─ test_gates.py                # Behaviour tests: evidence gates, installer safety, servers, context store
   └─ test_tooling.py              # Doctor, install profiles, version-bump & CI-config guards
```

### Verify & Test
```bash
# Test dependencies (CI installs these exact pins from requirements-dev.txt)
python -m pip install -r requirements-dev.txt

# Diagnose install/runtime state first (PASS/WARN/FAIL with exact fixes)
python scripts/doctor.py

# Auto-detect and validate installed harness(es) (OpenCode, Antigravity, DSH, or all)
python scripts/validate_horus.py

# Guard README skill counts / description-char claims and VERSION consistency (also in CI)
python scripts/gen_skills_index.py --check
python scripts/bump_version.py --check

# Regenerate measured catalog benchmarks (docs/BENCHMARKS.md)
python scripts/benchmark_catalog.py

# Run the full suite (zero __pycache__)
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v

# Lint first-party scripts
python -m ruff check scripts tests
```

### Platform Support Matrix

| Capability | Windows | Linux | macOS |
| :--- | :--- | :--- | :--- |
| Core scripts (`plan.py`, `horus_todo.py`, validators) | Tested (CI `windows-latest`) | Tested (CI `ubuntu-latest`) | Same code paths as Linux |
| POSIX process-group behaviours | Skipped by design in tests (`skipIf os.name == "nt"`) | Tested | Tested via Linux paths |
| Bash installer (`install.sh`) | Use `install.ps1` | Tested | Supported (same script) |
| `horus-context-mode` MCP (`node:sqlite`) | Node 22.5+ | Node 22.5+ | Node 22.5+ |
| Python versions | 3.10–3.15 (CI matrix) | 3.10–3.15 (CI matrix) | Untested in CI; same stdlib code |

### OpenCode V2 vs V1
- **V2 (default):** `opencode.jsonc` and `.opencode/agents/*.md` use the `permissions` array.
- **V1:** Install with `--opencode-v1` (PowerShell: `-OpencodeV1`). It installs `opencode.v1.json` as `opencode.json` and converts agent frontmatter to the `permission:` map. Skills and commands are identical in both.

---

## Contributing

- **Adding a skill:** Follow `writing-skills`, keep frontmatter `name:` equal to the directory name, keep `description:` ≤ 150 chars, ensure zero sub-playbook collisions, then run `python scripts/validate_horus.py` and `python -m unittest discover -s tests`.
- **Syncing upstream skills:** Preview with `python scripts/sync_upstream.py --dry-run` (Horus-customized skills are protected unless `--force-customized` is passed).
- **Changing harness rules:** Update `AGENTS.md` and `CHANGELOG.md` in the same commit, then validate.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full conventions. CI and lint config live in [ci.yml](.github/workflows/ci.yml) and [ruff.toml](ruff.toml).

## Credits

Built for [OpenCode](https://opencode.ai), Google Antigravity, and [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness), and shaped by
[`dsh-superagent-prototype`](https://github.com/deepseek-ai/dsh-superagent-prototype),
[`vibe-engineering-playbook`](https://github.com/abduallahJamal/vibe-engineering-playbook),
[`superpowers`](https://github.com/obra/superpowers),
[`graphify`](https://github.com/Graphify-Labs/graphify),
[`ai-memory`](https://github.com/akitaonrails/ai-memory),
[`senior-engineering-partner`](https://github.com/bjgreenberg/senior-engineering-partner),
[`anthropics/skills`](https://github.com/anthropics/skills),
[`vercel-labs/agent-skills`](https://github.com/vercel-labs/agent-skills),
[`supabase/agent-skills`](https://github.com/supabase/agent-skills),
[`emilkowalski/skills`](https://github.com/emilkowalski/skills),
[`mattpocock/skills`](https://github.com/mattpocock/skills),
[`antigravity-plugin-context-mode`](https://github.com/Domush/antigravity-plugin-context-mode), and
[`foundry`](https://github.com/leixusam/foundry), and
[`Agent-Reach`](https://github.com/Panniantong/Agent-Reach).

## License

[MIT](LICENSE)
