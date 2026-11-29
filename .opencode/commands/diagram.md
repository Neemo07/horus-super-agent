---
description: "Create, import (.drawio/Mermaid/Excalidraw/PlantUML), export (SVG/PNG/PDF), or verify editorial HTML+SVG diagrams"
agent: horus
---
Load `diagram-design`.

1. Follow the Style Guide Gate (§0 — use OpenCode's native `question` tool `header: "Style"` on first run in a project), pick the matching semantic pattern + visual type from the 52-type catalog, and load ONLY the matching `references/type-*.md` (plus `references/import-*.md` / `references/export.md` / `references/profiles.md` / `references/doctor.md` if importing, exporting, switching profiles, or diagnosing).
2. Search `references/primitive-icons.md` via `horus-context-mode` (`ctx_search`) or `rg` instead of dumping it into context.
3. Run `scripts/self_check.py <output.html>` (and `scripts/verify_geometry.py` when available) before delivering, and verify visually with `horus-browser` if needed.

Diagram Request / Source File: $ARGUMENTS
