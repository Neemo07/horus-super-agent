---
description: Run a blind multi-model screenshot council review or reversible UI hillclimb (OpenCode Desktop App native, delegate-skills, or --manual).
---

Load `design-engineering` and read ONLY `.opencode/skills/design-engineering/references/design-hillclimb/SKILL.md` (plus `references/council-operations.md`, `references/reporting.md`, and `references/behavior-pass.md` on demand):

1. Check `.hillclimb/config.md` (and `.hillclimb/rounds.md` if resuming) and run `node ".opencode/skills/design-engineering/references/design-hillclimb/scripts/council.mjs" judges` from the target project.
2. If `$ARGUMENTS` leaves mode, target screen, criteria, council, or budget unresolved, invoke OpenCode's native `question` tool (`header: "Mode"`, options: `Full Climb (Recommended)`, `Council Review (Read-Only)`, `Resume Existing Climb`) together with concise `Coverage`, `Criteria`, `Council` (3 distinct external image-capable models, never your own active model), and `Budget` tabs before capturing or editing anything.
3. Enforce strict blindness and reversibility: double baseline (`0` and `0b`) to measure noise, keep a round only on strict blind majority + zero score drop beyond noise, revert losing commits cleanly (never patch forward), pause via `question` after 2 consecutive losing rounds, and finish with the real-browser behavior pass (`horus-browser` / `webapp-testing`).

Arguments:
$ARGUMENTS
