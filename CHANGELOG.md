## [Unreleased]

## [0.12.1] - 2026-12-22

### Fixed
- The prompt enhancer rule is now written into the Antigravity and DeepSeek Harness pointer files, and no longer depends on the session being named `horus`.

### Changed
- `plan.py` also refuses disguised no-op proofs such as `(true)`, `true && true`, `test 1 = 1`, `node -e 0` and `python -c "pass"`.
- C++ and TS/JS code-style guides are applied by the engineer and reviewer agents; C++ headers are `.h`.

### Added
- 18 CheckPickerUpper guides (MIT) under `engineering-craft/references/checkpickerupper/`, run with `/craft <name>`. No new skills, commands or agents.

## [0.12.0] - 2026-12-15

### Fixed
- Proof-command tests broke on machines whose Python path contains a space (e.g. `C:\Users\<Name With Spaces>\...`): the `--run` strings embedded `sys.executable` unquoted, so `plan.py`'s shell execution split the path and every evidence-gated test failed. Tests now quote the executable; verified on Python 3.15/Windows.
- CI matrix widened to Python 3.10–3.15 (was 3.10–3.12) and test/lint dependencies pinned (`pyyaml==6.0.4`, `ruff==0.17.6`) so results are reproducible.
- The `/hillclimb` council tests aborted on Windows with `Assertion failed: ncrypto::CSPRNG(nullptr, 0)`. Node 24 needs `SystemRoot` to initialise its CSPRNG, and the test sandbox passed only `PATH`/`HOME`/`USERPROFILE` to prove `OPENCODE_CONFIG` is stripped. The sandbox now forwards that one variable; the strip assertion is unchanged.

### Changed
- **Version strings single-sourced.** `bump_version.py` now also rewrites `.opencode/agents/horus.md` and fails `--check` when it lags `VERSION`, and `install.ps1` / `install.sh` read `VERSION` for their "Installed Horus vX" banner instead of hardcoding it. Three release-time edit sites are gone.

### Added
- **Always-On Prompt Enhancer (AR/EN) + `/enhance` (zero catalog bloat, 49 skills = `5,137` / `5,200` chars, 28 commands):** Default every-message bilingual Arabic/English prompt enhancement wired into primary `horus` (`.opencode/agents/horus.md`) and `AGENTS.md` (propagated automatically to OpenCode, Antigravity `rules/horus.md`, and DSH `AGENTS.md` across all 4 install profiles via `brainstorming/references/prompt-enhancer-ar-en.md`). Shows the upgraded copy-ready English prompt block + brief improvements/assumptions in the user's language and executes immediately; supports Prompt-Only Mode via `/enhance` or explicit prompt-writing requests without executing inner tasks, while keeping specialist subagents on strict Dispatch/Result Envelopes.
- **`design-hillclimb` + `/hillclimb` (zero-bloat Playbook #24 in `design-engineering`, 49 skills = `5,137` / `5,200` chars, 28 commands):** Blind multi-model screenshot council for UI reviews and reversible hillclimbing (`amElnagdy/design-hillclimb`, MIT), upgraded for full OpenCode Desktop App compatibility: native `opencode run` judge engine (`--judges alias=provider/model`, `--variant high`, `--archived` to keep Desktop App session lists clean, inline read-only `OPENCODE_CONFIG_CONTENT` with `instructions: []`, `horus-context-mode` MCP disabled, explicit read-only tool denies, and post-run `git status --porcelain` tamper checks), native OpenCode `question` polls, `horus-browser`/`webapp-testing` capture bridge, expanded tri-harness `delegate-skills` discovery, `--manual` fallback, and cross-platform fixes (BOM-safe JSON/brief parsing, OS-neutral capture fingerprints, hook/GPG-safe git prep, timeout process-tree cleanup).
- `SECURITY.md` (supported versions + private vulnerability reporting via GitHub Security Advisories).
- `.github/dependabot.yml` (GitHub Actions + context-mode npm), issue templates (bug/feature), and a PR template with the proof checklist.
- `README.ar.md` — Arabic mirror of the main README.
- `scripts/gen_skills_index.py --check` in CI: guards README skill count / description-char claims against drift from the tree.
- `scripts/benchmark_catalog.py` + `docs/BENCHMARKS.md`: measured catalog numbers (49 skills, 5,137 description chars verified) regenerated on demand.
- `scripts/doctor.py`: PASS/WARN/FAIL diagnostics (Python/Node/git, harness layouts project+global, manifest/profile sanity, context-mode entries, optional tools) with exact fix hints and `--json` output.
- Install profiles (`-Profile` / `--profile`: `full` default, `minimal`, `web`, `systems`) filtering skills only; agents/commands/context-mode always install in full. Manifest now records `profile`, `harness`, `mode`, `installed_at`; validator enforces known profiles + core-skill presence per profile.
- `VERSION` file as the single version source of truth (read by `install_harness.py` with an embedded fallback) + `scripts/bump_version.py` (`--check` drift guard in CI, `--new-version` to bump VERSION/code/CHANGELOG consistently).
- Docs split: 60-second Quickstart + when-to-use guidance + troubleshooting summary in README; detail moved to `docs/architecture.md`, `docs/memory-stack.md`, `docs/troubleshooting.md`, `docs/security.md` (threat model). Platform support matrix added.
- CI: macOS smoke job, pip cache via pinned `requirements-dev.txt`, Python 3.13–3.15 legs (3.10–3.15 total).
- README: dynamic release-version badge (no more hardcoded hash), platform support matrix, and `finish-db-migration.ps1` documented in the repo structure.

## [0.11.2] - 2026-12-05

### Changed
- **Oversized functions split** in Foundry, the validator, the installers, the todo tool, upstream sync, the database migration and `plan.py done`. The largest function in `scripts/` and `plan.py` is now 61 lines (was 134). Behaviour was compared before and after against recorded scenarios.
- **Repeated rules removed.** `AGENTS.md` is the single home; the `horus` agent prompt (13.4 KB to 9.9 KB) and `anti-hallucination-harness` (3.4 KB to 1.8 KB) now point to it. The agent prompt keeps a one-line `question` crash guard.
- Dead code for an unused `"*"` skill group removed from `sync_upstream.py`.

### Fixed
- Installers kept your own `AGENTS.md`, or one from the previous release, without saying that this release's rules were therefore not loaded. They now warn.
- The todo tool printed a Python traceback when it refused a file, a path or a busy port; it now prints `ERROR: ...`.
- Two upstream syncs in the same second shared a backup folder, nesting one backup inside the other.

### Restored — Release Assets Dropped by the Rewrite
- Reinstated `.github/workflows/ci.yml`, `ruff.toml` and `CONTRIBUTING.md`, which the update deleted from the tree again.
- Re-anchored the `.gitignore` runtime paths to the repo root (`/task_plan.md`, `/findings.md`, `/progress.md`, `/evidence/`, `/.horus/`, `/graphify-out/`).
- Restored the `sys.stdout`/`sys.stderr` UTF-8 reconfigure guard in `scripts/horus_foundry.py`; without it `--help` raises `UnicodeEncodeError` on a cp1252 console.
- Re-applied the README CI badge, the pyyaml and ruff lines in Verify & Test, and the CONTRIBUTING / ci.yml / ruff.toml links.
- Pointed CI at `python -m unittest discover -s tests` so the new `tests/test_gates.py` runs; it was previously excluded while only `tests.test_horus` ran.
- Corrected the README catalog total to the measured `5,139` chars (49 skills, max 127, 61 headroom).

## [0.11.1] - 2026-12-05

### Changed
- **`autonomous-critical-thinking` is always on.** A compact core in `AGENTS.md` §3 applies to every task that changes something or will be relied on; the full playbook loads for T3 and long or unattended T2 work. It reaches OpenCode, Antigravity and DeepSeek Harness. Upgrades keep an old `AGENTS.md`, so copy the new one over it (or use `--force-config`, which also replaces other config files); the installer now says so.
- Resolved instruction clashes: report label is `PROOF:` (subagent `STATUS:` is unchanged), only the primary agent runs `plan.py start/done` or dispatches `reviewer`, `[T3]` changes are reviewed even on the trivial pipeline, and T1-T3 are distinguished from the Tier 0-2 project ladder.

### Fixed
- Installers crashed on Python 3.8 and 3.9 (`Path.write_text(newline=)`), and `plan.py` used a 3.9 method.
- `ctx_search` on a missing file looked like a clean "no matches"; `ctx_batch` now returns exit codes; an unknown `ctx_purge` scope no longer purges the session.
- `plan.py` and the todo tool ignored the first line of files saved with a byte-order mark; a damaged `evidence/index.json` printed a traceback; dependency cycles and unknown dependencies are now reported.
- Foundry no longer cancels a merge you left unfinished.
- Removed unused imports, a constant and a function.

## [0.11.0] - 2026-12-05

### Added
- **`autonomous-critical-thinking` skill + `/rigor`** (49 skills = 5,150 / 5,200 chars, 26 commands). Risk tiers by consequences, intent brief, evidence ladder, checks that can fail, pre-action gate, fresh-context review, proved / not-proved report. Wired into `AGENTS.md`, all agents, and `subagent-driven-dev`.
- **`plan.py` gates:** a backticked `accept:` pins the proof command; no-op commands are refused; `deps:` and `owns:` are enforced; `start --hypothesis/--force`; `done --proved/--not-proved/--override-reason`; `[T3]` tasks need two different passing checks; new `decide` command and `verify --strict`; `next` lists parallel-ready tasks.
- **Installer:** `--harness opencode`, `--opencode-v1` (`-OpencodeV1`), and an install manifest (`horus-manifest.json`) so validation judges only Horus files.
- **Foundry:** working `merge` and `auto` modes (local `git merge --no-ff`, never pushes).
- `tests/test_gates.py`: behaviour tests for the fixes below.

### Fixed
- **Data loss:** installers could delete the user's own files in `.agents/` and global config folders. Installs now overlay, never delete, back up differing files to `horus-backup/`, and do not write through symlinks.
- A project with its own `.agents/` or `.dsh/` folder no longer makes an OpenCode install print `VALIDATION FAILED`.
- Installers no longer rewrite paths inside the user's own Markdown, and leave an invalid `mcp_config.json` untouched.
- `plan.py done --run true` counted as proof, and so did exit-masking forms such as `pytest | tail`. A later failing run now withdraws the claim.
- Context Mode: results leaked across projects, files past the first 50 were silently skipped, purge left data behind, "Lifetime" crashed on resume, and timeouts left grandchild processes running. The database migrates to schema v5 on first use.
- Context Mode dashboard: stored XSS, broken pause toggle, state changes over GET, no Host/Origin checks.
- Todo sidebar: no Host/Origin checks, stale writes overwrote newer files, delete could remove the wrong item.
- Portfolio dashboard: in-progress tasks were hidden; proven tasks are now marked.
- Foundry: ticket text is fenced as untrusted data, errors after claiming move the ticket to Blocked, and failures give a non-zero exit.
- Read-only agents could still run code through Context Mode MCP tools.
- `sync_upstream.py` could replace a short description with one over the 150-character cap.
- Test suite skips cleanly without PyYAML.

### Changed
- Dashboard mutations require `POST` with `Content-Type: application/json`. Reverse proxies need `HORUS_DASHBOARD_ALLOWED_HOSTS`.
- A task whose `accept:` is a single backticked command now rejects any other `--run`.

## [0.10.1] - 2026-12-01

### Changed — Merged `anti-slop-code` into Always-On 2-Lane `anti-ai-slop-writing` (48 Skills = 5,012 / 5,200 chars)
- Consolidated `anti-slop-code` into `.opencode/skills/anti-ai-slop-writing/` as **Lane 2** (`references/anti-slop-code.md` + `scripts/check_code_slop.py`), removing the separate top-level `anti-slop-code` skill (**-1 skill, 188c headroom**, max `113c`).
- Enabled **both** Lane 1 (human prose) and Lane 2 (minimal idiomatic code) **always-on** in `AGENTS.md` (§2, §5, §7) and `.opencode/agents/horus.md` (§0), automatically propagating into OpenCode, Antigravity (`.agents/rules/horus.md` `always_on` + `GEMINI.md`), and DeepSeek Harness (`AGENTS.md`).
- Kept both `/humanize` (Lane 1 prose) and `/deslop` (Lane 2 code) workflows (25 commands total) and updated `c-engineer.md`, `web-engineer.md`, `ui-gui-engineer.md`, `validate_horus.py`, and `tests/test_horus.py` (55/55 tests passing).

## [0.10.0] - 2026-12-01

### Added — `anti-slop-code` + `/deslop` + `check_code_slop.py` (Zero Bloat, Zero Overlap, Tri-Harness Ready)
- **New Skill (`anti-slop-code`, 95c description vs. 478c upstream; 49 skills = 5,113 chars <= 5,200c cap, 87c headroom, max 113c):**
  - Stripped Claude-only `model: opus` frontmatter so OpenCode, Antigravity, and DeepSeek Harness inherit the active session model cleanly.
  - Enforces the 3-question Minimal Delta gate, inlining one-use helpers/wrappers/single-impl interfaces (with `graphify query`/`git grep` caller check first), reachable-only error handling with concrete context, exact codebase idiom mirroring, and intentional comments only.
  - Added **Hard Safety Precedence** ensuring "trust internal contracts" never weakens untrusted-boundary validation (`security-audit`) or C/C++ UB/overflow/ABI checks (`modern-c-mastery`, `cpp20-win32-re`), and a **Zero-Overlap Routing Boundary** separating it from `anti-ai-slop-writing` (prose), `vibe-scoped-build`, and `engineering-craft`.
  - Bundled a Windows-UTF-8-safe zero-dependency mechanical code-slop scanner (`scripts/check_code_slop.py --diff|--staged|<files> [--json]`).
  - Added `/deslop` slash command (25 commands total), wired `anti-slop-code` permissions into `c-engineer.md`, `web-engineer.md`, `ui-gui-engineer.md`, and `AGENTS.md` (§5 + §7), and trimmed 10 existing descriptions (~110c saved).
- **Tests:** Added `test_v0100_anti_slop_code_integration` (55/55 unit tests passing) and updated `validate_horus.py` (`deslop.md` + `check_code_slop.py` AST check).

## [0.9.9] - 2026-12-01

### Fixed — Agent Skill Permission Alignment & Routing Completeness
- **Fixed Subagent Skill Permission Conflict:** Added explicit `skill: modern-web-guidance` and `skill: horus-browser` allow rules to `.opencode/agents/web-engineer.md` and `.opencode/agents/ui-gui-engineer.md` (both agents referenced those skills in their system prompts, which OpenCode V2 would otherwise deny without matching frontmatter permissions).
- **Completed `AGENTS.md` §7 Routing Table:** Added explicit zero-overlap rows for `modern-web-guidance`, `horus-browser`, `open-code-review`, `horusrea`, `modern-c-mastery`, `native-gui-architecture`, and `cpp20-win32-re`.
- **Permanent Regression Guard:** Added `test_v099_zero_agent_skill_permission_conflicts` (54/54 unit tests passing) asserting every skill mentioned in any subagent's prompt body is explicitly allowed in its frontmatter and that wildcard `shell: "*"` baselines always precede narrower shell rules.

## [0.9.8] - 2026-11-29

### Improved — Merged `decomp.anything` into `horusrea` (2-Lane Unified RE Hub — +0 New Skills, Zero Overlap)
- **Zero Duplicate & Zero Catalog Bloat (48 skills = 5,166 chars <= 5,200c cap, 34c headroom, max 115c):**
  - Merged `giveen/decomp.anything`'s byte-exact matching decompilation capabilities directly into `.opencode/skills/horusrea/` instead of adding duplicate `decompile` / `investigate` top-level skills (saving ~569c of catalog bloat and eliminating overlap with `horusrea` and `diagnosing-bugs`).
  - Structured `horusrea` into **Lane 1** (default zero-MCP CLI triage across 24 targets via `references/target-router.md`) and **Lane 2** (byte-exact matching decompilation via `references/matching-decomp.md` + 20 deduplicated arch/compiler guides in `references/decomp-guides/`: x86/MSVC, C++, structs, data, objdiff, fork, similarity, naming, m2c, MIPS, PPC, ARM/Thumb, AArch64, KMC GCC, IDO, MWCC, agbcc, N64, PS1, PS2 — stripping redundant `rea.md` & `analysis.md`).
  - Added opt-in commented `"decomp"` local MCP (`["decomp", "mcp"]`) to `opencode.jsonc` and `adapters/dsh/cordis.patch.yml`, OpenCode `question` legal-ownership & install consent gates, updated `/re` command and `re-analyst.md`.
- **Tests:** Added `test_v098_horusrea_decomp_merge` (53/53 unit tests passing).

## [0.9.7] - 2026-11-29

### Added — `diagram-design` v2.6 + `/diagram` — 52 Editorial HTML+SVG Diagram Types (Zero Bloat, Zero Overlap)
- **New Skill (`diagram-design`, 98c description vs. 1,032c upstream; 48 skills = 5,159 chars <= 5,200c cap, max 115c):**
  - Bundled all **71 reference guides** (52 diagram types + style guide, onboarding, profiles, semantic patterns, importers, exporters), all **9 runtime Python scripts** (`self_check.py`, `verify_geometry.py`, `export_svg.py`, `export_png.py`, `export_pdf.py`, `mermaid_extract.py`, `drawio_extract.py`, `excalidraw_extract.py`, `plantuml_extract.py`), and the **5 base HTML templates** (`assets/template*.html`) — stripping ~165 MB of CI screenshots, GIFs, 200+ gallery HTML variants, CI tests, and foreign IDE plugin manifests.
  - Upgraded the §0 Style Guide Gate to use OpenCode's native `question` tool (`header: "Style"`, options <= 30 chars, plain-text fallback in Antigravity/DSH), routed 105 KB `references/primitive-icons.md` through `horus-context-mode` (`ctx_search`), added `horus-browser` visual inspection and `plan.py done --run` mechanical `self_check.py` proof closure.
  - Added an explicit **Zero-Overlap Routing Boundary** separating `diagram-design` from `figma-mcp` (`figma-generate-diagram` in live Figma/FigJam) and `senior-engineering-partner` (inline Markdown Mermaid/Graphviz), and cleaned the stale `"Figma MCP"` mention out of `design-engineering`'s description.
  - Consolidated 7 upstream slash commands into one clean `/diagram` workflow (24 commands total), wired `diagram-design` into `architect.md`, `web-engineer.md`, `ui-gui-engineer.md`, and `AGENTS.md`, and trimmed 10 existing descriptions (~115c saved).
- **Tests:** Added `test_v097_diagram_design_integration` (52/52 unit tests passing) and updated `validate_horus.py` (`diagram.md` + `self_check.py` AST check).

## [0.9.6] - 2026-11-29

### Added — Official Figma MCP Hub (`figma-mcp` + `/figma`) — 20 Playbooks, Zero Bloat, Zero Overlap
- **New Progressive-Disclosure Hub (`figma-mcp`, 99c description vs. ~9,500c across 20 raw skills; 47 skills = 5,183 chars <= 5,200c cap, max 122c):**
  - Bundled all **20 official Figma MCP playbooks** (18 `skills/` + 2 `workflow-skills/` including `video-interaction-mapper`'s 5 Python scripts and `figma-generate-library`'s 8 JS helpers) under `.opencode/skills/figma-mcp/references/`, stripping Cursor-only `skills-figquery/` duplicates, Kiro-only `figma-power/` duplicates, and foreign IDE plugin wrappers.
  - Added opt-in commented `"figma"` remote MCP (`https://mcp.figma.com/mcp`) configuration to `opencode.jsonc` and `adapters/dsh/cordis.patch.yml` (zero default MCP tool bloat until enabled).
  - Added **Horus Super-Upgrades**: mandatory prerequisite enforcement (`figma-use`, `figma-design-to-code`, `figma-generate-diagram`, `figma-shaders`, `figma-generative-plugins`), `horus-context-mode` (`ctx_search`) paging for 403 KB `plugin-api-standalone.d.ts` & 53 KB `gotchas.md`, Figma Starter/View 6-call/month rate-limit & AI credit disclosure guard, OpenCode `question` consent gate (`header: "Figma"`), and `horus-browser` visual diff verification.
  - Added an explicit **Zero-Overlap Routing Boundary** separating `figma-mcp` from offline `design-engineering` (`figma-designer`), `ui-ux-design-systems`, `frontend-design`, and `horus-browser`.
  - Added `/figma` slash command (23 commands total) and wired `figma-mcp` into `web-engineer.md`, `ui-gui-engineer.md`, and `AGENTS.md`.
- **Tests:** Added `test_v096_figma_mcp_integration` (51/51 unit tests passing) and updated `validate_horus.py` (`figma.md`).

## [0.9.5] - 2026-11-29

### Changed — `anti-ai-slop-writing` Enabled Always-On Across All 3 Harnesses
- Promoted the core **Always-On Anti-AI-Slop Writing** directive into `AGENTS.md` (Section 2 & Section 7) and `.opencode/agents/horus.md` (Section 0), so it activates silently on every session and written artifact across **OpenCode** (`AGENTS.md` + `horus.md`), **Google Antigravity** (`.agents/rules/horus.md` `always_on` + `GEMINI.md`), and **DeepSeek Harness** (`AGENTS.md` / `$DSH_HOME/AGENTS.md`).
- Updated `anti-ai-slop-writing` description to mark `ALWAYS ON:` (99c; 46 skills = **5,083 / 5,200 chars**, `117c` headroom).
- **Tests:** Added `test_v095_anti_ai_slop_always_on_all_harnesses` (50/50 unit tests passing).

## [0.9.4] - 2026-11-29

### Added — `anti-ai-slop-writing` + `/humanize` + `check_slop.py` (Zero Bloat, Zero Overlap, Tri-Harness Ready)
- **New Skill (`anti-ai-slop-writing`, 94c description vs. 444c upstream; 46 skills = 5,078 chars <= 5,200c cap, max 122c):**
  - Fixed the missing upstream `references/banned-words.md` dependency by authoring a full 4-tier English + Arabic banned-words, banned-phrases, and concrete-replacements reference.
  - Bundled a zero-dependency mechanical prose linter (`scripts/check_slop.py --mode prose|email|plain|social|docs [--json]`) that checks banned EN/AR words & phrases, em-dash/exclamation/ellipsis budgets, uniform sentence lengths, parataxis, passive constructions, and plain-text/social formatting violations.
  - Added an explicit **Zero-Overlap Routing Boundary** separating `anti-ai-slop-writing` from `writing-skills` (SKILL.md authoring), `engineering-craft` (specs/PRs/agent docs), `docx`/`pdf`/`pptx` (binary layout), and `anti-hallucination-harness` (source grounding), plus OpenCode `question` voice calibration when public voice is unclear.
  - Added `/humanize` slash command (22 commands total) and tightened 10 existing skill descriptions (~115c saved) so all 46 skills stay cleanly under the 5,200-char catalog cap.
- **Tests:** Added `test_v094_anti_ai_slop_writing_integration` (49/49 unit tests passing) and updated `validate_horus.py` (`humanize.md` + `check_slop.py` AST check).

## [0.9.3] - 2026-11-29

### Improved — `diagnosing-bugs` Upgraded In Place for OpenCode / Antigravity / DeepSeek Harness (Zero Duplicate, Zero Bloat)
- **Zero Duplicate & Zero Catalog Bloat (+0 chars; stays at 45 skills = 5,187 chars <= 5,200c cap):**
  - Instead of adding a duplicate top-level `diagnosing-bugs` skill, upgraded the canonical `.opencode/skills/engineering-craft/references/diagnosing-bugs/SKILL.md` playbook in place (tri-harness frontmatter `compatibility: opencode, antigravity, dsh`, 117c description).
  - Added an explicit **Zero-Overlap Routing Boundary** separating `diagnosing-bugs` (engineered tight red-capable feedback loop, delta-debugging minimisation, 3–5 ranked falsifiable hypotheses, tagged `[DEBUG-xxxx]` probes, seam regression test, verified cleanup) from `systematic-debugging` (general root-cause protocol, backward call-stack tracing, defense-in-depth, condition-based waiting), `speed-engineer`, and `horus-browser`.
  - Upgraded all 6 phases for Horus & OpenCode: `horus-browser --session` for UI repro, `horus-context-mode` tail-first `ctx_search` for large logs/HARs, OpenCode native `question` tool (`header: "Repro Loop"`) when no repro loop can be built, `graphify query/path/explain` after Phase 1, delta-debugging binary-search minimisation, Hard 2-Strike Diagnosis Reset, statistical perf benchmarking + `git bisect run`, mechanical `plan.py done --run` closure, `git grep -n '\[DEBUG-'` cleanup gate, and `findings.md` / `horus-memory` root-cause capture.
  - Added direct `/diagnose` slash command (21 commands total) and cross-linked `systematic-debugging/SKILL.md` → `engineering-craft/references/diagnosing-bugs/SKILL.md`.
- **Tests:** Added `test_v093_diagnosing_bugs_upgrade` (48/48 unit tests passing) and updated `validate_horus.py` (`diagnose.md`).

## [0.9.2] - 2026-11-28

### Added — HorusREA (`horusrea`) — Zero-MCP CLI Reverse Engineering, Zero Bloat, Zero Overlap
- **New Skill (`horusrea`, 93c description vs. 370c upstream; 45 skills = 5,187 chars <= 5,200c cap):**
  - Pure-CLI, zero-MCP reverse engineering across **24 targets** (PE, ELF, Mach-O, Electron `app.asar`, web bundles/source maps, Hermes/bytenode, Go, Rust, .NET/Unity/IL2CPP, Python/PyInstaller/Nuitka, Java/Kotlin, Android APK, iOS IPA, Flutter, Tauri/Wails, WASM, Protobuf/gRPC/GraphQL, SQLite, plist/nib/car, pcap/HAR, firmware, websites, running apps) with built-in Python 3 fallbacks (entropy `>7.2`, UTF-16LE string scan, `plistlib`, `.pyc` `marshal`/`dis`).
  - Kept `SKILL.md` lean with the 6 batched one-call First Moves, core traps (copy-first, `rg -uu`, no raw `cat`, versioned-symbol `sort -u`, Windows UTF-16LE, `[seen]`/`[inferred]`/`[unknown]` evidence discipline), and moved the complete 24-row Target Router, speed patterns, crypto magic constants, Python one-liners, and install hints to `references/target-router.md` (zero duplicate reference names).
  - Added **Horus Super-Upgrades** for OpenCode / Antigravity / DeepSeek Harness: `horus-context-mode` (`ctx_search`/`ctx_execute`) paging for large disassembly/extracted trees, `graphify extract --code-only` for >15-file extracted trees, `plan.py done --run` differential rebuild proof, tri-harness tool-install consent gate (`question` tool in OpenCode), and `horus-browser` handoff for live web/Electron runtime inspection.
  - Added an explicit **Zero-Overlap Routing Boundary** separating `horusrea` (fast CLI triage, no MCP) from `cpp20-win32-re` (deep MSVC ABI & x86→x64 C++20 porting), `security-audit` (defensive AppSec/CWE), and `horus-browser` (live CDP/BiDi browser automation).
  - Added `/re` slash command (20 commands total) and wired `horusrea` into `re-analyst.md`, `c-engineer.md`, and `horus.md` (`REVERSE-ENGINEERING` pipeline).
- **Tests:** Added `test_v092_horusrea_integration` (47/47 unit tests passing) and updated `validate_horus.py` (`re.md`).

## [0.9.1] - 2026-11-28

### Added — Horus Browser (`horus-browser` v0.45.0) — Zero Bloat, Zero Overlap, Tri-Harness Ready
- **New Skill (`horus-browser`, 113c description vs. 796c upstream; 44 skills = 5,094 chars <= 5,200c cap):**
  - Replaced Claude-only frontmatter (`hidden: true`, `allowed-tools: Bash(...)`) with tri-harness `compatibility: opencode, antigravity, dsh` and compressed the bloated 796c description by 86%.
  - Embedded the worktree-isolated session loop (`session id --scope worktree` + `open` → `snapshot -i` → `@eN` → `wait` → `close`) directly in `SKILL.md` so agents don't burn an extra shell call on every task, while preserving live `horus-browser skills get <name>` discovery.
  - Added an explicit **Zero-Overlap Routing Table** separating `horus-browser` from `webapp-testing` (committed Playwright CI tests), `agent-reach` (read-only API/platform extraction), and `modern-web-guidance` (native HTML/CSS/JS specs — skipped duplicate `skill-data/modern-web-guidance`).
  - Added `horus-context-mode` (`ctx_search`/`ctx_execute`) paging, WebMCP prompt-injection trust boundaries, OpenCode `question` consent gate (`header: "Browser"`), opt-in commented `"horus-browser"` MCP block in `opencode.jsonc`, and 2 progressive-disclosure references (`browser-workflows.md`, `browser-security-and-mcp.md`).
  - Added `/browser` command (19 commands total) and wired `horus-browser` into `web-engineer.md` and `ui-gui-engineer.md`.
- **Tests:** Added `test_v091_horus_browser_integration` (46/46 unit tests passing).

## [0.9.0] - 2026-11-28

### Removed — `reverse-engineer-anything` (REA) Skill & References
- Removed `.opencode/skills/reverse-engineer-anything/` and cleaned all REA skill/CLI/MCP references across `re-analyst.md`, `c-engineer.md`, `horus.md`, `reviewer.md`, `cpp20-win32-re`, `anti-hallucination-harness`, `subagent-driven-dev`, `opencode.jsonc`, `install.ps1`, `install.sh`, `README.md`, `SKILLS.md`, and `tests/test_horus.py`.
- Catalog is now **43 zero-bloat skills / 4,981 chars total** (219 chars headroom below 5,200c, max 132c).

## [0.8.9] - 2026-11-27

### Fixed — README Badges, Anchor & Counts Sync + Final Verification
- Synced `README.md` hero tagline, badges (`44 zero-bloat skills`, `18 workflows`), section anchor (`#the-44-skills`), and exact catalog char count (`5,084` chars).
- Verified 0 Python/JS/JSON/YAML/bash errors, 0 duplicate reference playbooks, 0 unrewritten skill/dashboard paths across all 6 tri-harness install targets, 0 `__pycache__`/`.pyc` artifacts, and 45/45 passing unit tests.

## [0.8.8] - 2026-11-27

### Added — OpenCodeReview (`alibaba/open-code-review`) — Unified, Zero-Bloat, Zero-Overlap
- **Unified `open-code-review` Skill (113c description vs. 868c across 2 upstream skills — 87% less catalog bloat; 44 skills = 5,084 chars <= 5,200c cap):**
  - Combines **Native Cross-Model Review** (`ocr review --audience agent`, true reviewer ≠ author model, SARIF/JSON/viewer), **LLM-Free Delegation Mode** (`ocr delegate preview` + `ocr delegate rule` with 65+ language rule packs using Horus's active model), and **GitHub PR Review** (bundled `scripts/review_pr.py` with policy-stop safety).
  - Bundled official dual **OpenCode V1/V2 plugin** (`references/opencode-plugin/open-code-review.ts`, opt-in so OpenCode never errors without `@opencode-ai/plugin`).
  - Added `horus-context-mode` (`ctx_search`/`ctx_execute`) paging, `graphify query` caller verification before fixing, OpenCode `question` triage gate (`header: "OCR Review"`), and an explicit **Zero-Overlap Routing Table** separating `open-code-review` from `vibe-critique` / `/horus-review` and `security-audit`.
  - Added `/ocr-review` command (18 commands total) and wired optional cross-model CLI review into `.opencode/agents/reviewer.md`.
- **Tests:** Added `test_v088_open_code_review_integration` (45/45 unit tests passing).

## [0.8.7] - 2026-11-27

### Optimized — Catalog Bloat Trim & README Sync
- **Catalog Headroom (+217 chars saved):** Tightened the 10 longest `SKILL.md` descriptions (max 132c, down from 146c) without dropping a single trigger keyword, reducing total catalog size across all 43 skills from **5,188 chars** to **4,971 chars** (229 chars below the 5,200c cap).
- **Documentation Sync (`README.md`):** Fixed remaining `42 skills` badge/text references to `43 skills` and added `modern-web-guidance` to the skills table.

## [0.8.6] - 2026-11-27

### Added — Modern Web Guidance (Google Chrome / Edge / Firefox / MDN) — Zero Bloat, Zero Overlap
- **New Skill (`modern-web-guidance`, 112-char description; 43 skills = 5,188 chars <= 5,200c cap):** Integrated `GoogleChrome/modern-web-guidance` (255+ modern web platform guides across 17 disciplines) upgraded for OpenCode, Google Antigravity, and DeepSeek Harness:
  - Compressed upstream's 698-char description to **112 chars** and fixed the literal `SKILL_VERSION` CLI placeholder.
  - Added `horus-context-mode` (`ctx_search`/`ctx_execute`) paging for >9.5 KB guides and `legacy-scan --json` outputs.
  - Added explicit **Zero-Overlap Routing Table** cleanly separating `modern-web-guidance` from `vercel-react-best-practices`, `ui-ux-design-systems`, `design-engineering`, `speed-engineer`, and `security-audit`.
  - Bundled 2 offline progressive-disclosure references (`references/platform-cheatsheet.md`, `references/legacy-modernization.md`) so Baseline APIs and `legacy-scan` rubrics work even offline.
  - Added `/modernize` command (17 commands total) and wired `modern-web-guidance` into `web-engineer.md` and `ui-gui-engineer.md`.
- **Tests:** Added `test_v086_modern_web_guidance_integration` (44/44 unit tests passing).

## [0.8.5] - 2026-11-27

### Fixed — Audit Polish, Dashboard Branding, CLI Error Handling & Zero Bytecode Bloat
- **Dashboard UX & Branding (`.opencode/dashboard/index.html`, `server.mjs`):** Updated top header, hero copy, Add Project help text, and validation errors to accurately reflect Horus (`task_plan.md` + `.horus/plan_state.json` `[PROVEN]`/`[UNPROVEN]` + `.todo.md`) alongside TaskMasterProMax (`.taskmaster/tasks/tasks.json`).
- **Foundry Loop CLI Safety (`scripts/horus_foundry.py`):** Added clean validation and exit-code-1 error reporting when `--prompt-file` points to a missing file (instead of an unhandled traceback).
- **Documentation Accuracy (`README.md`):** Updated command count to 16 slash commands/workflows, added `/portfolio` to the commands table, and added `.opencode/dashboard/` to the repo structure tree.
- **Zero Bytecode Bloat:** Verified zero `__pycache__`/`.pyc`/`.bak` artifacts, zero duplicate reference playbooks, and zero catalog bloat (42 skills / 5,076 chars, max 146c).

## [0.8.4] - 2026-11-27

### Added — TaskMasterProMax Capabilities (Upgraded for OpenCode/Antigravity/DSH, Zero Bloat, Zero Overlap)
Analyzed TaskMasterProMax (`task-master-ai` v0.43.1 privacy-first fork) against Horus v0.8.3 and integrated its 4 highest-value unique capabilities with **+0 new top-level skills** (42 skills / 5,076-char catalog unchanged) and **zero overlap**:
- **Upgraded Multi-Project Local Portfolio Dashboard (`.opencode/dashboard/`, `/portfolio` command):** Ported TaskMasterProMax's zero-dependency Node 22+, loopback-only, CSP-hardened dashboard (`127.0.0.1:8917`) and **upgraded `model.mjs`** to natively parse **Horus `task_plan.md` + `.horus/plan_state.json` (`[PROVEN]`/`[UNPROVEN]` SHA-256 badges)**, **TaskMasterProMax `.taskmaster/tasks/tasks.json`**, and **Horus `.todo.md`** across up to 30 local projects. Wired into `install.ps1`, `install.sh`, and `scripts/install_harness.py` for all 3 harnesses.
- **Tri-Harness Local Autonomous Loop (`scripts/horus_foundry.py loop`):** Upgraded TaskMasterProMax's Claude-only loop into a **100% local, zero-Linear-key** `loop` subcommand supporting **OpenCode (`--variant high`), Antigravity (`agy`), and DeepSeek Harness (`dsh`)** with all 5 presets (`default`, `test-coverage`, `linting`, `duplication`, `entropy`), custom `--prompt-file`, `.horus/loop-progress.txt`, and `<loop-complete>` / `<loop-blocked>` early exit.
- **Repository Planning Graph (RPG) Method (`vibe-spec-plan/references/rpg-method.md`):** Integrated Dual-Semantics (Functional WHAT vs. Structural HOW) and explicit Topological Dependency Graphs (Phase 0→3) directly into `vibe-spec-plan`.
- **Complexity Scoring (1–10) & Optional TaskMasterProMax MCP Bridge (`planning-with-evidence/references/taskmaster-promax-bridge.md`):** Added 1–10 complexity scoring (mandatory subtask expansion for tasks >= 6), DAG cycle checks, tag/branch isolation, and a disabled-by-default `"taskmaster-promax"` local MCP snippet in `opencode.jsonc` (zero default MCP tool bloat).
- **Tests:** Added `test_v084_taskmaster_promax_integration` (43/43 unit tests passing).

## [0.8.3] - 2026-11-27

### Upgraded — Batch 3: All 24 Remaining Upstream & Router Skills (42/42 Complete)
Appended tailored, domain-specific **Horus Super-Upgrade** gates to all 24 remaining upstream & router skills while preserving 100% of upstream content, all descriptions <= 150c, and the exact 42-skill / 5,076-char zero-bloat catalog:
- **Superpowers & Workflow (6):** `brainstorming`, `systematic-debugging`, `test-driven-development`, `using-git-worktrees`, `finishing-a-development-branch`, `writing-skills`.
- **Architecture, Perf, Web, DB, MCP & Testing (7):** `senior-engineering-partner` (kept lean < 10 KB), `engineering-craft`, `speed-engineer`, `vercel-react-best-practices`, `supabase-postgres-best-practices`, `mcp-builder`, `webapp-testing`.
- **Design, Graphify, Reach & Vibe Routers (7):** `design-engineering`, `frontend-design`, `graphify`, `agent-reach`, `vibe`, `vibe-spec-plan`, `vibe-scoped-build`.
- **Document & Office Deliverables (4):** `docx`, `pdf`, `pptx`, `xlsx` (render-inspect visual QA & zero-formula-error LibreOffice recalc gates).
- **Tests:** Added `test_v083_all_42_skills_upgraded_cleanly` (42/42 unit tests passing).

## [0.8.2] - 2026-11-27

### Upgraded — Batch 2: 10 Horus-Adapted Workflow & Infrastructure Skills
Upgraded the remaining 10 Horus-adapted core workflow, security, design-system, memory, and Vibe skills (preserving 42 skills / 5,076-char zero-bloat catalog and all descriptions <= 150c):
- **`security-audit`**: Added automated first-pass recon commands (`git grep`/secret scan, `npm`/`pip`/`cargo` audit, SAST routed via `ctx_execute`), `OBSERVED` vs. `THEORETICAL` verification column, `SIZE_MAX` allocation checks, and `senior-engineering-partner` audit-report pairing.
- **`ui-ux-design-systems`**: Added logical CSS & first-class RTL (`dir="rtl"`, `margin-inline`/`padding-block`), two-layer OKLCH primitive→semantic token architecture with FOUC-free theme parity, fluid `clamp()` typography, WCAG 2.2 AA floor, and explicit routing boundaries to `design-engineering` & `native-gui-architecture`.
- **`horus-todo`**: Added `.todo.md` vs. `plan.py` decision boundary table, tri-harness standalone global script path resolution (OpenCode / Antigravity / DSH), and tri-harness confirmation fallback.
- **`horus-context-mode`**: Added tri-harness SQLite WAL concurrency safety note (`PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000`), concrete ~200-line / ~16 KB routing threshold, and 4-layer memory boundary table.
- **`horus-memory`**: Added session lifecycle & write-hygiene rules (what to persist vs. never persist), `plan.py handoff` + `memory_handoff_begin` pairing, and tri-harness setup + `parentID` subagent isolation clarity.
- **`horus-next-steps`**: Added tri-harness presentation fallback (OpenCode `question` tool vs. Antigravity/DSH compact bullet block) and zero-generic-filler grounding rule.
- **`vibe-grill`**: Expanded discovery from 8 to 10 core dimensions by adding System Design Boundaries (`Architecture`) and UI & Locale System (`UI/UX`) so grilling feeds directly into `vibe-spec-plan`.
- **`vibe-critique`**: Added pre-critique `graphify` blast-radius check, Reasoning Amplifier adversarial self-refutation check, and escalation triggers to `security-audit` / `senior-engineering-partner`.
- **`vibe-test-gate`**: Added Deterministic Proof Matrix (Unit/Unhappy-Path, C/C++ sanitizers + `libFuzzer`, Playwright E2E/A11y/RTL, `plan.py verify --rerun`) and explicit Zero-Waiver Security Floor (#1, #2, #3, #6, #14).
- **`agent-architecture-reference`**: Added a Horus Subsystem Quick-Lookup Map linking Horus modules directly to the 17 architecture chapters.
- **Tests**: Added `test_v082_batch2_skills_upgraded_cleanly` (41/41 unit tests passing).

## [0.8.1] - 2026-11-27

### Changed — Default OpenCode Reasoning Variant (`high`)
- Updated OpenCode subagent and Foundry variant defaults from `variant: xhigh` to `variant: high` (`--variant high`, `HORUS_FOUNDRY_VARIANT=high`) across `subagent-driven-dev`, `horus-foundry`, `horus.md`, `AGENTS.md`, and `tests/test_horus.py` for broader model compatibility while preventing OpenCode's silent `medium` downgrade.

## [0.8.0] - 2026-11-27

### Upgraded — 8 Core Horus Skills (One-by-One Engineering Deepening)
Left all verbatim upstream skills untouched to prevent drift and bloat, while upgrading all 8 Horus-original / custom-adapted core skills (keeping all descriptions <= 150c and total catalog at 42 skills / 5,076 chars):
- **`anti-hallucination-harness`**: Added False-Negative Search Guard (`git grep`, quoted globs, positive control checks), Context Mode log discipline (`ctx_search`/`ctx_execute`), and 4-Line Pre-Edit Contract / 5-Point Self-Check integration.
- **`native-gui-architecture`**: Added concrete Win32/Direct2D/DWrite + DWM dark mode (`DwmSetWindowAttribute` `DWMWA_USE_IMMERSIVE_DARK_MODE`), Per-Monitor V2 DPI (`SetProcessDpiAwarenessContext`, `WM_DPICHANGED`), `D2DERR_RECREATE_TARGET` device-loss recovery, immediate-mode `SDL_WaitEventTimeout` idle power-saving, and a 4-point Verification Gate (100/150/200% DPI, Light/Dark, keyboard-only, idle CPU <1%).
- **`planning-with-evidence`**: Added SHA-256 tamper-detection `--file` documentation, atomic `os.replace` + `fcntl`/`msvcrt` lock notes, `horus-memory` `memory_handoff_begin` cross-session pairing, and tri-harness standalone global path notes.
- **`modern-c-mastery`**: Added `graphify` caller check + `ctx_search` sanitizer-log routing, explicit `SIZE_MAX`-checked `realloc` snippet, MSVC `/fsanitize=address`, and a `libFuzzer` gate for hostile-input parsers.
- **`reverse-engineer-anything`**: Added `horus-context-mode` paging + `graphify extract . --code-only` decompilation-tree pairing and a mandatory `OBSERVED` vs `INFERRED` Evidence Table schema.
- **`cpp20-win32-re`**: Added a concrete x86→x64 Porting Hazard Matrix (`DWORD`/`LONG`→`uintptr_t`, `SetWindowLongPtr`, `#pragma pack`, 32-bit `time_t`, inline `__asm`→`<intrin.h>`/`<bit>`, RAII handles, SEH `/EHa` vs `/EHsc`), `graphify`+`ctx_search` workflow, and a golden-vector differential verification gate.
- **`subagent-driven-dev`**: Added smart kickoff rule, OpenCode `variant: xhigh` preservation rule, `horus-memory` `parentID` subagent isolation note, `horus-context-mode` discipline, and Reasoning Amplifier `INVARIANTS` field in Dispatch Packets.
- **`horus-foundry`**: Updated for tri-harness `--runner opencode|antigravity|dsh`, `--variant xhigh` (`HORUS_FOUNDRY_VARIANT`), and standalone global script path resolution.
- **Tests**: Added `test_v080_core_skills_upgraded_cleanly` (40/40 unit tests passing).

## [0.7.9] - 2026-11-27
### Changed
- **Wired Deep System Design & UI Design Systems directly into `/vibe` (`vibe-spec-plan` & `vibe-scoped-build`)** with zero catalog bloat (+0 skills, +0 chars):
  - `vibe-spec-plan` now explicitly delegates Tier-2 distributed/multi-tenant architecture to `engineering-craft` (`domain-modeling`, `codebase-design`) and `senior-engineering-partner` (`scalability-and-system-design`, `resilience-engineering`, `caching`, `disaster-recovery`, `threat-modeling-and-api-design`), and locks UI tokens via `ui-ux-design-systems` + `design-engineering`.
  - `vibe-scoped-build` now explicitly enforces locked `ui-ux-design-systems` tokens, `break-ui` / `webapp-testing` verification on UI slices, and `senior-engineering-partner` resilience rules on backend slices.
- Added unit test `test_vibe_wired_with_system_design_and_ui_design_systems` (39/39 tests).

## [0.7.8] - 2026-11-26
### Added
- **Model-Agnostic Reasoning Amplifier (`AGENTS.md`, `horus.md`, `c-engineer.md`, `web-engineer.md`, `ui-gui-engineer.md`)**: Engineered concrete externalized scaffolding so even smaller, faster, or local models achieve frontier-level accuracy: **4-Line Pre-Edit Contract** (`ROOT_CAUSE`, `BLAST_RADIUS`, `INVARIANTS`, `PROOF_CMD`), **Atomic Edit → Immediate Verify**, **Hard 2-Strike Diagnosis Reset** (2 competing hypotheses + read-only falsification), **Zero-Memory-Guessing**, and **5-Point Pre-Delivery Self-Check**.
- Added unit test `test_v078_model_agnostic_reasoning_amplifier` (38/38 tests).

## [0.7.7] - 2026-11-26
### Changed
- **Refined `horus.md` Operating Demeanor & `xhigh` Execution Cadence**: Added Section 0 (*Think deeply invisibly, deliver cleanly visibly*; peer-collaborator candor; Turn-1 parallel discovery + in-loop self-verification; zero ceremony on clear tasks, full `xhigh` rigor on complex systems).

## [0.7.6] - 2026-11-26
### Added & Upgraded
- **`xhigh` Deep Reasoning Protocol & OpenCode Variant Support (`AGENTS.md`, `horus.md`, `architect.md`, `reviewer.md`, `horus_foundry.py`)**:
  - Added competing-hypothesis falsification, pre-edit invariant & failure-mode matrices, and pre-delivery adversarial self-refutation across `AGENTS.md`, `horus.md`, `architect.md`, and `reviewer.md`.
  - Documented and enforced the verified OpenCode `variant: xhigh` preservation rule (subagents without a pinned `model:` inherit parent `xhigh` automatically; pinned custom models must pair `variant: xhigh` to avoid silent downgrade to `medium`).
  - Added `--variant` (`HORUS_FOUNDRY_VARIANT`, e.g. `--variant xhigh`) to `scripts/horus_foundry.py` for high-reasoning headless background pods.
- Added unit test `test_v076_xhigh_deep_reasoning_and_foundry_variant` (37/37 tests).

## [0.7.5] - 2026-11-25
### Added
- **`agent-reach` skill & `/reach` command (`Panniantong/Agent-Reach` v1.6.1, MIT)**:
  - Read-only multi-platform web/content CLI & MCP integration (YouTube subtitles/transcripts, GitHub, Reddit, X/Twitter, Bilibili, Xiaohongshu, V2EX, Xueqiu, LinkedIn, Boss, Instagram, Facebook, Xiaoyuzhou, and anonymous public web fallback) with all 3 progressive-disclosure references (`capabilities.md`, `sessions.md`, `maintenance.md`).
  - Tightened description from 655 chars to 144 chars (42 skills | 5,078 chars total ≤ 5,200c cap), removed verbose narration rule to match Horus signal-only output, wired consent gates (`add`, `login`, `update`, `uninstall`) to OpenCode's native `question` tool (and Antigravity/DSH native prompts), and paired large transcripts/threads with `horus-context-mode`.
- Added unit test `test_agent_reach_integration_zero_bloat_and_signal_only` (36/36 tests).

## [0.7.4] - 2026-11-25
### Added
- **Bundled `elayadesign/ai-design-skills` (`figma-designer` + `landing-page-design`) into `design-engineering` (23 playbooks + 2 cheatsheets — +0 top-level skills, -6 chars catalog size, 0 overlap)**:
  - `figma-designer`: Figma MCP two-layer `Core Colors`/`Color System` Light/Dark tokens, `spacing`/`radius` variables, Tailwind text styles, 25-variant button matrix, and live-bound `Foundations` canvas frame.
  - `landing-page-design`: Scoped cleanly to landing/marketing conversion pages (deferring dashboards/app UIs to `ui-ux-design-systems` + `frontend-design`), upgraded A1 intake to OpenCode's native `question` tool (or native confirmation UI on Antigravity/DSH), and paired with `stageshow` + `webapp-testing`.
- Added unit test `test_ai_design_skills_figma_and_landing_page_zero_bloat` (35/35 tests).

## [0.7.3] - 2026-11-25
### Added & Hardened
- **100% Standalone Global Skills, Plugins/Hooks & Scripts Across All 3 Apps (`OpenCode` + `Google Antigravity` + `DeepSeek Harness Desktop App`)**:
  - `scripts/install_harness.py` now resolves every `.opencode/skills/`, `.opencode/context-mode/` (including `dashboard/server.mjs`), and `scripts/*.py` (`horus_todo.py`, `horus_foundry.py`, `validate_horus.py`, `plan.py`) reference to exact global absolute paths across OpenCode (`~/.config/opencode/`), Antigravity (`~/.gemini/config/`), and DSH (`$DSH_HOME/horus/`).
  - Bundled native `ai-memory` hook templates for all 3 apps inside `horus-memory/references/` (`opencode-hooks/`, `antigravity-hooks/`, `dsh-hooks/`).
- Added end-to-end empty-workspace standalone test `test_standalone_global_resolves_all_scripts_skills_plugins_for_all_3_apps` (34/34 tests).

## [0.7.2] - 2026-11-25
### Added
- **One-Command Standalone Global Mode (`-Mode global -Harness all -ApplyDshProfiles` / `global --harness all --apply-dsh-profiles`)**:
  - **Google Antigravity (IDE + CLI):** Non-destructively upserts a marked `<!-- HORUS:BEGIN -->` block into `~/.gemini/GEMINI.md` and merges `horus-context-mode` into BOTH `~/.gemini/config/mcp_config.json` and `~/.gemini/antigravity/mcp_config.json` so every workspace gets Horus automatically.
  - **DeepSeek Harness Desktop App (`dsh`):** Non-destructively upserts a marked `<!-- HORUS:BEGIN -->` block into `$DSH_HOME/AGENTS.md` and safely, idempotently wires `horus-context-mode` into existing `$DSH_HOME/profiles/*/cordis.patch.yml` files (with `.bak` backup) when `--apply-dsh-profiles` / `-ApplyDshProfiles` is passed.
- Added unit test `test_standalone_global_all_harnesses_works_for_every_app` (33/33 tests).

## [0.7.1] - 2026-11-25
### Added & Hardened
- **Full Project Tri-Harness Compatibility (`OpenCode` + `Google Antigravity` + `DeepSeek Harness Desktop App`)**:
  - Upgraded `scripts/validate_horus.py` with `--harness auto|opencode|antigravity|dsh|all` to auto-detect and validate all three harness layouts.
  - Upgraded `scripts/install_harness.py` to rewrite `.opencode/skills/` and `.opencode/context-mode/server.js` inside installed Antigravity/DSH skill, agent, and command copies (zero dangling `.opencode/` paths) and automatically run `validate_horus.py`.
  - Upgraded `scripts/horus_foundry.py` with `--runner opencode|antigravity|dsh` (`HORUS_FOUNDRY_RUNNER`, `OPENCODE_BIN`, `ANTIGRAVITY_BIN`, `DSH_BIN`).
  - Updated `compatibility: opencode, antigravity, dsh` across Horus skills and added Antigravity + DSH `ai-memory` setup commands to `horus-memory/SKILL.md`.
- Added unit tests for tri-harness `validate_horus.py`, zero dangling `.opencode/` paths in Antigravity/DSH installs, and multi-runner `horus_foundry.py` (32/32 tests).

## [0.7.0] - 2026-11-24
### Added
- **Multi-Harness Support (`OpenCode` + `Google Antigravity` + `DeepSeek Harness Desktop App`)**:
  - Added `scripts/install_harness.py`, `adapters/antigravity/mcp_config.json`, and `adapters/dsh/cordis.patch.yml`.
  - Upgraded `install.ps1` (`-Harness opencode|antigravity|dsh|all`) and `install.sh` (`--harness opencode|antigravity|dsh|all`) with 100% backward compatibility.
  - **Google Antigravity:** installs 41 skills to `.agents/skills/` (or `~/.gemini/config/skills/`), converts all 14 commands to Antigravity workflows (`.agents/workflows/`), generates `.agents/rules/horus.md` + `GEMINI.md`, and non-destructively merges `horus-context-mode` into `mcp_config.json`.
  - **DeepSeek Harness Desktop App (`dsh`):** installs 41 skills to `skills/` (or `$DSH_HOME/skills/`), adapts `AGENTS.md`, copies agents/commands/context-mode to `.dsh/` (or `$DSH_HOME/horus/`), and generates a verified `@deepseek-ai/dsh-mcp-client` `cordis.patch.yml`.
- Added 5 multi-harness integration tests in `tests/test_horus.py` (33/33 tests).

## [0.6.0] - 2026-11-24
### Changed
- **Frontier Reasoning & Parallel-First Intelligence Upgrade (`AGENTS.md` + all 7 agents)**:
  - Added first-principles root-cause analysis, parallel-first tool/read fan-out, deterministic-first verification, anti-looping circuit breaker, and smart autonomy (execute clear existing-repo tasks directly without bureaucratic kickoff polls; reserve `question` polls for greenfield kickoffs, genuine ambiguity, and destructive/architectural forks).
  - Wired full 4-layer memory awareness (`graphify` CLI-first + `horus-memory` + `horus-context-mode` + `plan.py`) into `horus.md` and `AGENTS.md`, plus `AUDIT / HARDENING` adaptive pipeline routing.
  - Raised subagent step budgets (`architect`/`reviewer`: 15→25, `re-analyst`: 25→30, `c-engineer`/`web-engineer`/`ui-gui-engineer`: 30→40) and expanded read-only `reviewer` deterministic verifiers (`mypy`, `ruff check`, `bandit`, `semgrep`, `cargo test`, `go test`, `git log`, `git show`).
  - Added `systematic-debugging` allowlist to `ui-gui-engineer.md`.
- Added unit test `test_v060_frontier_intelligence_contracts` (28/28 tests).

## [0.5.3] - 2026-11-24
### Added
- **`senior-engineering-partner` skill & `/partner` command**: Adapted `bjgreenberg/senior-engineering-partner` v1.32.0 (Apache-2.0) into a lean ~5 KB OpenCode-native progressive-disclosure hub (139-char description; 39 unique Cloud/K8s/Terraform/SRE/DR/BC/compliance/supply-chain/Python/Bash/TS/Swift references + 5 deterministic helper scripts; 8 overlapping references explicitly deferred to Horus's native skills for zero overlap).
- **Source-verified `ai-memory` + `graphify` coexistence hardening**: Documented and enforced the recommended best-of-both setup (`ai-memory` always-on plugin + MCP with `parentID` subagent isolation; `graphify` CLI-first by default; never run `graphify opencode install` to avoid `graphify.js` shell-command mutation polluting `ai-memory` capture).
- Added unit test `test_senior_engineering_partner_integration_zero_bloat_zero_overlap` (27/27 tests).

# Changelog

## v0.5.2
- **Added `horus-memory` + `/horus-memory` (consolidated OpenCode integration of `akitaonrails/ai-memory`, MIT):**
  - Consolidated `ai-memory`'s 5 operational skill clusters (`retrieval`, `durable-pages`, `handoff`, `learning-maintenance`, `messaging`) + OpenCode lifecycle hook templates (`references/opencode-hooks/`) behind **one** crisp progressive-disclosure skill (143 chars) instead of 7 separate top-level skills (~2,000 chars saved).
  - Defined an explicit **4-layer Horus memory boundary** (`graphify` for AST structure, `horus-context-mode` for bulk logs/outputs, `plan.py` for local repo proofs & waves, `horus-memory` for cross-session/cross-project/cross-agent Markdown wiki memory & repo-to-repo inbox) so zero overlap occurs.
  - Wired into `AGENTS.md`, `validate_horus.py`, `SKILLS.md`, `README.md`, installers, and added `test_horus_memory_ai_memory_integration_zero_bloat` in `tests/test_horus.py`.

## v0.5.1
- **Added full `stageshow` v1.1.1 (Benji Taylor Faux Product UI kit) with zero catalog bloat & zero overlap:**
  - Bundled the complete `stageshow` package (`SKILL.md`, React/CSS `kit/`, 50+ gold `examples/`, 15 `references/`, `teaching/`, `playground/`, and Playwright `--gate` verification `scripts/`) inside `.opencode/skills/design-engineering/references/stageshow/` (keeping Horus at 39 skills and 4,648 always-on catalog chars, max 140c per skill, 0 playbook collisions).
  - Wired into `.opencode/skills/design-engineering/SKILL.md`, `/design` slash command (`Faux Product UI (Stageshow)` poll option), `AGENTS.md`, `SKILLS.md`, `README.md`, installers, and `tests/test_horus.py`.

## v0.5.0
- **Zero-Catalog-Bloat & Zero-Overlap Optimization Pass:**
  - Tightened all 39 skill frontmatter descriptions to a strict **≤ 145-character** budget, slashing always-on skill catalog overhead by **~44%** (`8,501 chars / ~2,125 tokens` → `~4,750 chars / ~1,185 tokens`) with mutually exclusive trigger boundaries across `speed-engineer` / `vercel-react-best-practices` / `supabase-postgres-best-practices`, `frontend-design` / `ui-ux-design-systems` / `design-engineering`, and `writing-skills` / `engineering-craft`.
  - Resolved the `prototype` sub-playbook name collision by renaming `design-engineering/references/prototype` → `ui-prototype` and `engineering-craft/references/prototype` → `tech-prototype`.
  - Enforced both invariants mechanically in `scripts/validate_horus.py` (150-char per-skill description cap + zero duplicate reference playbook names) and `tests/test_horus.py` (`test_zero_catalog_bloat_and_zero_playbook_collisions`).

## v0.4.8
- **Added `agent-architecture-reference` (17-chapter EN/ZH coding-agent architecture deep-dive):**
  - Bundled all 19 EN and 19 ZH architecture chapters under `.opencode/skills/agent-architecture-reference/references/{en,zh-CN}/` (skipping the duplicate VitePress website build to keep Horus lean).
  - Designed as a progressive-disclosure OpenCode router (`SKILL.md`) paired with Horus Context Mode (`ctx_search`) so agents query exact sections on demand without flooding the context window.
  - Wired into `AGENTS.md`, `SKILLS.md`, `README.md`, installers, and added `test_agent_architecture_reference_bilingual_chapters` in `tests/test_horus.py`.

## v0.4.7
- **Added `security-audit` (defensive AppSec & hardening skill) + `/security` slash command:**
  - Covers authorized, strictly defensive auditing across Web/API/Auth (OWASP, RLS, JWT/OAuth2, SSRF, race conditions), C/C++20/Win32 memory safety & compiler mitigations (`/GS`, `/guard:cf`, ASan/UBSan, defensive `libFuzzer`), and CI/CD, supply-chain, container, and crypto hygiene.
  - Produces CWE-grounded severity-ranked `file:line` remediation tables and integrates with OpenCode's native `question` tool (`Sec Scope` / `Sec Audit`).
  - Wired into `c-engineer.md`, `web-engineer.md`, `AGENTS.md`, `validate_horus.py`, `SKILLS.md`, `README.md`, and `tests/test_horus.py`.

## v0.4.6
- **Added `engineering-craft` (curated 18-playbook Real Engineers suite from `mattpocock/skills`, MIT) + `/craft` slash command:**
  - Bundled 18 high-value, non-overlapping playbooks (54 files) inside `.opencode/skills/engineering-craft/references/` behind a single progressive-disclosure OpenCode router (`SKILL.md`): `codebase-design`, `improve-codebase-architecture`, `domain-modeling`, `setup-ts-deep-modules`, `wayfinder`, `to-spec`, `to-tickets`, `pr`, `triage`, `retro`, `wizard`, `diagnosing-bugs`, `prototype`, `research`, `writing-for-agents`, `setup-pre-commit`, `teach`, and `to-questionnaire`.
  - Deliberately excluded overlapping/Claude-only/deprecated skills (`tdd`, `code-review`, `grill-me`, `handoff`, `implement`, `chief-of-staff`, `software-factory`, `git-guardrails-claude-code`, `claude-handoff`, `ask-matt`, `deprecated/*`) so Horus stays collision-free and lean.
  - Replaced Claude-only `AskUserQuestion` and `.claude/skills/` references with OpenCode's native `question` tool and `.opencode/skills/`, wired into `c-engineer.md`, `web-engineer.md`, `AGENTS.md`, `validate_horus.py`, `SKILLS.md`, `README.md`, and `tests/test_horus.py`.

## v0.4.5
- **Added `design-engineering` (full 20-playbook Design Engineering suite from `emilkowalski/skills`, MIT) + `/design` slash command:**
  - Bundled all 20 full playbooks (29 files) and both cheatsheets (`ui-cheatsheet.md`, `performance-cheatsheet.md`) inside `.opencode/skills/design-engineering/references/` behind a single progressive-disclosure OpenCode router (`SKILL.md`), avoiding ~4 KB of always-on catalog bloat while preserving 100% of the upstream craft depth.
  - Covers web & Expo animations, spring physics, choreography, 60/120fps motion performance, gestures, animation review/audit/removal, `break-ui` stress-testing, multi-variant prototyping, `learn-taste` (`DESIGN.md` adapted for OpenCode `AGENTS.md` with Claude `~/.claude/projects/` removed), `pick-ui-library`, Sonner, Apple design, mobile-native web, and modern Swift.
  - Wired into `ui-gui-engineer.md`, `web-engineer.md`, `AGENTS.md`, `validate_horus.py`, `SKILLS.md`, `README.md`, and `tests/test_horus.py`.

## v0.4.4
- **Upgraded `ui-ux-design-systems` with Design System Audit, Documentation & Extend modes:**
  - Folded Audit, Documentation, and Extend workflows directly into `.opencode/skills/ui-ux-design-systems/SKILL.md` (zero duplicate skill bloat; immediately available to `horus`, `architect`, `ui-gui-engineer`, `web-engineer`, and `reviewer`).
  - Upgraded Audit Mode with `graphify query` + `ctx_search` `file:line` scanning, severity-ranked findings (`BLOCKER`/`MAJOR`/`MINOR`), and OpenCode native `question` polls (`DS Mode` / `DS Audit`); upgraded Documentation Mode with full 7-state matrix, ARIA/keyboard contract, and Do/Don't code pairs; upgraded Extend Mode with primitive reuse, dark/light + RTL coverage, `findings.md` trade-offs, and Playwright verification.
  - Stripped third-party promotional attribution footers to preserve Horus's signal-only output standard, and added `test_design_system_audit_document_extend_merged_cleanly` in `tests/test_horus.py`.

## v0.4.3
- **Added Horus Todo (upgraded, zero-dependency OpenCode port of `deepseek-ai/dsh-todo-list`, MIT):**
  - Created `scripts/horus_todo.py` — per-project git-tracked `.todo.md` checklist manager preserving all non-checklist headings/notes verbatim, refusing to clobber unmanaged `.todo.md` files, and auto-staging via `git add -- .todo.md` (never auto-commits).
  - **Key upgrades over original `dsh-todo-list`:** zero-dependency OpenCode CLI (`list`, `add`, `toggle`, `edit`, `remove`, `analyze`), 1-click **AI Requirement Analysis** integrated with OpenCode's native `question` tool, **`promote` bridge** into `task_plan.md` (`plan.py` proof-gated tasks), and an optional zero-dependency live-reloading local web sidebar (`serve --port 4178`).
  - Added `.opencode/skills/horus-todo/SKILL.md`, `/horus-todo` slash command, `AGENTS.md` routing, installer coverage (`install.ps1` / `install.sh`), `validate_horus.py` checks, and `TestHorusTodo` unit tests in `tests/test_horus.py`.

## v0.4.2
- **Added Horus Foundry (upgraded, zero-dependency OpenCode port of `@leixusam/foundry`, MIT):**
  - Created `scripts/horus_foundry.py` — a Python 3.8+ stdlib orchestrator that runs parallel background OpenCode agents (`opencode run --agent horus`) using Linear as a mobile-friendly todo list and state machine (`∞ Needs Research` → `Spec` → `Plan` → `Implement` → `Validate` → `Awaiting Merge` / `Done` | `∞ Blocked`, plus `oneshot` mode).
  - **Key upgrades over original Foundry:** zero npm dependencies / zero build step (direct Linear GraphQL API), 0-token deterministic Linear Reader/Claimer & Writer (saves 2 LLM calls per ticket), true parallel execution via isolated `git worktree` per ticket (`.horus/foundry/worktrees/<KEY>`), and full OpenCode model/provider independence.
  - Added `.opencode/skills/horus-foundry/SKILL.md`, `/horus-foundry` slash command, `AGENTS.md` routing, installer coverage (`install.ps1` / `install.sh`), `validate_horus.py` checks, and an end-to-end mock Linear GraphQL test (`TestHorusFoundry`) in `tests/test_horus.py`.

## v0.4.1
- **Added `horus-next-steps` (upgraded OpenCode-native port of `antigravity-plugin-suggest-next-steps`, MIT):**
  - Replaced Antigravity's `ask_question` / `is_multi_select` / `send_message` protocol with OpenCode's native `question` tool schema (`header` ≤ 12 chars, `options[].label` ≤ 30 chars, `options[].description`, `multiple`, `custom: true`), keeping chat signal-only without redundant prose walls.
  - Added state-aware grounding (`plan.py next`, `git status`, `graphify update .`, `vibe-test-gate`), smart suppression rules (never fires on trivial lookups, blockers, or skipped turns), and strict primary-agent-only isolation (`horus` only; excluded from all worker allowlists).
  - Wired into `AGENTS.md`, `.opencode/agents/horus.md`, `SKILLS.md`, `README.md`, installers, and added `test_horus_next_steps_opencode_native_and_primary_only` in `tests/test_horus.py`.

## v0.4.0
- **Added Horus Context Mode (full OpenCode-compatible port of `antigravity-plugin-context-mode` v2.0.0, MIT):**
  - Bundled zero-dependency Node.js >= 22.5 MCP server & SQLite FTS5 engine (BM25 + Trigram RRF) under `.opencode/context-mode/` (`server.js`, `lib/{store,chunker,executor,tools}.js`, and standalone web dashboard `dashboard/{server.mjs,index.html}`).
  - Rebranded cleanly to **Horus Context Mode** (`horus-context-mode`, default DB `~/.horus-context-mode/context.db`, default agent `horus`), stripped Antigravity-only `.gemini/plugins/` installer code, hardcoded `C:/Users/domus` `sidecar_sdk` paths, and `Antigravity` PowerShell probes.
  - Registered `horus-context-mode` as a native local MCP server in both `opencode.jsonc` (V2) and `opencode.v1.json` (V1), and updated `install.ps1` / `install.sh` to copy `context-mode/`, rewrite the global MCP path to `~/.config/opencode/context-mode/server.js`, and check Node.js >= 22.5.0.
  - Added `.opencode/skills/horus-context-mode/SKILL.md`, `/horus-context` slash command, `AGENTS.md` zero-bloat rules, and worker allowlists (`c-engineer`, `re-analyst`, `ui-gui-engineer`, `web-engineer`).
- **Synced all version headers to v0.4.0** across `AGENTS.md`, `opencode.jsonc`, `horus.md`, `validate_horus.py`, `SKILLS.md`, `README.md`, and installers.
- **Validation & tests:** `validate_horus.py` now checks `/horus-context` and all 8 `context-mode/` runtime files; `tests/test_horus.py` adds `test_horus_context_mode_integration_and_rebrand` (including `node --check` on every JS module and global MCP path rewrite verification).

## v0.3.7
- **Full `anthropics/skills` curated integration (26 → 31 focused skills):**
  - Upgraded `webapp-testing` (6 files, official `with_server.py` + Playwright examples) and `frontend-design` (2 files) to full upstream editions.
  - Added 5 high-value, non-overlapping skills: `mcp-builder` (11 files, wired to `web-engineer` + `AGENTS.md`), `pdf` (12 files), `docx` (61 files), `xlsx` (53 files), and `pptx` (58 files).
  - Deliberately excluded 12 overlapping or Claude-branded skills (`skill-creator`, `web-artifacts-builder`, `claude-api`, `brand-guidelines`, `academy-guide`, `discernment-nudge`, `internal-comms`, `slack-gif-creator`, `doc-coauthoring`, `theme-factory`, `algorithmic-art`, `canvas-design`) to keep Horus model-agnostic and lean.
  - Tightened frontmatter descriptions on `pdf`, `docx`, `xlsx`, and `pptx` (~2.1 KB saved from the always-on skill catalog) while keeping all bodies, scripts, and references verbatim.
  - Updated `AGENTS.md`, `SKILLS.md`, `README.md`, `scripts/sync_upstream.py`, installers, and added `test_anthropic_skills_full_integration_clean` in `tests/test_horus.py`.

## v0.3.6
- **Full `supabase-postgres-best-practices` upgrade (from `supabase/agent-skills` v1.1.1):**
  - Replaced the condensed offline edition with the full 36-file upstream skill (`.opencode/skills/supabase-postgres-best-practices/`), including all 31 rule reference files across 8 priority categories (`references/*.md`).
  - Tightened the frontmatter description from 803 chars to 247 chars (preserving all trigger keywords) to keep Horus's always-on skill catalog lean.
  - Updated `SKILLS.md`, `README.md`, installers, and added `test_supabase_postgres_best_practices_full_edition` in `tests/test_horus.py`.

## v0.3.5
- **Full `vercel-react-best-practices` upgrade (verbatim from `vercel-labs/agent-skills` v1.0.0):**
  - Replaced the condensed offline edition with the full 76-file upstream skill (`.opencode/skills/vercel-react-best-practices/`), including all 70 rule files across 8 priority categories (`rules/*.md`), compiled `AGENTS.md`, and `metadata.json`.
  - Updated `SKILLS.md`, `README.md`, installers, and added `test_vercel_react_best_practices_full_edition` in `tests/test_horus.py`.

## v0.3.4
- **Full Superpowers v7.0.2 upgrade (carefully merged without duplicates or plugin conflicts):**
  - Replaced the 6 condensed offline Superpowers skills (`brainstorming`, `test-driven-development`, `systematic-debugging`, `using-git-worktrees`, `finishing-a-development-branch`, `writing-skills`) with the full upstream v7.0.2 editions and all companion references/scripts (`visual-companion.md` + visual brainstorming server, `writing-good-tests.md`, `root-cause-tracing.md`, `defense-in-depth.md`, `condition-based-waiting.md`, `find-polluter.sh`, `writing-skills/references/`, `render-graphs.js`).
  - Kept the 8 superseded Superpowers skills and `.opencode/plugins/superpowers.js` excluded so there are zero trigger collisions or `using-superpowers` bootstrap conflicts with Horus `AGENTS.md` / `horus.md`.
  - Adapted all 6 skills cleanly for Horus: native OpenCode `question` polls in `brainstorming` & `finishing-a-development-branch`, bare OpenCode skill IDs (no `superpowers:` prefix), removed `Announce at start` noise, fixed broken `../using-superpowers/` links in `writing-skills`, and routed `brainstorming` handoff to `vibe-spec-plan` + `plan.py`.
  - Protected all Horus-adapted Superpowers skills in `scripts/sync_upstream.py` and added regression test `test_superpowers_v7_full_integration_clean` in `tests/test_horus.py`.

## v0.3.3
- **Full official Graphify v0.9.115 (`graphifyy`) OpenCode integration:**
  - Replaced condensed `graphify-memory` with the verbatim official OpenCode skill (`.opencode/skills/graphify/SKILL.md`) plus all 8 official reference handbooks (`add-watch.md`, `exports.md`, `extraction-spec.md`, `github-and-merge.md`, `hooks.md`, `query.md`, `transcribe.md`, `update.md`).
  - Added `/graphify` slash command (`.opencode/commands/graphify.md`) and updated worker allowlists (`c-engineer`, `re-analyst`, `ui-gui-engineer`, `web-engineer`) from `graphify-memory` to `graphify`.
- **Fixed all Graphify CLI & MCP commands to match `graphifyy` v0.9.115:**
  - `opencode.jsonc`: fixed local MCP command from `["graphify", "--mcp"]` to `["graphify-mcp", "graphify-out/graph.json"]`.
  - `install.ps1`, `install.sh`, `README.md`: updated install hint to `uv tool install --upgrade "graphifyy[mcp]"`.
  - `AGENTS.md`, `horus.md`, `horus-init.md`, `subagent-driven-dev`: replaced `graphify . --no-viz` with `graphify extract . --code-only` and `graphify . --update` with `graphify update .`, and aligned `AGENTS.md` with Graphify's official always-on rules (`graphify query/path/explain/section`, `wiki/index.md`).
- **Validation & tests:** `validate_horus.py` now checks `/graphify` and all 8 Graphify references; `tests/test_horus.py` adds a regression test ensuring zero stale Graphify CLI/MCP strings remain.

## v0.3.2
- **Pruned 8 overlapping/superseded Superpowers skills (34 → 26 focused skills):**
  - Removed `subagent-driven-development`, `using-superpowers`, `executing-plans`, `writing-plans`, `dispatching-parallel-agents`, `verification-before-completion`, `requesting-code-review`, and `receiving-code-review`.
  - Folded `receiving-code-review`'s anti-sycophancy PR feedback rules into `vibe-critique/SKILL.md`.
- **Sharpened skill triggers & cut always-on catalog bloat (~29% smaller):**
  - Narrowed `brainstorming` to lightweight feature design on existing repos (eliminating collision with `vibe-grill`).
  - Trimmed `speed-engineer`'s frontmatter description from 723 chars to ~215 chars while keeping S/M/L sizing and Arabic triggers.
  - Clarified `frontend-design` (web aesthetic/typography) vs `ui-ux-design-systems` (OKLCH tokens, 4/8px grids, WCAG/APCA contrast).
- **Updated routing, allowlists, sync & regression tests:**
  - Updated `AGENTS.md`, `SKILLS.md`, `README.md`, and worker allowlists (`c-engineer`, `ui-gui-engineer`, `web-engineer`) with zero dangling references.
  - Scoped `scripts/sync_upstream.py` `superpowers` group to the 6 kept skills so upstream syncs never re-introduce pruned duplicates.
  - Added regression test in `tests/test_horus.py` verifying every agent skill allowlist target exists and no pruned skills remain.

## v0.3.1
- **Installer & config fixes:**
  - `install.ps1` and `install.sh` now strip JSONC `//` comments and trailing commas when writing a fresh global `opencode.json`, ensuring strict JSON compatibility.
  - Both installers now run `validate_horus.py` in both `project` and `global` modes.
  - Resolved the `model:` frontmatter contradiction: `horus.md`, `/horus-init`, and `subagent-driven-dev` now store session model maps in gitignored `.horus/STATE.md` and warn against committing local `model:` edits; `validate_horus.py` supports `--allow-session-models` and auto-relaxes when `.horus/STATE.md` is present.
- **Permission sandboxing & upstream sync safety:**
  - Added explicit `shell: "*"` deny baselines to all read-only subagents (`architect`, `re-analyst`, `reviewer`) before their narrow allowlists.
  - Expanded `reviewer.md` read-only verification commands for `WEB` pipeline projects (`pytest`, `npm test`, `pnpm test`, `npx vitest run`, `npx tsc --noEmit`, `npx playwright test`).
  - Protected Horus-customized skills (`vibe*`, `brainstorming`) and `/vibe` command in `scripts/sync_upstream.py` so default syncs never silently strip native OpenCode `question` poll upgrades (pass `--force-customized` to override).
- **Hardened Python tooling & test suite:**
  - `plan.py`: added atomic temp-file writes (`os.replace`), cross-platform advisory locking (`fcntl`/`msvcrt`) around state-mutating commands, and SHA-256 verification on `--file` evidence inside `verify`.
  - `validate_horus.py`: switched from `py_compile.compile()` to in-memory `ast.parse()` (zero `__pycache__` pollution), added `migrate-opencode-db.py` syntax coverage, enforced strict `.json` parsing, and added read-only `shell: "*"` deny verification.
  - `migrate-opencode-db.py`: replaced fixed column lists with dynamic `PRAGMA table_info()` intersection and added POSIX-aware lock probing (`fuser`/`lsof`).
  - Polish: updated `architect.md` description for Web/Next.js/Supabase, gave `web-engineer.md` a distinct badge color (`#10b981`), added `vibe-scoped-build` parity to `c-engineer.md` and `ui-gui-engineer.md`, and added `tests/test_horus.py`.

## v0.3
- **Native OpenCode App Poll UI (`question` tool) everywhere:**
  - Enabled `{ "action": "question", "resource": "*", "effect": "allow" }` in `opencode.jsonc` (V2), `"question": "allow"` in `opencode.v1.json` (V1), and `question: allow` in `.opencode/agents/horus.md`.
  - Explicitly denied `question` on all 6 background subagents (`architect`, `c-engineer`, `ui-gui-engineer`, `web-engineer`, `re-analyst`, `reviewer`) and added `DECISION_OPTIONS` to worker Result Envelopes so only `horus` presents clean interactive polls to the user.
  - Added strict OpenCode `question` schema guardrails (`header` ≤ 12 chars, `options[].label` ≤ 30 chars, required non-empty `question` field on every tab, `(Recommended)` first, native `"Type your own answer"` enabled) across `AGENTS.md`, `horus.md`, `vibe`, `vibe-grill`, `vibe-spec-plan`, `vibe-test-gate`, `subagent-driven-dev`, and `brainstorming`.
- **Full `vibe-engineering-playbook` (v1.0.0) merge:**
  - Upgraded all 6 Vibe skills (`vibe`, `vibe-grill`, `vibe-spec-plan`, `vibe-scoped-build`, `vibe-critique`, `vibe-test-gate`) and `/vibe` command from condensed offline editions to the full upstream playbook + OpenCode native poll integration.
  - Bundled all 4 official templates (`AGENTS.template.md`, `AGENTS.template.ar.md`, `PRD.template.md`, `IMPLEMENTATION_PLAN.template.md`) in `.opencode/skills/vibe/templates/` and all 8 bilingual EN/AR handbooks (`workflow-7-stages`, `checklists`, `anti-patterns`, `prompt-blueprints`) in `.opencode/skills/vibe/references/`.
- **4 new Horus slash commands:** `/horus-init`, `/horus-status`, `/horus-resume`, `/horus-review` (alongside upgraded `/vibe`).
- **Automated integrity validator:** added `scripts/validate_horus.py` checking configs, permissions, zero hardcoded `model:` fields, skills, commands, merged Vibe assets, and Python script syntax.
- **Safer upgrades:** `install.sh` (`--force-config`) and `install.ps1` (`-ForceConfig`) now upgrade `AGENTS.md` and `opencode.jsonc` with `.bak` backups and run `validate_horus.py` automatically.
- **Fixes:** added missing `web-engineer` to `AGENTS.md` kickoff subagent list and clarified `subagent-driven-dev` precedence over `subagent-driven-development`.

## v0.2
- Added 25 skills: speed-engineer, frontend-design, webapp-testing, vercel-react-best-practices, supabase-postgres-best-practices, 6 vibe skills (+ `/vibe` command), 14 superpowers skills. See SKILLS.md for provenance.
- New `web-engineer` subagent; `horus` gains Step 0 (classify/discover) and a `WEB` pipeline (architect → web-engineer → webapp-testing → reviewer → vibe-test-gate).
- `architect`, `reviewer`, `c-engineer`, `ui-gui-engineer` wired to the new skills; `subagent-driven-dev` knows `web-engineer`.
- `AGENTS.md`: compact Skill Routing & Precedence table (Horus rules win over superpowers/vibe equivalents).
- `scripts/sync_upstream.py`: replace offline editions with verbatim upstream skills (backup + lock file).
- Installers now copy `commands/` and `sync_upstream.py`, and hint at the Playwright setup.
