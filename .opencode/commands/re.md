---
description: "Run HorusREA fast-path CLI reverse engineering (no MCP) on binaries, Electron, APKs, bundles, pcaps, or firmware"
agent: horus
---
Load `horusrea` (and `cpp20-win32-re` only if deep MSVC ABI / x86→x64 C++20 porting is requested).

1. Work on a copy under `${TMPDIR:-/tmp}/re/<name>`, detect format/packing/entropy first, and run the single batched first-move recon command for the target.
2. Search extracted trees with `rg -uu`, collect all versioned IPC/API symbols with `sort -u`, scan PE binaries for both ASCII and UTF-16LE strings, and route large dumps through `horus-context-mode` (`ctx_search`).
3. Report every finding tagged `[seen]` (with exact file/line/symbol/VA), `[inferred]`, or `[unknown]`.

Target / Question: $ARGUMENTS
