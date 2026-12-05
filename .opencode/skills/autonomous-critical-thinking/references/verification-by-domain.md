# Evidence by kind of work

"Minimum" is the T2 bar. "Strong" is the T3 bar. "Make it fail" shows the check is able to catch something.

| Work | Minimum | Strong | Make it fail | Usually missed |
|---|---|---|---|---|
| New code | Tests run, output read | Boundary, failure-path, ordering and default-value tests written from the requirement | Break the logic on purpose and watch a test go red | Concurrency, empty input, defaults |
| Bug fix | Reproduction fails before, passes after | Same, plus the neighbouring cases that share the cause | Revert the fix and rerun | Other callers of the same function |
| Refactor | Existing tests pass, public behaviour unchanged | Old and new output compared on real inputs | Feed an input the old code rejected | Error types, logging, performance |
| UI | Flow exercised in a real browser or app, console read | Keyboard path, narrow screen, slow network, empty and error states | Force the error state | Screen reader names, long text, right-to-left |
| API or schema | Request and response inspected; invalid input rejected | Old clients still work; permission tested with a second user | Send another user's id | Pagination limits, idempotency |
| Migration or ops | Dry run and counts before and after | Run on a copy, then roll back on the copy | Run it twice | Partial failure halfway, locks, rollback path |
| Security | The attack tried against the fixed code | Second route to the same asset checked | Run the exploit against the old code first | Same flaw elsewhere, error messages leaking data |
| Performance | Measured before and after on the same data | Repeated runs, realistic size, tail latency | Check the benchmark sees an added delay | Warm cache hiding the real cost |
| Reverse engineering | Claim tied to an address or byte sequence you read | Confirmed by a second tool or a dynamic trace | Predict an unseen branch, then look | Compiler-generated code read as intent |
| Research | Each key claim tied to a dated source you opened | Two independent primary sources; conflicts reported | Search for the opposite claim | Sources that copy each other |
| Data analysis | Row counts, nulls, duplicates, ranges; one figure recomputed by hand | Second query or tool reproduces the result | Check that a filtered-out row stays out | Time zones, join fan-out, units |
| Calculation | Units and order of magnitude | Recomputed from raw inputs, inputs shown | Plug in a case with a known answer | Rounding, currency, percent of what |
| Plan or spec | Each done-when item maps to a section | Pre-mortem: it failed in three months, why? Top causes addressed | Walk one unhappy user through it | Migration, ownership, what happens on failure |
| Writing | Request checked line by line, facts checked | Read cold as the intended reader | Ask what the reader would do next | Claims without a source |

## Absence claims

"Nothing else calls this", "no secrets in the repo", and "the log shows no errors" need a control: run the same search for something you know is there. An empty result from a broken query looks identical to a clean one.
