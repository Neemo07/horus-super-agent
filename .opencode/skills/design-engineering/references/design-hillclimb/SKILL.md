---
name: design-hillclimb
description: Blind multi-model screenshot council for UI hillclimbs and independent design reviews.
license: MIT
compatibility: opencode, antigravity, dsh
metadata:
  source: amElnagdy/design-hillclimb
  version: "0.12.0-horus"
---

# Design Hillclimb (OpenCode Desktop App & Horus Edition)

You build and verify while independent image-capable models judge screenshots against a shared brief. Never score your own work, fill a missing seat yourself, or silently substitute a model, and keep every judge blind to other votes, your reasoning, and which capture is newer.

## Choose the mode from the request

- **Full climb** when asked to hillclimb or improve a screen through repeated judging: establish a double baseline, test reversible changes, and keep only proven improvements.
- **Council review** when asked for an independent assessment: score the current screen once per judge, report findings, and stop without cleanup, commits, comparisons, or edits (using temporary storage outside the project for read-only reviews).
- **Resume** when asked about an existing climb: read `.hillclimb/rounds.md`, briefs, `summary.json`, `verdicts/`, and the last kept working state first, then continue only from the next authorized unfinished step. When asked for a decision or report alone, rely strictly on saved evidence, label proposed actions as pending, and never call judges, edit files, or revert anything.

Start with **Council review** whenever implementation intent is ambiguous, and respect narrower user scope throughout.

## Set up a new review or climb (Interactive `question` Poll)

Check any saved `.hillclimb/config.md` and inspect the repo before polling, then run:

```sh
node ".opencode/skills/design-engineering/references/design-hillclimb/scripts/council.mjs" judges
```

from the target project to discover eligible native OpenCode models (`opencode models`) and any configured `delegate-skills` lanes.

**Use OpenCode's native `question` tool** (never plain-text chat question lists; `header` <= 12 chars, `options[].label` <= 30 chars, recommended choice first, `custom: true` default; subagents escalate via `STATUS: NEEDS_DECISION` + `DECISION_OPTIONS`) to resolve all open setup choices in one pass before capturing, editing, or dispatching:

1. **Scope & Coverage (`header: "Coverage"`):** Confirm the target screen, exclusions, the user's complaint in their own words, languages (including RTL if in scope), themes (light/dark), viewports, and UI states. Only explicitly settled decisions receive protection.
2. **Rubric (`header: "Criteria"`):** Propose 3–5 screen-specific criteria with a one-line definition of success for each; every judge also gives an `overall` score (0–10) and a one-sentence `verdict`.
3. **Council (`header: "Council"`):** Offer eligible choices from `council.mjs judges`, preferring **3 image-capable models from different makers while excluding your active session model** (native OpenCode `alias=provider/model` through OpenCode Desktop App's connected providers, `delegate-skills` lanes, or `--manual`). Confirm image support and user permission to share screenshots with those providers. If the user declines automated judges, skip discovery and mention `--manual` once; without independent judges, stop the climb and offer unscored cleanup only if they asked for edits.
4. **Budget (`header: "Budget"`):** For a climb, propose up to 4 rounds with reports between rounds and state call cost upfront: 3 judges cost 6 calls for the double baseline plus 6 per round (3 score + 3 blind compare), alongside retries or survivor checks, while a single review costs 3 calls.

Follow [council operations](references/council-operations.md) for commands, storage, retries, and manual judging. Save the agreed council and coverage to `.hillclimb/config.md` when permitted, and keep `.hillclimb/` out of version control.

## Capture and score

Capture every agreed state reproducibly using the project's existing browser tooling, `horus-browser` (isolated `--session` screenshots), or `webapp-testing` (`with_server.py` + Playwright), inspecting each screenshot yourself before judging. Include a neutral `manifest.json` describing state, language, theme, and viewport with matching relative paths across versions while excluding private data, version clues, and unrelated files.

For a **full climb** only, fix obvious measurable defects within scope before scoring, ask via `question` about unknown product facts, and log that pre-baseline cleanup separately so the original screen stays distinct from the scored baseline.

Fill [the scoring brief](assets/brief-template.md) into `<council-dir>/brief.md` and, for climbs, [the comparison brief](assets/compare-template.md) into `<council-dir>/compare-brief.md`, keeping product context, settled decisions, criterion meanings, and output JSON schemas identical.

- **Review:** Score once, check every finding against the screenshots, deliver [the report](references/reporting.md), and stop.
- **Climb:** Score identical baseline captures twice (`0` and `0b`), treat round `0` as the starting point, and compute noise via `council.mjs noise <c> 0 0b` with a floor of `1` (`max(measured_noise, 1)`). Report the baseline with key screenshots, then freeze criteria, briefs, and council (any change requires a fresh council directory and double baseline on the last kept screen).

## Run a climb

1. Verify every judge finding against the actual screenshots, prioritizing defects flagged by multiple judges and high-severity issues while considering removal of unnecessary elements within scope. Apply `ui-ux-design-systems` and `design-engineering` craft rules cleanly.
2. Keep changes independently reversible (one commit per fix when authorized, protecting unrelated work, and polling via `question` before initializing Git). Capture and inspect all changed views and fix visible breakage before running the council.
3. Run `council.mjs score`, `council.mjs compare`, and `council.mjs diff` against the **last kept** round; incomplete evidence leaves the decision pending without charging a loss.
4. **Keep** the candidate only when a strict majority of the full council picks `new` AND no score (criterion or `overall`) from any judge drops by more than `noise`. Ties fail, whereas a drop equal to `noise` is allowed.
5. **Otherwise revert** the losing changes rather than patching forward. When clearly separable fixes survive, recapture and judge the survivors once as `<n>r` against the same kept round, keeping them only if they pass both checks (otherwise revert the entire round).
6. Update `.hillclimb/rounds.md` and deliver [the round report](references/reporting.md) with key before/after screenshots, counting `<n>r` inside round `n`.

## Stop, pause and finish

Evaluate the last kept screen after baseline and after every decided round:
- **Success stop:** Every judge scores `overall >= 9` with zero `high`-severity findings.
- **Budget stop:** Report what remains and poll via `question` (`header: "Budget"`, options: `Finish & Verify (Recommended)`, `Extend +2 Rounds`, `Stop Without Changes`).
- **Two-loss pause (hard rule):** Pause after **two consecutive rounds with nothing kept**, even under instructions to continue automatically, explain both losses, open findings, remaining budget, and a genuinely different next attempt, and wait via `question` (`header: "Paused"`, options: `Try New Approach (Recommended)`, `Stop & Verify Kept`, `Adjust Scope/Brief`).

Once the climb ends, run [the behavior pass](references/behavior-pass.md) (`horus-browser` / `webapp-testing`), pair with read-only Horus `reviewer` when code review is in scope, record evidence via `plan.py done` inside multi-step `task_plan.md` plans, and deliver the final report while staying strictly within user authorization for commits, external review, pushes, PRs, and deployment.
