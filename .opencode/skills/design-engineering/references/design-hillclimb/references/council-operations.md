# Council operations

Run commands from the **target project** and point `cli` at this playbook's script:

```sh
cli=".opencode/skills/design-engineering/references/design-hillclimb/scripts/council.mjs"
```

Create one fresh council directory (`c`) per review or climb, such as `.hillclimb/pricing/council`, or use a temporary directory when running a read-only review with no project writes. Keep each capture in its own immutable evidence folder outside the council directory, and leave `.hillclimb/` out of version control.

Record the council path, budget, accepted round, commit IDs, evidence paths, noise, retries, and consecutive losses in `.hillclimb/rounds.md` during a climb. When resuming, reconcile that log against the real working tree so an unexecuted rollback stays marked pending and unrelated changes stay untouched.

## Judge backends (OpenCode Desktop App native, delegate-skills, or manual)

1. **OpenCode Desktop App / CLI native (recommended, zero extra plugins):**
   Run `node "$cli" judges` to list models from your already-connected OpenCode providers (`opencode models`). Pick 3 image-capable models from different makers (excluding your active coding model) and pass them as `alias=provider/model`:
   ```sh
   judges="gpt=openai/gpt-5,gemini=google/gemini-2.5-pro,grok=xai/grok-4"
   ```
   `council.mjs` spawns each judge in parallel via `opencode run` inside its own isolated private `git` copy of the screenshots with an inline strictly read-only `OPENCODE_CONFIG_CONTENT` (`instructions: []`, `horus-context-mode` MCP disabled, edit/write/shell/question/subagent/network tools denied), `--variant high` by default (override with `--variant <tier|none>`), `--archived` when supported so OpenCode Desktop App's session sidebar stays clean, and post-run `git status --porcelain` tamper verification.
   Once round `0` (or `review`) saves `council.json`, subsequent rounds, `compare`, and single-judge retries only need the short aliases (`--judges gpt,gemini,grok` or `--judges gemini`).
2. **`delegate-skills` lanes:** Pass lane names directly (`--judges judge-a,judge-b,judge-c`). `council.mjs` discovers installed `delegate-skills` across the active client's project and global skills directories (OpenCode, Antigravity, DSH) as well as `DELEGATE_SKILLS_DIR`.
3. **Manual judging (`--manual`):** Works with zero CLIs or extra plugins.

## Commands

Pass the agreed judges (`judges`) and rubric keys (`keys`, omitting `overall`) as comma-separated lists after copying the filled scoring template to `$c/brief.md` (and the comparison template to `$c/compare-brief.md` for climbs). Run commands sequentially because the script already dispatches all judges in parallel within each call.

For a one-time review of `shots`:

```sh
node "$cli" score "$c" review "$shots" --judges "$judges" --criteria "$keys"
```

For a full climb, measure the baseline on the same evidence twice:

```sh
node "$cli" score "$c" 0 "$shots" --judges "$judges" --criteria "$keys"
node "$cli" score "$c" 0b "$shots" --judges "$judges"
node "$cli" noise "$c" 0 0b
```

For each candidate `n`, set `kept` to the last accepted round, `old` and `new` to their respective evidence folders, and `noise` to the measured value or `1` if zero:

```sh
node "$cli" score "$c" "$n" "$new" --judges "$judges"
node "$cli" compare "$c" "$n" "$old" "$new" --judges "$judges"
node "$cli" diff "$c" "$kept" "$n" --noise "$noise"
```

## Manual judging

Add `--manual` to each `score` and `compare` command when judging manually, handing each judge only its printed work folder while keeping the blind mapping and other replies private. Save each full reply to the indicated `final.txt`, then run `node "$cli" collect "$c" "$n" score` or `node "$cli" collect "$c" "$n" compare` with the matching round label (`review`, `0`, `0b`, `1`, `1r`).

## Check results before proceeding

Inspect `round-<n>/<score-or-compare>/summary.json` and the files under `verdicts/`, routing large raw `.log` files through `horus-context-mode` (`ctx_search`) instead of dumping them into context. Because a command can exit `0` with missing replies, verify every expected judge, criterion key, overall score, blind vote, severity label, and manual judge identity before acting (and for legacy runs without fingerprints, confirm the captures match).

- If any reply or required score is missing, leave the decision pending; a complete JSON verdict still counts after a relay disconnect, while any detected judge file edit (`readOnlyViolation: true`) disqualifies that reply.
- Retry a transient failure once with only the failed judge name(s) in `--judges` on the same round and unchanged evidence so existing votes and blind assignments stay intact, or collect again once a late manual reply arrives. Inspect `results/<judge>.log` when no reply comes back, and if the failure persists use OpenCode's `question` tool so the user can decide whether to wait or change the council.
- When changing the rubric, brief, or council, keep the old history untouched in its directory, start a fresh council directory, rebaseline the last kept screen twice under the new agreement, and carry forward the remaining round budget.
- Base keep/revert calls on both the blind majority and the score diff because preference alone never approves a candidate; if the CLI rejects mismatched captures, restore the matching evidence or rescore in a fresh round.
