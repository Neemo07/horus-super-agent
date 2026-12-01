---
description: "Run HorusREA CLI reverse engineering (24 targets, no MCP) or byte-exact matching decomp (Horus-Decompiler)"
agent: horus
---
Load `horusrea` (and `cpp20-win32-re` only if clean-room x86→x64 modern C++20 porting is requested).

- **Lane 1 — Fast CLI Triage (Default, No MCP):** Work on a copy under `${TMPDIR:-/tmp}/re/<name>`, detect format/packing/entropy first, run the batched first-move recon command, search extracted trees with `rg -uu`, collect all versioned IPC/API symbols (`sort -u`), scan PE binaries for both ASCII and UTF-16LE, page large dumps through `horus-context-mode` (`ctx_search`), and tag every claim `[seen]`, `[inferred]`, or `[unknown]`.
- **Lane 2 — Byte-Exact Matching Decompilation (`Horus-Decompiler`):** Load `references/matching-decomp.md` plus ONLY the matching arch/compiler guide from `references/decomp-guides/`. Confirm legal ownership via OpenCode's `question` tool (`header: "Ownership"`) before importing, then run the `claim_function` → `compile_and_diff` → `score == 0` loop.

Target / Question: $ARGUMENTS
