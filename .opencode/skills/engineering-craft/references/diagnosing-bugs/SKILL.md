---
name: diagnosing-bugs
description: "Hard-bug & perf diagnosis loop: tight red repro, minimisation, 3-5 falsifiable hypotheses, tagged probes, seam test."
compatibility: opencode, antigravity, dsh
version: "0.9.3-horus"
---

# Diagnosing Bugs (Horus & OpenCode Edition)

A strict 6-phase engineering discipline for hard bugs, flaky races, and performance regressions. Skip phases only when explicitly justified.

When exploring the codebase (only **after** Phase 1 has a red-capable loop), check `GLOSSARY.md` (if present), relevant ADRs, `findings.md`, and `graphify query/path/explain` to map callers and module boundaries.

## Zero-Overlap Routing Boundary
- **`diagnosing-bugs` (this playbook, via `/diagnose` or `engineering-craft`):** Hard bugs, flaky/non-deterministic failures, and performance regressions requiring an engineered tight red-capable feedback loop, delta minimisation, 3–5 ranked falsifiable hypotheses, tagged `[DEBUG-xxxx]` probes, seam-aware regression tests, and verified cleanup.
- **`systematic-debugging`:** General root-cause-first protocol, backward call-stack tracing (`root-cause-tracing.md`), defense-in-depth (`defense-in-depth.md`), condition-based waiting (`condition-based-waiting.md`), and the 3-fix architectural reset. Load both together when a hard bug also requires deep call-stack tracing or multi-layer hardening.
- **`speed-engineer`:** S/M/L web performance architecture sizing & checklists (indexes, N+1, pagination, caching) once a perf regression is measured.
- **`horus-browser` / `webapp-testing`:** Live browser/Electron DOM/console/network reproduction (`horus-browser --session <worktree-id>`) or committed Playwright CI specs (`webapp-testing`).

## Secret Redaction & Context Hygiene
This playbook shows commands, outputs, and captured artifacts. **Redact every secret first** — replace API keys, bearer tokens, cookies, passwords, session IDs, and DSN credentials with `<REDACTED>`. Build loops against environment variables so credentials stay out of scripts and chat output.

- **Large logs / HARs / traces:** Never dump raw logs into chat. Route them through `horus-context-mode` (`ctx_search(queries: [...], path: "...", reverse: true)` for tail-first crash inspection) and quote only the redacted signal lines.
- If redacted output is insufficient to diagnose the bug, say so explicitly and ask the user.

## Phase 1: Build a Feedback Loop

**This is the skill.** Everything else is mechanical. With a **tight** pass/fail signal that goes red on _this exact bug_, bisection, hypothesis testing, and instrumentation are straightforward. Without one, staring at code wastes turns.

Spend disproportionate effort here. **Be aggressive. Be creative. Refuse to give up.**

### Ways to construct one (in roughly this order)
1. **Failing test** at whatever seam reaches the bug: unit, integration, or e2e.
2. **Curl / HTTP script** against a running dev server (credentials via env vars).
3. **CLI invocation** with a fixture input, diffing stdout/stderr against a known-good snapshot.
4. **Browser / UI automation** via `horus-browser` (`--session <worktree-id>`, `open` → `snapshot -i` → console/network capture) or `webapp-testing` (Playwright) asserting on DOM, console, or network.
5. **Replay a captured trace:** Save a redacted real network request, payload, or event log to disk and replay it through the code path in isolation.
6. **Throwaway harness:** Spin up a minimal subset of the system (one service, mocked deps) exercising the bug path with a single call.
7. **Property / fuzz loop:** For "sometimes wrong output", run 1,000 seeded random inputs (or `libFuzzer` / `hypothesis` / `fast-check`) to trap the failure mode.
8. **Bisection harness:** If the bug appeared between two known states (commit, dataset, version), automate "boot at state X → check → exit 0/1" for `git bisect run`.
9. **Differential loop:** Run the same input through old-version vs new-version (or two configs) and diff outputs.
10. **HITL bash script (last resort):** If a human must click or sign in, copy `scripts/hitl-loop.template.sh` (located in this playbook's `scripts/` directory under `.opencode/skills/engineering-craft/references/diagnosing-bugs/scripts/`, `~/.config/opencode/...`, `.agents/...`, or `$DSH_HOME/...`) so human steps remain structured and machine-parseable.

### Tighten the loop
Treat the loop as a product. Once you have _a_ loop, **tighten** it:
- **Faster:** Cache setup, skip unrelated init, narrow test scope (target seconds, not minutes).
- **Sharper signal:** Assert on the exact symptom, not "didn't crash".
- **Deterministic:** Pin clock/time, seed RNG, isolate temp filesystem, freeze/stub external network.

### Non-deterministic / flaky bugs
The goal is not a single lucky repro but a **high reproduction rate**. Loop the trigger 100×, parallelize, add contention/stress, narrow timing windows, or inject controlled delays. A 50%-flake loop is debuggable; a 1%-flake loop is not. Keep raising the rate until it reliably goes red.

### When you genuinely cannot build a loop
Stop and say so explicitly. List what you tried. Do **not** proceed to hypothesize without a loop.
- **In OpenCode (primary `horus`):** Call the native `question` tool (`header: "Repro Loop"`, concise options ≤ 30 chars):
  - `Grant repro env access` — Give access to the environment or fixture where it reproduces.
  - `Share redacted artifact` — Provide a redacted HAR, crash log, core dump, or timestamped trace.
  - `Approve temp telemetry` — Allow scoped, tagged temporary instrumentation in the target env.
- **In Antigravity / DeepSeek Harness:** Present the same three options directly in concise text.

### Completion criterion: a tight loop that goes red
Phase 1 is done ONLY when you can name **one command** you have **already run at least once** (showing the command and redacted output) that is:
- [ ] **Red-capable:** Exercises the actual bug code path and asserts the **user's exact symptom** (red now, green once fixed).
- [ ] **Deterministic:** Same verdict every run (or pinned high flake rate).
- [ ] **Fast:** Seconds, not minutes.
- [ ] **Agent-runnable:** Runs unattended (human only via `scripts/hitl-loop.template.sh`).

If you catch yourself reading code to build a theory before this command exists, **stop.** No red-capable command, no Phase 2.

## Phase 2: Reproduce + Minimise

Run the loop and watch it go red. Confirm:
- [ ] It reproduces the **user's exact failure mode**, not an unrelated nearby error.
- [ ] It reproduces reliably across multiple runs (or at a high pinned flake rate).
- [ ] You captured the exact baseline symptom (error string, wrong output, or timing distribution).

### Minimise (delta-debugging)
Shrink the repro to the **smallest scenario that still goes red**. For large inputs/steps, binary-search (cut halves) first, then prune remaining inputs, callers, config, data, and steps **one at a time**, re-running the loop after each cut. Keep only load-bearing elements.

Done when removing **any** remaining element makes the loop go green. Do not proceed until reproduced **and** minimised.

## Phase 3: Hypothesise

Now inspect the minimised code path (use `graphify query/path/explain` to map callers/callees and invariants). Generate **3–5 ranked falsifiable hypotheses** before testing any of them — single-hypothesis thinking anchors on the first plausible guess.

Each hypothesis MUST state a falsifiable prediction:
> Format: "If `<X>` is the cause, then `<changing Y>` will make the bug disappear / `<changing Z>` will make it worse."

Discard or sharpen any hypothesis that cannot make a concrete prediction.

**Show the ranked list to the user before testing.** In OpenCode primary mode, surface the list cleanly (and if the user is interactive and domain context could immediately rule out candidates, offer a non-blocking `question` checkpoint `header: "Hypothesis"`); proceed with your top-ranked hypothesis if the user is AFK.

## Phase 4: Instrument

Map each probe to one specific prediction from Phase 3. **Change one variable at a time.**

Tool preference:
1. **Debugger / REPL / inspector** if the runtime supports it (one breakpoint beats ten logs).
2. **Targeted boundary probes** at the seam distinguishing Hypothesis A from Hypothesis B.
3. Never "log everything and grep".

- **Tagged debug logs:** Prefix every temporary log with a unique run tag, e.g. `[DEBUG-a4f2]`, so Phase 6 cleanup is a single `git grep`.
- **Hard 2-Strike Diagnosis Reset (Horus rule):** If **2 consecutive probes or fix attempts** contradict your expectation without narrowing the cause, **STOP**. Re-read the full function/module, run `graphify query` on callers/callees, and re-rank Phase 3 hypotheses from raw observed output.
- **Performance Regression Branch:** Logs distort timings. Instead:
  1. Establish a statistical baseline (warmup + median & p95 across N runs via timing harness, `performance.now()`, `hyperfine`, CPU/heap profiler, or `EXPLAIN (ANALYZE, BUFFERS)` for SQL).
  2. Bisect (`git bisect run` with a threshold script) or profile hot frames.
  3. Measure first, optimize second, re-measure on the exact same harness.

## Phase 5: Fix + Regression Test

Write the regression test **before the fix**, provided a **correct seam** exists.

A correct seam exercises the **real bug pattern** as it occurs at the call site. A shallow unit test that mocks away the broken interaction gives false confidence. **If no correct seam exists, that itself is an architectural finding** — document it explicitly and flag it in Phase 6.

When a correct seam exists:
1. Turn the minimised repro into a failing regression test at that seam.
2. Watch it fail (`Red`). If you forced red by mutating code/fixtures, `git diff` against a pristine copy to verify the mutation landed.
3. Apply the minimal root-cause fix (`Green`) — no bundled refactoring.
4. Watch the regression test pass.
5. Re-run the **original (un-minimised) Phase 1 feedback loop** and confirm it goes green.
6. When running under Horus `plan.py`, close the task mechanically via `python <plan.py> done <id> --run "<regression_and_loop_cmd>"` (never tick `[x]` by hand).

## Phase 6: Cleanup & Knowledge Capture

Required before declaring done:
- [ ] Original Phase 1 repro loop passes (observed output, redacted).
- [ ] Regression test passes (or missing seam is explicitly documented).
- [ ] All `[DEBUG-...]` instrumentation removed — verified with `git grep -n '\[DEBUG-'` (0 matches).
- [ ] Throwaway harnesses/scripts deleted (or moved to a clearly-marked debug location) — verified via `git status --short`.
- [ ] Root-cause hypothesis recorded in the commit/PR message, `findings.md`, and (if `ai-memory` is connected) `horus-memory` (`memory_write_page`) so future sessions never repeat the hunt.
