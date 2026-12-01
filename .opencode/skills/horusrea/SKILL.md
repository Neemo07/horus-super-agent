---
name: horusrea
description: "CLI RE (24 targets, no MCP) + byte-exact matching decomp (Horus-Decompiler, x86/PE/ELF/console ABIs)."
compatibility: opencode, antigravity, dsh
version: "0.9.8-horus"
---

# HorusREA + Horus-Decompiler: Unified Reverse Engineering & Byte-Exact Decompilation

Two complementary lanes in one zero-bloat skill:
- **Lane 1 — Fast-Path CLI Triage (Default, Zero MCP):** Reverse engineer shipped binaries, archives, bundles, mobile apps, bytecode, pcaps, SQLite, and firmware with plain local CLI tools and built-in Python 3.
- **Lane 2 — Byte-Exact Matching Decompilation (`Horus-Decompiler`):** Produce C/C++ that compiles with the original compiler to the **exact same machine-code bytes** (`score == 0`) across Windows PE, Linux ELF, and console ROMs/forks (N64, PS1, PS2, GBA, GameCube/Wii, DS, Switch).

## Zero-Overlap Routing Boundary
- **`horusrea` Lane 1 (default, via `/re`):** Fast CLI-first triage across 24 targets — zero MCP required (`references/target-router.md`).
- **`horusrea` Lane 2 (`references/matching-decomp.md` + `references/decomp-guides/`):** Byte-for-byte matching decompilation (`decomp` MCP or offline arch/compiler matching guides for x86/MSVC, ELF/GCC, MIPS, PPC, ARM/Thumb, AArch64, IDO, KMC, MWCC, agbcc).
- **`cpp20-win32-re`:** Clean-room **x86→x64 (`_WIN64`) modern C++20 porting**, `static_assert(sizeof/offsetof)` layout verification, and Win32/DirectX reconstruction (use when *porting* to modern x64 C++20 rather than byte-matching an old compiler).
- **`security-audit`:** Defensive AppSec, OWASP/CWE, RLS, C/C++ mitigations, and CI/CD security auditing.
- **`horus-browser`:** Live website or Electron CDP/BiDi DOM, network, and runtime inspection.

## Core Rules & Traps (Both Lanes)
- **Authorized local copies only:** Never download copyrighted binaries/ROMs or point to download sites. Work on a copy (`cp -c` on macOS APFS, `cp --reflink=auto` on Linux, else `cp`) under `${TMPDIR:-/tmp}/re/<name>`.
- **Detect before disassembling:** Run `file -b T`, magic-byte checks, and packer/encryption checks (`upx -t`, FairPlay `cryptid`, entropy `>7.2`) first. Run the cheapest inventory next; decompile or read disassembly only after narrowing scope.
- **Hidden bundle paths:** `rg` skips hidden/ignored directories while bundlers hide code under `.webpack/`, `.vite/`, `.next/`. Always search extracted trees with `rg -uu`.
- **Never `cat` huge or minified files:** Slice with `rg -o '.{0,200}NEEDLE.{0,200}' F | head`. Dump disassembly once to `$D/dis.txt`, then grep that file.
- **Batch probes into ONE shell call:** Chain independent read-only checks with `;` and quoted `echo '--- name'` markers (zsh expands bare `==x`). Cap every stream with `head` or `-m`.
- **Versioned-symbol trap:** Collect ALL matching IPC/API channel names (`sort -u`) before stopping so `head` never hides `v2` behind legacy `v1`.
- **Windows UTF-16LE trap:** PE binaries store most UI/API/path strings in UTF-16LE. Always pair `strings -a -n 6` with `strings -el -n 6` (or the built-in Python 3 fallback in `references/target-router.md`).
- **Evidence discipline:** Tag every claim **`[seen]`** (`file:line`, `symbol+0xoff`, or VA/RVA), **`[inferred]`**, or **`[unknown]`** (`unfound != absent`; `static != runtime proof`). Never claim a reconstruction is byte-matched without `score == 0`.
- **Turn budget (Lane 1):** Aim for 2–4 tool calls (1 batched recon call, 1–2 targeted slices, then answer).

## Horus Super-Upgrades (OpenCode / Antigravity / DeepSeek Harness)
1. **Context Mode Paging (`horus-context-mode`):** Route huge `$D/dis.txt` dumps, `jadx`/`ilspycmd`/`asar` trees, `tshark` outputs, or large `objdiff` diffs through `ctx_search` / `ctx_execute` instead of flooding chat context.
2. **Graph Indexing (`graphify`):** When an extracted JS/TS/Java/C#/decompiled tree exceeds 15 files, run `graphify extract "$X" --code-only` and query via `graphify query/path/explain`.
3. **Evidence-Gated Rebuilds (`planning-with-evidence`):** Close clean-room rebuilds via differential test `plan.py done <id> --run "<diff_cmd>"` (or `score == 0` byte match in Lane 2).
4. **Tri-Harness Consent Gate:** Never silently install RE tools or `Horus-Decompiler`, and never import a target without user confirmation that it is their own legally obtained copy — ask via OpenCode's native `question` tool (`header: "RE Tool"` / `"Ownership"`, labels ≤ 30 chars) or plain-text confirmation in Antigravity / DeepSeek Harness.
5. **Live Web/Electron Bridge:** For live websites or Electron `--remote-debugging-port` runtime inspection, switch to `horus-browser` (`--session <worktree-id>`).

## Lane 1 — First Moves (One Call Each — Paste & Run)

**Mach-O (macOS):**
```sh
T=./bin; D=${TMPDIR:-/tmp}/re/$(basename "$T"); mkdir -p "$D"; file -b "$T"; lipo -info "$T" 2>/dev/null; otool -L "$T"; echo '--- EXPORTS'; nm -gU "$T" 2>/dev/null | c++filt | head -150; echo '--- IMPORTS'; nm -u "$T" 2>/dev/null | rg -v '^__Z|napi_' | tr '\n' ' '; echo; echo '--- STRINGS'; strings -a -n 6 "$T" | rg -v '^[_$.]' | head -400; ARCH=$(lipo -archs "$T" 2>/dev/null | awk '{print $1}'); if [ -n "$ARCH" ]; then otool -arch "$ARCH" -tV "$T"; else otool -tV "$T"; fi > "$D/dis.txt"; echo '--- FUNCS'; rg '^[_a-zA-Z].*:$' "$D/dis.txt" | rg -v '^_?_?Z?N?St3' | head -150
```

**ELF (Linux):**
```sh
T=./bin; D=${TMPDIR:-/tmp}/re/$(basename "$T"); mkdir -p "$D"; file -b "$T"; readelf -hW "$T" | rg 'Class|Machine|Type|Entry'; readelf -dW "$T" | rg 'NEEDED|RPATH|RUNPATH'; echo '--- EXPORTS'; nm -DC --defined-only "$T" 2>/dev/null | head -150; echo '--- IMPORTS'; nm -Du "$T" 2>/dev/null | awk '{print $2}' | tr '\n' ' '; echo; echo '--- STRINGS'; strings -a -n 6 "$T" | rg -v '^[_$.]' | head -400; (llvm-objdump -d --no-show-raw-insn --symbolize-operands -C "$T" 2>/dev/null || objdump -d -M intel -C "$T") > "$D/dis.txt"; echo '--- FUNCS'; rg '^[0-9a-f]+ <.*>:$' "$D/dis.txt" | head -150
```

**PE (Windows `.exe`/`.dll`):**
```sh
T=./bin.exe; D=${TMPDIR:-/tmp}/re/$(basename "$T"); mkdir -p "$D"; file -b "$T"; (llvm-objdump -p "$T" 2>/dev/null || objdump -p "$T") | rg 'DLL Name|Export|Entry|Section|^\s+[0-9a-f]+\s+[0-9]+' | head -200; echo '--- PDB'; strings -a "$T" | rg -i '\.pdb$' | head -10; echo '--- ASCII'; strings -a -n 6 "$T" | rg -v '^[_$.]' | head -250; echo '--- UTF16LE'; (strings -el -n 6 "$T" 2>/dev/null || python3 -c 'import re,sys; d=open(sys.argv[1],"rb").read(); print("\n".join(m.decode("utf-16le") for m in re.findall(b"(?:[\x20-\x7e]\x00){6,}", d)[:250]))' "$T") | head -250
```

**Electron (`app.asar`):**
```sh
A=./app.asar; X=${TMPDIR:-/tmp}/re/asar; rm -rf "$X"; npx -y @electron/asar extract "$A" "$X" && jq '{name,version,main}' "$X/package.json"; find "$X" -path '*/node_modules' -prune -o -type f \( -name '*.js' -o -name '*.cjs' -o -name '*.mjs' -o -name '*.node' \) -print | head -60; ls "${A}.unpacked/node_modules" 2>/dev/null; echo '--- BRIDGE'; rg -uu -l --glob '!node_modules' 'exposeInMainWorld' "$X"; echo '--- IPC'; rg -uu -o --glob '!node_modules' '[\x22\x27][a-z][a-z0-9_-]*:[a-z0-9:_-]+[\x22\x27]' "$X" | sort -u | head -120
```

**Android APK:**
```sh
A=./app.apk; X=${TMPDIR:-/tmp}/re/apk; unzip -l "$A" | rg 'classes.*\.dex|lib/.*\.so|assets/.*bundle|AndroidManifest\.xml' | head -60; if command -v aapt2 >/dev/null 2>&1; then aapt2 dump badging "$A" | head -25; else apktool d -f --no-src -o "$X-res" "$A" >/dev/null && head -60 "$X-res/AndroidManifest.xml"; fi
```

**Go:** `go version -m T` (fallback: `strings -a T | rg -m1 -A200 'Go buildinf'`).

## Progressive-Disclosure References
- **24-Target CLI Router & Python Fallbacks:** Load `references/target-router.md`.
- **Byte-Exact Matching Decompilation (`Horus-Decompiler`):** Load `references/matching-decomp.md` for the `decomp` MCP loop (`claim_function` → `compile_and_diff` → `score == 0`), diff-marker → C hypothesis table, stall investigation protocol, and OpenCode/Antigravity/DSH setup.
- **20 Architecture & Compiler Matching Guides (`references/decomp-guides/`):** Load ONLY the matching guide(s): `x86.md`, `cpp.md`, `structs.md`, `data.md`, `objdiff.md`, `fork.md`, `similarity.md`, `naming.md`, `m2c.md`, `mips.md`, `ppc.md`, `arm.md`, `aarch64.md`, `gcc-kmc.md`, `ido.md`, `mwcc.md`, `agbcc.md`, `n64.md`, `psx.md`, `ps2.md`.
