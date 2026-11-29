---
description: "Run the 6-phase Diagnosing Bugs loop for hard bugs, flaky races, and performance regressions"
agent: horus
---
Load `engineering-craft` and read its `references/diagnosing-bugs/SKILL.md` playbook (pair with `systematic-debugging` only if deep call-stack tracing or multi-layer hardening is also needed).

1. Redact all secrets (`<REDACTED>`) and route large logs/HARs/traces through `horus-context-mode` (`ctx_search(..., reverse: true)`).
2. Build and tighten a fast, deterministic, red-capable Phase 1 feedback loop BEFORE forming code theories (use `horus-browser --session` for UI bugs, `git bisect run` for regressions, or `scripts/hitl-loop.template.sh` as last resort). If no loop can be built, stop and use OpenCode's `question` tool (`header: "Repro Loop"`).
3. Reproduce and delta-minimise, rank 3–5 falsifiable hypotheses, instrument one variable at a time with `[DEBUG-xxxx]` tags (or statistical timing/profiling for perf), lock down with a seam-level regression test, verify `[DEBUG-` cleanup via `git grep`, and close via `plan.py done --run`.

Bug / Performance Symptom: $ARGUMENTS
