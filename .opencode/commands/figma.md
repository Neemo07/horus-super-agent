---
description: "Run Figma MCP workflows (design-to-code, canvas writes, FigJam, Slides, Code Connect, libraries, motion)"
agent: horus
---
Load `figma-mcp`.

1. Pick ONLY the matching playbook(s) from `figma-mcp`'s 20-playbook routing table (always load mandatory prerequisites like `figma-use` or `figma-design-to-code` before calling their MCP tools).
2. Never `cat` huge API docs (`plugin-api-standalone.d.ts`, `gotchas.md`) — search them with `horus-context-mode` (`ctx_search`) or `rg`.
3. Ask via OpenCode's `question` tool (`header: "Figma"`) before mutating shared Figma files or switching image providers, report any Figma AI credit usage, and verify implemented UI with `horus-browser` or `webapp-testing`.

Figma Task / URL: $ARGUMENTS
