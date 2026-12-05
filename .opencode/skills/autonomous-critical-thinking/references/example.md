# Worked example (T3)

An invented scenario. The names and numbers are illustrations, not data.

**Request:** "Signups sometimes create two accounts for one email. Fix it."

## Tier and intent

T3: the fix may delete rows from a live table.

```
GOAL:           One account per email address, including existing data.
OUT OF SCOPE:   Login flow, email verification.
DONE WHEN:      1) concurrent signups yield one account; 2) existing duplicates resolved
                without losing orders; 3) the database itself rejects a second one.
HYPOTHESIS:     check-then-insert race; fewer than 20 duplicate pairs.
VERIFIED MEANS: a concurrency test that fails today and passes after, plus row counts.
```

Blind spots: `A@x.com` against `a@x.com`; soft-deleted users; orders attached to either copy.

Default: treat addresses as case-insensitive (conventional, and reversible before the index exists). Logged with `plan.py decide`.

## Plan

```
- [ ] T1.1 Fix the signup race, test first | accept: `pytest -q tests/test_signup_race.py`
- [ ] T1.2 [T3] Merge duplicates and add unique index | accept: `pytest -q tests/test_migration.py` | deps: T1.1
```

The `T1.1` test is written and watched failing before any fix. `plan.py` closes the task only after the same pinned command passes.

## What challenge turned up

The hypothesis said fewer than 20 pairs. A read-only count showed 311, mostly from one import job. The gap mattered: a second write path ignores the signup code, so fixing the handler alone would not have met done-when 1. Only the index covers both.

## Pre-action gate

```
ACTION:       migration 0042 against production
BLAST RADIUS: 311 user rows merged, 1,204 orders re-pointed (counted by query)
ROLLBACK:     restore from the pre-migration snapshot; later writes would be lost
DRY RUN:      run on a copy; order total unchanged
APPROVAL:     none
```

No approval covers deleting production rows, so the agent stops and asks. It recommends running in a low-traffic window after a snapshot, and says what is lost if a rollback is needed.

## Report

```
PROOF: Partially verified. Fix and migration ready; production not touched.

EVIDENCE:
  CHECK: race test, before -> 2 rows (fails); after -> 1 row (passes)
  PROVED: two concurrent requests cannot both insert
  NOT PROVED: behaviour with more than two writers or across read replicas
  CHECK: migration on a copy -> 311 merged, order total identical
  PROVED: no order lost on that snapshot
  NOT PROVED: duplicates created after the snapshot; lock duration under load

DECISIONS: emails compared case-insensitively; oldest account kept.
RISKS: the import job will now get errors on duplicates and needs handling.
HYPOTHESIS VS OUTCOME: race confirmed; 311 pairs, not <20, because of a second write path.
```
