# Horus Browser — Core Workflows, QA, Electron & Firefox BiDi

## 1. Deterministic Waiting & Element Interaction
- Wait for visible text or refs instead of fixed sleeps: `horus-browser --session "$S" wait --text "Dashboard"` or `wait @e5` or `wait --load networkidle`.
- Forms: `fill @e2 "value"`, `select @e4 "Option"`, `check @e6`, `upload @e7 ./file.png`, `press Enter`.
- Inspect runtime errors: `horus-browser --session "$S" console` and `errors` and `network requests`.

## 2. Built-In Accessibility (`axe-core`) & Visual QA
- Run built-in `axe-core` audits directly against live pages (zero Playwright setup) and route large JSON reports through `ctx_execute` / `ctx_search`.
- For exploratory **Dogfood QA** (bug hunts, UX flows, issue taxonomy), load live CLI guidance via `horus-browser skills get dogfood` and capture reproducible screenshots/recordings only for confirmed defects.

## 3. Specialized Modes
- **Firefox BiDi Engine:** Pass `--engine firefox` when opening a session (requires Firefox >= 150) to verify cross-engine behavior.
- **Electron Desktop Apps:** Connect to VS Code, Slack, Discord, Figma, Notion, or custom Electron apps via CDP (`horus-browser skills get electron`).
- **HAR → API Client (`derive-client`):** Record live browser network flows and derive clean typed HTTP clients (`horus-browser skills get derive-client`).
- **Video Recording & React Profiling:** Record interaction sessions or inspect React render/Suspense trees (`horus-browser skills get core` for exact subcommands).
