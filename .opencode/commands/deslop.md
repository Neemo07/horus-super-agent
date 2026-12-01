---
description: "Simplify or refactor code with anti-ai-slop-writing (Lane 2): minimal delta, inline 1-use helpers, check_code_slop.py"
agent: horus
---
Load `anti-ai-slop-writing` (Lane 2 — `references/anti-slop-code.md`).

1. Answer the 3 Minimal Delta questions first (minimal delta, existing codebase idioms verified on disk / `graphify`, and what must NOT be touched).
2. Inline one-use helpers/wrappers/single-impl interfaces (verifying callers via `graphify query` or `git grep` first), remove impossible internal error guards while preserving real boundary & C/C++ UB/security checks, and strip syntax-restating comments.
3. Run `scripts/check_code_slop.py --diff` (or on target files) plus the repo's real build/test suite before finishing.

Target Files / Refactor Goal: $ARGUMENTS
