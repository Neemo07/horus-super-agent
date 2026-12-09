## Summary

<!-- What changes and why, in 2–4 sentences. Link the issue it addresses. -->

## Evidence (required — Horus is proof-gated)

- [ ] `python scripts/validate_horus.py` passes
- [ ] `python -m unittest discover -s tests` passes (note any new skips)
- [ ] `python -m ruff check scripts tests` passes
- [ ] `python scripts/gen_skills_index.py --check` passes (if skills/README counts touched)
- [ ] `CHANGELOG.md` updated (Unreleased section)

## Notes for reviewers

<!-- Compatibility impact: Python versions, harnesses (OpenCode V1/V2, Antigravity, DSH),
     installer behaviour changes, anything intentionally deferred. -->
