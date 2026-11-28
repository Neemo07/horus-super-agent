---
name: horusrea
description: "CLI reverse engineering (no MCP): PE/ELF/Mach-O, Electron, APK/IPA, Go/Rust/.NET/WASM, pcaps."
compatibility: opencode, antigravity, dsh
version: "0.9.2-horus"
---

# HorusREA: Fast-Path CLI Reverse Engineering

Reverse engineer shipped software with plain local CLI tools and built-in Python 3 — **zero MCP servers required**. Treat all analysis as authorized local inspection for understanding, interoperability, auditing, or clean-room rebuilding.

## Zero-Overlap Routing Boundary
- **`horusrea` (this skill):** Fast CLI-first binary, archive, bundle, mobile, bytecode, network, SQLite, and firmware triage across 24 targets (zero MCP).
- **`cpp20-win32-re`:** Deep MSVC ABI reconstruction, x86→x64 (`_WIN64`) C++20 porting, `static_assert(sizeof/offsetof)` layout verification, and Win32/DirectX clean-room reimplementation (consumes `horusrea` or Ghidra evidence).
- **`security-audit`:** Defensive AppSec, OWASP/CWE, RLS, C/C++ mitigations, and CI/CD security auditing.
- **`horus-browser`:** Live website or Electron CDP/BiDi DOM, network, and runtime inspection (prefer over ad-hoc Playwright scripts).

## Core Rules & Traps
- **Work on a copy:** Copy targets first (`cp -c` on macOS APFS, `cp --reflink=auto` on Linux, else `cp`). Extract under `${TMPDIR:-/tmp}/re/<name>` and reuse existing extractions.
- **Detect before disassembling:** Run `file -b T`, magic-byte checks, and packer/encryption checks (`upx -t`, FairPlay `cryptid`, entropy `>7.2`) first. Run the cheapest inventory next; decompile or read disassembly only after narrowing scope.
- **Hidden bundle paths:** `rg` skips hidden/ignored directories while bundlers hide code under `.webpack/`, `.vite/`, `.next/`. Always search extracted trees with `rg -uu`.
- **Never `cat` huge or minified files:** Slice with `rg -o '.{0,200}NEEDLE.{0,200}' F | head`. Dump disassembly once to `$D/dis.txt`, then grep that file.
- **Batch probes into ONE shell call:** Chain independent read-only checks with `;` and quoted `echo '--- name'` markers (zsh expands bare `==x`). Cap every stream with `head` or `-m`.
- **Versioned-symbol trap:** When tracing IPC channels, API endpoints, or handlers, collect ALL matching names (`sort -u`) before stopping — a `head` cutoff can report a legacy `v1` channel while `v2` is active.
- **Windows UTF-16LE trap:** PE binaries store most UI/API/path strings in UTF-16LE, which plain `strings` misses. Always pair `strings -a -n 6` with `strings -el -n 6` (or the Python 3 fallback in `references/target-router.md`).
- **Evidence discipline:** Tag every claim **`[seen]`** (cite `file:line`, `symbol+0xoff`, or VA/RVA), **`[inferred]`**, or **`[unknown]`** (`unfound != absent`; `static reading != runtime proof`).
- **Turn budget:** Aim for 2–4 tool calls (1 batched recon call, 1–2 targeted slices, then answer). Stop once every asked item has direct evidence.

## Horus Super-Upgrades (OpenCode / Antigravity / DeepSeek Harness)
1. **Context Mode Paging (`horus-context-mode`):** Route huge `$D/dis.txt` dumps, `jadx`/`ilspycmd`/`asar` trees, or `tshark` outputs through `ctx_search` / `ctx_execute` instead of flooding chat context.
2. **Graph Indexing (`graphify`):** When an extracted JS/TS/Java/C#/decompiled tree has `>15` files, run `graphify extract "$X" --code-only` and query via `graphify query/path/explain` before brute-force grepping.
3. **Evidence-Gated Rebuilds (`planning-with-evidence`):** When rebuilding or porting a reversed feature, write a differential test (original vs. clean-room output) and close the task via `plan.py done <id> --run "<diff_cmd>"`.
4. **Tool-Install Consent Gate:** A missing tool is never a blocker — use the row fallback or built-in `python3` first. Never silently run `brew`/`apt`/`npm -g`/`pipx`/`dotnet tool`; ask via OpenCode's `question` tool (`header: "RE Tool"`) or plain-text confirmation in Antigravity / DeepSeek Harness.
5. **Live Web/Electron Bridge:** For live websites or Electron `--remote-debugging-port` runtime inspection, switch to `horus-browser` (`--session <worktree-id>`).

## First Moves (One Call Each — Paste & Run)

**Mach-O (macOS):**
```sh
T=./bin; D=${TMPDIR:-/tmp}/re/$(basename "$T"); mkdir -p "$D"; file -b "$T"; lipo -info "$T" 2>/dev/null; otool -L "$T"; echo '--- EXPORTS'; nm -gU "$T" 2>/dev/null | c++filt | head -150; echo '--- IMPORTS'; nm -u "$T" 2>/dev/null | rg -v '^__Z|napi_' | tr '\n' ' '; echo; echo '--- STRINGS'; strings -a -n 6 "$T" | rg -v '^[_$.]' | head -400; ARCH=$(lipo -archs "$T" 2>/dev/null | awk '{print $1}'); if [ -n "$ARCH" ]; then otool -arch "$ARCH" -tV "$T"; else otool -tV "$T"; fi > "$D/dis.txt"; echo '--- FUNCS'; rg '^[_a-zA-Z].*:$' "$D/dis.txt" | rg -v '^_?_?Z?N?St3' | head -150
```
Read one Mach-O function: `awk '/^FUNC_LABEL:$/{p=1;next} p&&/^[_a-zA-Z].*:$/{exit} p' "$D/dis.txt" | rg 'bl|b\.|cmp|literal|mov\s+w2'`.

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
Slice a needle across the bundle: `rg -uu -o --glob '!node_modules' '.{0,250}NEEDLE.{0,250}' "$X" | head -30`.

**Android APK:**
```sh
A=./app.apk; X=${TMPDIR:-/tmp}/re/apk; unzip -l "$A" | rg 'classes.*\.dex|lib/.*\.so|assets/.*bundle|AndroidManifest\.xml' | head -60; if command -v aapt2 >/dev/null 2>&1; then aapt2 dump badging "$A" | head -25; else apktool d -f --no-src -o "$X-res" "$A" >/dev/null && head -60 "$X-res/AndroidManifest.xml"; fi
```

**Go:** `go version -m T` answers toolchain, module path, deps, and build flags in one call. Fallback: `strings -a T | rg -m1 -A200 'Go buildinf'`.

## Full Target Router & Python Fallbacks
Load `references/target-router.md` for the complete **24-target command router** (Electron, Web/Source Maps, Hermes/bytenode, Mach-O, Native/Ghidra/r2, ELF, PE, Packed/FairPlay, Go, Rust, .NET/Unity/IL2CPP, Python/PyInstaller/Nuitka, Java/Kotlin, APK, IPA, Flutter, Tauri/Wails, WASM, Protobuf/gRPC/GraphQL, SQLite, plist/nib/car, pcap/HAR, Firmware, Websites, Running Apps), speed patterns, crypto magic constants, zero-install Python 3 one-liners, and optional install commands.
