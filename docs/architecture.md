# Architecture & Execution Engine (detail)

Full detail behind the [README architecture summary](../README.md#architecture--execution-engine).

## Adaptive Pipeline Routing

Horus picks the smallest pipeline that satisfies the request:

| Pipeline | Trigger | Sequence |
| :--- | :--- | :--- |
| `TRIVIAL` | ≤ 1 file touched | worker → verify |
| `STANDARD` | Multi-file feature or refactor | `architect` → parallel worker wave → `reviewer` |
| `REVERSE-ENGINEERING` | Binary / PE / legacy C++ port | `re-analyst` (Ghidra/IDA spec) → `c-engineer` → `reviewer` |
| `WEB` | Web product or full-stack slice | `architect` (`vibe-spec-plan` + `speed-engineer`) → `web-engineer` (+ `ui-gui-engineer`) → Playwright E2E → `reviewer` → `vibe-test-gate` |
| `CORE + UI` | Native desktop application | `architect` freezes contract → parallel `c-engineer` + `ui-gui-engineer` → integration build → `reviewer` |
| `AUDIT / HARDENING` | Security or codebase audit | `senior-engineering-partner` (`AUDIT:`) / `security-audit` → user selects fixes → worker wave → `reviewer` |

## 3-Attempt Escalating Retry Circuit Breaker

1. **Attempt 1:** Re-dispatch worker with only `BLOCKERS`/`MAJORS` at exact `file:line`.
2. **Attempt 2:** Refresh Graphify slice, attach exact failing stderr/logs, challenge the root-cause hypothesis, re-dispatch.
3. **Attempt 3 (Circuit Breaker):** `plan.py block <id> "<reason>"` and pause with an interactive poll (*Expand Scope & Retry*, *Alternative Approach*, or *Keep Blocked & Handoff*).

## Wave contract

- Every task declares `OWNED_FILES`; only strictly disjoint file sets run concurrently.
- The primary agent alone runs `plan.py start/done` and dispatches `reviewer`.
- Workers return compact Dispatch/Result envelopes; `reviewer` verdicts are `PASS`/`FAIL` with `file:line` evidence.
- `[T3]` (high-stakes) changes are reviewed even on the trivial pipeline and need a hypothesis plus two different passing checks (see `autonomous-critical-thinking`).
