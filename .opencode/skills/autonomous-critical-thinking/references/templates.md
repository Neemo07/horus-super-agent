# Templates

Copy only what the tier needs.

## Intent brief

```
TIER:           T1 | T2 | T3, because <reason>
GOAL:           <outcome, one sentence>
CONSUMER:       <who or what uses the result>
CONSTRAINTS:    <must / must not>
OUT OF SCOPE:   <what you will leave alone>
DONE WHEN:      <2 to 5 checks that can fail>
HYPOTHESIS:     <expected finding, written before looking>
VERIFIED MEANS: <the artifact that will show it>
```

## Check record

```
CHECK:      <command or action> -> <result>
PROVED:     <established>
NOT PROVED: <still open>
```

## Pre-action gate

```
ACTION:       <exact operation>
BLAST RADIUS: <counted>
ROLLBACK:     <steps, or "none">
DRY RUN:      <preview result>
APPROVAL:     <who approved this exact action, or "none: stopping">
```

## Decision and assumption log

| # | Decision or assumption | Alternative | Why this one | Reversible? | Support (claimed, read, observed, reproduced) |
|---|---|---|---|---|---|

On planned work `plan.py decide` appends these to `findings.md`.

## Report

```
PROOF:  Verified | Partially verified | Unverified. <one-line result>

EVIDENCE:
  <check records or sources>

RESULT:
  <the deliverable, or where it is>

DECISIONS AND ASSUMPTIONS:
  <log rows that matter>

NOT VERIFIED / RISKS:
  <item, why, what would check it>

HYPOTHESIS VS OUTCOME:   (T2, T3)
  <one line>
```

T1 version:

```
PROOF:  Verified. <result>
CHECK:  <command> -> <result>
OPEN:   <anything not covered, or "nothing beyond <scope>">
```

## Fresh-context review dispatch

```
ORIGINAL REQUEST: <verbatim>
ARTIFACTS:        <paths, or the git range>
VERIFY WITH:      <commands>
TASK:             Find where the artifacts fail the request. Cite file:line.
                  Report each finding as defect, evidence, and how to reproduce it.
```

Do not add your explanation, your confidence, or what you expect the reviewer to find.

## Escalation

```
DONE SO FAR:    <facts>
FOUND:          <evidence>
DECISION:       <the exact question>
RECOMMENDATION: <option and reason>
OPTIONS:        <each with its consequence>
```
