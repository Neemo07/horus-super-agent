# HorusREA — 24-Target Command Router, Speed Patterns & Python Fallbacks

## Target Router

| Target (detect) | Fastest CLI path |
|---|---|
| Electron (`*.app/Contents/Resources/app.asar`, `resources/app.asar`) | `npx -y @electron/asar extract app.asar X` (check `app.asar.unpacked/` for `.node` addons). Entry: `jq .main X/package.json`. Surface: `rg -n -o '.{0,120}(ipcMain\.(handle\|handleOnce\|on\|once)\|ipcRenderer\.(invoke\|send\|sendSync\|on)\|contextBridge\.exposeIn(Main\|Isolated)World\|webPreferences\|preload:\|nodeIntegration\|contextIsolation\|sandbox\|\.node\b).{0,160}' -uu X --glob '!node_modules'`. Wrappers hide channels: collect ALL with `rg -uu -o '[\x22\x27][a-z][a-z0-9_-]*:[a-z0-9:_-]+[\x22\x27]' X \| sort -u` (watch for `v1` vs `v2`). Fuses: `npx -y @electron/fuses read --app A.app`. |
| Web bundle / minified JS / source maps | Check `sourceMappingURL`. If `.map` has `sourcesContent`, list with `jq -r '.sources[]'` and extract by index. For webpack/vite, grep module IDs/exports, then slice. Pretty-print only the target chunk: `npx -y prettier --parser babel F > F.pretty.js`. |
| Hermes / bytenode / V8 snapshot | Hermes magic `c6 1f bc 03` (`index.android.bundle`): `hermes-dec` / `hbc-decompiler`. `.jsc` (bytenode) cannot be cleanly decompiled: use strings, preload/caller JS, and runtime hooks. |
| Mach-O (`file`: Mach-O) | Check fat slices: `lipo -info` (thin with `lipo -thin arm64 -o T1 T`, or pass `-arch arm64` to `otool`). Inventory: `otool -L`; `xcrun dyld_info -exports -imports`; `nm -gU` / `nm -u`; `strings -a -n 6`; `otool -l \| rg -A4 'LC_(RPATH\|BUILD_VERSION\|ENCRYPTION_INFO)'`; `codesign -dvvv --entitlements :- T`; `otool -ov` (ObjC classes/methods); `xcrun swift-demangle --compact`. Note: macOS system libs live in `dyld_shared_cache`, not on disk. |
| Native code logic / decompilation | Mach-O: `otool -arch arm64 -tV T > $D/dis.txt`. ELF/PE: `llvm-objdump -d --no-show-raw-insn --symbolize-operands -C T > $D/dis.txt` (fallback: `objdump -d -M intel -C`). Find func: `rg -n '^([0-9a-f]+ <)?_?.*Name.*(:\|>:$)' $D/dis.txt`. Read call/string skeleton first (`bl\|call\|literal\|cmp`). For pseudocode: Ghidra `analyzeHeadless $D p -import T -postScript DecompileAll.java -deleteProject` or `r2 -qc 'aaa; pdc @ sym.X' T` / `rizin`. |
| ELF (`file`: ELF) | `readelf -hlSW`, `readelf -dW` (NEEDED/RPATH), `nm -DC --defined-only`, `nm -Du`, `objdump -d -M intel -C`. Stripped func starts: `readelf --debug-dump=frames-interp T \| rg 'pc='`. Hardening: `pwn checksec --file=T` or `readelf -lW T \| rg 'GNU_STACK\|GNU_RELRO'`. |
| PE (`file`: PE32 / PE32+) | `llvm-objdump -p T` / `objdump -x T` / `dumpbin /exports /imports T` (MSVC). Always scan both ASCII (`strings -a -n 6`) and UTF-16LE (`strings -el -n 6`). PDB path: `strings -a T \| rg -i '\.pdb$'`. MSVC RTTI classes: `strings -a T \| rg '\.\?AV[A-Za-z0-9_@]+' \| sort -u`. Resources: `wrestool -l T` / Python `pefile`. Signing: `osslsigncode verify T`. For MSVC ABI / x64 C++20 porting, escalate to `cpp20-win32-re`. |
| Packed / obfuscated / encrypted | Check before disassembling: `upx -t T` (`upx -d -o T.unpacked T` to unpack). Inspect section names (`.UPX0`, `.vmp0`, `.themida`, `.aspack`) and entropy (`>7.2` = likely packed/encrypted; see Python one-liner below). On iOS/macOS, `cryptid 1` in `LC_ENCRYPTION_INFO` means FairPlay-encrypted — report it, don't disassemble ciphertext. |
| Go (`__go_buildinfo`, `.go.buildinfo`) | `go version -m T` (toolchain, main path, deps, build flags in one call). Without Go: `strings -a T \| rg -m1 -A200 'Go buildinf'`. Symbols survive stripping: `go tool nm T \| rg 'main\.'`. |
| Rust | Deps (cargo-auditable): `cargo audit bin T`, or extract `.dep-v0` / `__DATA,.dep-v0` and zlib-inflate. Compiler hash: `strings -a T \| rg -o '/rustc/[0-9a-f]{40}' \| sort -u`. Crates: `strings -a T \| rg -o '[a-z0-9_-]+-[0-9]+\.[0-9]+\.[0-9]+/src' \| sort -u`. Panic/source paths leak module structure. |
| .NET / Unity (`Mono/.Net`, `Assembly-CSharp.dll`) | Managed: `ilspycmd -p -o X T.dll` then `rg -uu`. P/Invoke: `rg DllImport X`. Unity IL2CPP (`GameAssembly.dll` + `global-metadata.dat`): inspect `global-metadata.dat` strings first (class/method/field names are plaintext) or run `Il2CppDumper`. NativeAOT is native (use native rows). |
| Python binaries (PyInstaller / `.pyc` / Nuitka) | PyInstaller magic `MEI\x0c\x0b\x0a\x0b\x0e`: `pyinstxtractor` extracts `.pyc` files. Disassemble `.pyc` with built-in `python3 -c 'import marshal,dis,sys; f=open(sys.argv[1],"rb"); f.seek(16); dis.dis(marshal.load(f))' F.pyc` (or `pycdc`). Nuitka compiles to native C (use native rows). |
| Java / Kotlin / JAR | `jar tf F.jar` (or `unzip -l`). Zero-install bytecode: `javap -c -p -cp F.jar pkg.ClassName`. Decompile: `jadx -d X F.jar` or `java -jar cfr.jar F.jar --outputdir X`. |
| Android APK | `jadx -d X --show-bad-code a.apk` then `rg -uu`. Manifest/resources only: `apktool d --no-src -o X a.apk` or `aapt2 dump badging a.apk`. Check `lib/*/`: `libflutter.so` → Flutter (`blutter`); `libhermes.so` → React Native (Hermes row); `libil2cpp.so` → Unity IL2CPP. |
| iOS IPA | `unzip -q a.ipa -d X`. Inspect `Payload/*.app/Info.plist` (`plutil -p`), `embedded.mobileprovision` (`security cms -D -i`), and main Mach-O binary (`otool -l \| rg -A4 LC_ENCRYPTION_INFO` to check `cryptid`). |
| Flutter (`libapp.so`) | Find magic `f5 f5 dc dc` in `libapp.so`; the 32 hex chars at +20 are the snapshot hash (maps to Dart SDK version). Use `blutter` for Dart AOT disassembly + object pool strings. |
| Tauri / Wails | Tauri: Rust binary (Rust row) + embedded frontend assets; grep `strings` for `tauri://`, `ipc://`, or `invoke(` command names. Wails: Go binary (`go version -m`) + embedded assets. |
| WASM (`\0asm`) | `wasm-objdump -x F.wasm` (sections/imports/exports), `wasm2wat`, `wasm-decompile` (WABT). |
| Protobuf / gRPC / GraphQL | Protobuf descriptors are often embedded verbatim: `strings -a T \| rg '\.proto$'` → extract with `protodump` / `pbtk`. GraphQL: grep JS bundles for `query ` / `mutation ` / `operationName`. |
| SQLite (`SQLite format 3`) | Copy the db PLUS `-wal` and `-shm` if present. `sqlite3 'file:C?mode=ro' '.schema'`, then `SELECT * FROM t LIMIT 20`. |
| plist / nib / car | `plutil -p F` (macOS) or `python3 -c 'import plistlib,sys; print(plistlib.load(open(sys.argv[1],"rb")))' F` (cross-platform). `Info.plist` has bundle id, URL schemes, privacy strings. Asset catalogs: `assetutil --info Assets.car`. |
| pcap / HAR | `tshark -r C -q -z conv,tcp`; `tshark -r C -T fields -e dns.qry.name -e tls.handshake.extensions_server_name -e http.request.full_uri \| sort -u`. HAR: `jq -r '.log.entries[].request \| .method+" "+.url'`. |
| Firmware | `binwalk -e F` or `unblob -e X F` (handles squashfs/jffs2/ubifs/cpio/lzma). Route each extracted binary through this table. |
| Website | `curl -sL URL` for HTML + script `src`s, then fetch JS and slice. For live DOM/network/API capture, use `horus-browser` (`--session`) or Chrome `--remote-debugging-port`. |
| Running app / runtime | macOS: `lldb -p PID`, `fs_usage`, `log stream --predicate 'process=="X"'`. Linux: `strace -f -e trace=network,file`, `ltrace`, `gdb -p PID`. Windows: Frida, `procmon`, `x64dbg`. Electron main: `--inspect` (if RunAsNode/inspect fuses allow). Android: `adb logcat`, `frida -U -f pkg -l hook.js`. |

## Speed Patterns & Crypto Constants
- **Inventory before disassembly:** On small binaries, `nm -u` + `strings` + exports + RTTI (`typeinfo for`, `.?AV`) + assert/panic paths usually answer "what does it do" without reading assembly.
- **String → function xref:** Mach-O: `rg -n 'literal pool for: "X' $D/dis.txt`, then walk up to the enclosing `FUNC:` label. ELF/PE: get the string's virtual address (`strings -t x T | rg X`), then grep `$D/dis.txt` for that hex address (or `# 0xADDR` comment).
- **Read call skeletons:** A C++ or OS symbol in a `bl`/`call` target (`getpeereid`, `TCCAccessPreflight`, `CryptEncrypt`, `std::hash`) already reveals the protocol. Follow calls and branches (`cmp`/`cbz`/`je`), not every register move.
- **JS boundary inward:** Start at the native/preload boundary (`.node` call or `contextBridge`) → caller class → IPC handler registration → renderer call site. Always check all versioned channel names (`sort -u`).
- **Crypto / format constants:** MD5/SHA1 `67452301`, SHA256 `6a09e667`, AES S-box `637c777b`, ChaCha20 `expand 32-byte k`, zlib `78 9c` / `78 da`, gzip `1f 8b`, zstd `28 b5 2f fd`, SQLite `SQLite format 3`.
- **Comparing builds:** Diff inventories (`nm`, `go version -m`, `jq`, `strings`) before diffing code (`radiff2` or normalized `diff -u`).
- **Rebuilding:** Write the minimal clean-room reimplementation, then differential-test it against the original (same inputs, same outputs) and close via `plan.py done <id> --run "<diff_cmd>"`.

## Zero-Install Built-in Python 3 One-Liners
- **Entropy check (`>7.2` ≈ packed/encrypted):**
  ```sh
  python3 -c 'import math,collections,sys; d=open(sys.argv[1],"rb").read(); n=len(d); c=collections.Counter(d); print(f"{n}B H={(0.0 if not n else -sum(v/n*math.log2(v/n) for v in c.values())):.2f}")' T
  ```
- **UTF-16LE strings fallback (when `strings -el` is unavailable):**
  ```sh
  python3 -c 'import re,sys; d=open(sys.argv[1],"rb").read(); print("\n".join(m.decode("utf-16le") for m in re.findall(b"(?:[\x20-\x7e]\x00){6,}", d)[:250]))' T
  ```
- **Binary plist inspector (cross-platform):**
  ```sh
  python3 -c 'import plistlib,sys; print(plistlib.load(open(sys.argv[1],"rb")))' Info.plist
  ```
- **`.pyc` bytecode disassembler:**
  ```sh
  python3 -c 'import marshal,dis,sys; f=open(sys.argv[1],"rb"); f.seek(16); dis.dis(marshal.load(f))' mod.pyc
  ```

## Optional Tool Installs (Only After User Consent)
- **macOS:** `brew install jadx apktool radare2 binwalk wabt wireshark ghidra llvm`
- **Linux (Debian/Ubuntu):** `sudo apt install binutils llvm radare2 binwalk wabt tshark apktool`
- **Windows:** `winget install LLVM.LLVM WiresharkFoundation.Wireshark` · `choco install jadx radare2`
- **Cross-platform:** `npm i -g @electron/asar @electron/fuses` · `dotnet tool install -g ilspycmd` · `cargo install cargo-audit` · `pipx install unblob`
