---
description: "Run Horus Browser (CDP/BiDi Rust CLI) for live web automation, @eN snapshots, axe a11y, dogfood QA, or Electron"
agent: horus
---
Load `horus-browser`.

1. Acquire a worktree-scoped isolated session (`horus-browser session id --scope worktree --prefix task`) and pass `--session <id>` on every command.
2. Use the `open` → `snapshot -i` → `@eN` action → `wait` loop (or announced WebMCP tools after verifying origin & user intent).
3. Route large snapshots, network dumps, or `axe` reports through `horus-context-mode` (`ctx_search`/`ctx_execute`), ask for consent via OpenCode's `question` tool (`header: "Browser"`) before any auth/mutating action, and close the session when done.

Task / URL: $ARGUMENTS
