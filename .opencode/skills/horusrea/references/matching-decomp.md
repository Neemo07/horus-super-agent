# Byte-Exact Matching Decompilation (`Horus-Decompiler` — OpenCode | Antigravity | DSH)

Use this lane when the goal is **C or C++ that compiles with the original compiler to the exact target bytes (`score == 0`)** — for Windows PE (`.exe`/`.dll` x86/x86_64 MSVC/MinGW/Clang-CL), Linux ELF (x86/x86_64), console ROMs/disc images (N64, PS1, PS2, GBA, GameCube/Wii, DS, Switch), or continuing a public decomp fork (`objdiff`/`dtk`/`splat`/`dsd`).

## 1. Setup & Enabling `decomp` MCP (Opt-In — Zero Default Tool Bloat)
- **Install `Horus-Decompiler` (ask user consent first via OpenCode `question` tool `header: "RE Tool"`):**
  - Linux / macOS: `curl -fsSL https://raw.githubusercontent.com/giveen/decomp.anything/main/install/install.sh | bash`
  - Windows (PowerShell): `irm https://raw.githubusercontent.com/giveen/decomp.anything/main/install/install.ps1 | iex`
- **Connect to OpenCode / Antigravity / DeepSeek Harness:**
  - **OpenCode (`opencode.jsonc` / `~/.config/opencode/opencode.json`):** Uncomment the `"decomp"` local MCP block (`"command": ["decomp", "mcp"]`, `"environment": { "DECOMP_AGENT_NAME": "opencode" }`) — or run `decomp connect opencode`.
  - **Google Antigravity:** Run `decomp connect antigravity` (registers `decomp mcp` and adds the non-interactive MCP allow rule in `agy` settings).
  - **DeepSeek Harness (`adapters/dsh/cordis.patch.yml`):** Uncomment the `decomp` local stdio MCP block (`command: decomp`, `args: ["mcp"]`).
- **Offline fallback:** Even without `decomp` MCP installed, all 20 compiler/architecture guides under `references/decomp-guides/` remain immediately usable for manual/local compiler matching and `objdiff` workflows.

## 2. Ownership Gate (Mandatory Before Importing Any Target)
Work **only** with the user's own legally obtained binary/ROM. Never download binaries or link to download sites. Before calling `import_game(path, own_copy=True)`, confirm authorization via OpenCode's `question` tool (`header: "Ownership"`, options ≤ 30 chars: `Yes, my own legal copy`, `Cancel import`).

## 3. The Matching Loop (`score == 0`)
1. **Locate or import:** `list_projects()` → `open_project()` (or `import_game(path, own_copy=True)` after consent). Optional live dashboard: `open_gui()`.
2. **Claim & ground:** `claim_function()` returns target assembly, callers/callees, data refs, best earlier attempt (always start from it!), agent notes, and any `m2c` draft. Read `get_context()` (or `read_file` in a fork) before writing code.
3. **Load ONLY the matching arch/compiler guide(s)** from `references/decomp-guides/`:
   - **PC (Windows/Linux):** `x86.md`, `cpp.md`, `structs.md`, `data.md`, `objdiff.md`
   - **Nintendo 64:** `mips.md`, `n64.md`, `gcc-kmc.md` or `ido.md`, `m2c.md`, `structs.md`
   - **PlayStation 1 / 2:** `mips.md`, `psx.md` or `ps2.md`, `data.md`, `structs.md`
   - **GameCube / Wii:** `ppc.md`, `mwcc.md`, `cpp.md`, `fork.md`, `objdiff.md`
   - **GBA / DS / Switch:** `arm.md` + `agbcc.md` (GBA) or `mwcc.md` (DS), `aarch64.md` (Switch)
   - **Look-alikes & Twins:** `similarity.md` (`find_similar` — 90%+ matched look-alikes save hours)
4. **Iterate with `compile_and_diff(function, source)`:** Pure C/C++ only (no inline asm, `#pragma GLOBAL_ASM`, or `INCLUDE_ASM`). Change **one variable at a time** and watch the score drop toward `0`.
5. **Diff-Marker → C Hypothesis Table (Fix in Priority Order 1 → 4):**
   | Priority | Diff Marker | What It Means in C/C++ | First Fix to Try |
   |---|---|---|---|
   | 1 | `<` / `>` | Missing or extra instruction | Control flow (`if`/`else`, early return, loop shape `for`/`while`/`do-while`) or missing cast/check |
   | 1 | `\|` (width / `lea` / call / `test`) | Different opcode | Signedness or field width (`u8`/`s16`/`s32`), `lea` address vs `add`, inlined helper vs call, null/zero check |
   | 2 | `i` | Operand differs | Constant value, struct field offset, type size, or wrong relocated global/symbol |
   | 3 | `o` | Right instruction, wrong place | Statement order, subexpression order, or instruction scheduling |
   | 4 | `s` / `r` | Stack offset or register allocation | Local variable count, declaration order (especially MWCC/GCC/MSVC), temporaries, or variable reuse |
   | — | Linker error | Unknown symbol or data mismatch | Declare `extern` with real type/size, or fix inline string/float literal pool order |
6. **Persist knowledge on `score == 0`:**
   - Add verified structs/prototypes via `edit_context` (regression-checked against all existing matches).
   - Name addresses via `rename_symbol(old, new)` (address-based; never breaks matches; see `naming.md`).
   - Record reusable compiler quirks via `add_note`.
7. **Scale & Export:** `start_agents(count)` for parallel workers, `progress()` for status, `export_project()` for a clean byte-exact rebuildable C/C++ repo. Never mix unverified reconstructions (`write_source`) with byte-verified matches (`score == 0`).

## 4. Stall & Conflict Investigation Protocol
When a match stalls (~4–15 compiles without score drop) or evidence conflicts:
1. **Stop mutating blindly (Hard 2-Strike / Stall Reset):** Record exact identity (target hash, arch, address, compiler + flags, remaining diff markers).
2. **Check look-alikes & context:** Call `find_similar(function)` and inspect already-matched neighbors (`get_function` / `read_file`) to learn the codebase's idioms and inline helpers.
3. **Run one discriminating experiment:** Test a single falsifiable hypothesis (e.g., wrong compiler flag vs wrong struct offset vs wrong local declaration order).
4. **Release cleanly with handoff notes:** If still stuck after ~15–25 compiles, call `release_function` with exact remaining diff, tried hypotheses, and suspect cause so the next agent starts ahead (or record `fallback_reason` if only register/layout diffs remain for bounded `permuter` search).
