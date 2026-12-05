---
description: Run a task, or audit finished work, with risk tiers, checks that can fail, and a proved / not-proved report.
---

Load and follow the `autonomous-critical-thinking` skill.

1. If `$ARGUMENTS` describes new work, pick its tier (state it in one line with the reason), write the intent brief, then carry the work out to that tier's bar.
2. If `$ARGUMENTS` is empty or asks for an audit, treat the current `git diff` and `task_plan.md` as the artifact: recover the original request, run the checklist, run `plan.py verify --strict` when a plan exists, and dispatch `reviewer` with the request and file paths only for T3 work.
3. Report in the skill's order: status, evidence, result, decisions, not verified.

Arguments:
$ARGUMENTS
