# Troubleshooting

Start with the doctor — it classifies most issues before you read further:

```bash
python scripts/doctor.py            # repo checkout
python <installed-scripts-dir>/doctor.py   # installed copy (same checks)
python scripts/doctor.py --json     # machine-readable
```

Doctor semantics: `PASS` ok · `WARN` optional feature missing/degraded ·
`FAIL` core requirement broken (exit 1). Every WARN/FAIL line carries an
exact fix suggestion.

## Symptoms & fixes

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Doctor `FAIL python` | Python < 3.10 | Install Python 3.10+ (CI-tested range: 3.10–3.15) |
| Doctor `WARN python` | Python 3.8/3.9 | Works for most scripts by design, but outside the CI-tested matrix — upgrade to 3.10+ for the tested configuration |
| Doctor `FAIL node` / context-mode MCP won't load | Node < 22.5 (no `node:sqlite`) | Upgrade Node.js ≥ 22.5 (`engines` in `.opencode/context-mode/package.json`), or ignore if you don't use context-mode |
| Doctor `WARN` for graphify/ai-memory/opencode/dsh/agy | Optional companion not installed | Install only the harnesses/tools you use — WARNs for optional tools are expected on partial installs |
| Proof command fails with `'C:\Users\<First>' is not recognized` | Python path contains a space and the `--run` string embedded `sys.executable` unquoted | Fixed in tests (quoted since this change); in your own `--run` strings, quote paths with spaces: `"C:\\My Tools\\python.exe" -c "..."` |
| `plan.py verify` says `UNPROVEN` | Task ticked `[x]` without a passing `done --run` evidence entry (or evidence edited) | Run `plan.py done <id> --run "<real check>"` — hand-ticks are flagged by design |
| OpenCode DB locked / migration stalls | OpenCode still running (it holds `opencode.db`) | Close OpenCode fully (app + terminals), then run `finish-db-migration.ps1` (Windows) or `python scripts/migrate-opencode-db.py` — it backs up first and is safe to re-run |
| Validator: `Missing Vibe handbook` / `Missing Graphify reference` after a profile install | `minimal`/`systems` profiles legitimately omit the `vibe`/`graphify` skills | Expected for non-`full` profiles; reinstall with `-Profile full` (or `--profile full`) if you need them |
| Validator: `unknown install profile` | `horus-manifest.json` edited by hand or from a newer/older Horus | Re-run the installer for your chosen profile to regenerate the manifest |
| Installer warns `left untouched: ... (symlink)` | A symlink sits where Horus needs to write; Horus never writes through symlinks | Replace the link with a real copy (or point it elsewhere), then re-run |
| Global `AGENTS.md` not updated on upgrade | Installers keep your existing rules file and warn about it | Copy the new `AGENTS.md` over it, or re-run with `-ForceConfig`/`--force-config` (a `.bak` is saved first) |
| Installer says Python 3.8+ required | No `python`/`python3` on PATH | Install Python 3.10+ or add it to PATH; project installs can fall back to the no-Python overlay path, global/V1/profile installs cannot |

## Still stuck?

1. Re-run `python scripts/doctor.py --json` and keep the output.
2. Run `python scripts/validate_horus.py` and `python -m unittest discover -s tests`.
3. Open an issue with both outputs (template included) — see
   [SECURITY.md](../SECURITY.md) for anything security-shaped (use a private
   advisory instead of a public issue there).
