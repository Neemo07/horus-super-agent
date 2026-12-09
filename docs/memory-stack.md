# Memory Stack Detail — `horus-memory` (ai-memory) + `graphify`

Full detail behind the [README 4-layer memory summary](../README.md#4-layer-memory-context--knowledge-graph).

Source-verified against both codebases — **keep both**, they solve orthogonal problems and have **zero port, storage, hook, or MCP namespace conflict**:

- **Subagent-safe:** `ai-memory`'s OpenCode V2 plugin explicitly skips child sessions with `parentID`, so Horus's parallel DAG workers never steal root handoffs or receive duplicate system injections.
- **Run `ai-memory` always-on (plugin + MCP):** After `ai-memory setup`, delete any 7 extra `ai-memory-*` skill folders it writes so Horus's single consolidated `horus-memory` skill remains the sole entry point with zero catalog bloat.
- **Run `graphify` CLI-first by default:** Use `graphify extract . --code-only`, `graphify query/path/explain`, and `graphify update .` for **0 extra MCP tool-schema tokens** per turn (uncomment `graphify-mcp` only in massive repos).
- **Never run `graphify opencode install`:** Horus already bundles the full Graphify v0.9.115 OpenCode skill and `/graphify` command; Graphify's `graphify.js` plugin prepends an `echo` reminder to your first shell command, which pollutes `ai-memory` tool capture.
- **Keep boundaries clean:** Never paste raw `graphify-out/` dumps into `ai-memory` durable wiki pages.

## Layer responsibilities (recap)

| Layer | Engine | Owns | Never owns |
| :--- | :--- | :--- | :--- |
| 1. Code topology | `graphify` | AST structure of *this* repo | Decisions, history, logs |
| 2. Cross-session memory | `horus-memory` (`ai-memory`) | Durable decisions/gotchas/handoffs across repos | Live logs, AST dumps |
| 3. Output sandbox | `horus-context-mode` | Ephemeral huge outputs (FTS5-indexed, retrieved on demand) | Anything durable |
| 4. Execution proof | `plan.py` | Current-plan state + SHA-256/command evidence | Long-term knowledge |
