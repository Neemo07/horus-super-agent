---
name: figma-mcp
description: "Official Figma MCP hub (20 playbooks): design-to-code, canvas writes, FigJam, Slides, Code Connect."
compatibility: opencode, antigravity, dsh
version: "0.9.6-horus"
---

# Figma MCP Hub (Progressive Disclosure Router — OpenCode | Antigravity | DSH)

Official Figma MCP server suite (**20 curated playbooks** under `references/` — Cursor-only `skills-figquery/` and Kiro-only `figma-power/` duplicates stripped). **Never load all playbooks at once** — read ONLY the specific playbook(s) matching the task.

## Zero-Overlap Routing Boundary
- **`figma-mcp` (this hub, via `/figma`):** Live Figma MCP operations — reading Figma designs into code, writing native frames/components/variables to Figma canvas, Code Connect, FigJam boards/diagrams, Slides, SwiftUI, motion, 3D transforms, shaders, generative plugins, Weave, and video interaction mapping.
- **`design-engineering` (`references/figma-designer/`):** Offline Figma design craft & UI critique when Figma MCP is NOT connected.
- **`ui-ux-design-systems`:** Framework-agnostic OKLCH/4px/8px/WCAG token architecture and codebase design-system audits.
- **`frontend-design` / `modern-web-guidance`:** Modern CSS/HTML/React implementation paired with `figma-design-to-code`.
- **`horus-browser` / `webapp-testing`:** Visual & DOM verification of implemented UI against Figma screenshots.

## Enabling Figma MCP (Opt-In — Zero Default Tool Bloat)
- **OpenCode (`opencode.jsonc` / `~/.config/opencode/opencode.json`):** Uncomment the `"figma"` remote MCP block (`"type": "remote"`, `"url": "https://mcp.figma.com/mcp"`, `"headers": { "X-Figma-Plugin-Bundle": "figma_prod@2_2_211" }`, `"enabled": true`) or point to local Figma Desktop MCP (`"http://127.0.0.1:3845/mcp"`).
- **Google Antigravity (`mcp_config.json`):** Add `"figma": { "serverUrl": "https://mcp.figma.com/mcp" }`.
- **DeepSeek Harness (`adapters/dsh/cordis.patch.yml`):** Uncomment the `figma` remote MCP server block.

## Trigger → Playbook Routing Table (20 Playbooks)

### 1. Design ↔ Code & Code Connect
| Need | Read Playbook (`references/<path>`) |
|---|---|
| **MANDATORY before `get_design_context`** — implement Figma designs in code | `figma-design-to-code/SKILL.md` |
| Create/maintain Code Connect mappings between Figma components & repo code | `figma-code-connect/SKILL.md` |
| Bring local project / HTML / GitHub repo into Figma as code or pull changes | `figma-code-workflows/SKILL.md` |
| SwiftUI ↔ Figma translation (iOS / iPad / macOS in either direction) | `figma-swiftui/SKILL.md` |

### 2. Canvas Writes & Design Systems
| Need | Read Playbook (`references/<path>`) |
|---|---|
| **MANDATORY before `use_figma`** — Plugin API canvas writes, frames, variables | `figma-use/SKILL.md` |
| Translate an app page, view, or multi-section UI into native Figma canvas | `figma-generate-design/SKILL.md` |
| Build or update a full Figma design-system library (tokens + variants + docs) | `figma-generate-library/SKILL.md` |
| Create a new Figma Design, FigJam, or Slides file (`create_new_file`) | `figma-create-new-file/SKILL.md` |

### 3. FigJam, Diagrams, Slides & Specs
| Need | Read Playbook (`references/<path>`) |
|---|---|
| **MANDATORY before `generate_diagram`** — architecture, ERD, flowchart, sequence, state, Gantt | `figma-generate-diagram/SKILL.md` |
| Use `use_figma` in FigJam (stickies, connectors, sections, tables, boards) | `figma-use-figjam/SKILL.md` |
| Use `use_figma` in Figma Slides (slide grids, layouts, properties, lifecycle) | `figma-use-slides/SKILL.md` |
| Create, read, edit, review, or comment on Figma specs | `figma-spec/SKILL.md` |

### 4. Motion, 3D, Shaders, Plugins & Weave
| Need | Read Playbook (`references/<path>`) |
|---|---|
| Translate Figma motion/animations into production app code | `figma-implement-motion/SKILL.md` |
| Animate Figma nodes via `use_figma` (keyframes, easing, text animation) | `figma-use-motion/SKILL.md` |
| Add/edit 3D transforms (perspective, tilt, cubes, carousels, parallax) | `figma-3d-transforms/SKILL.md` |
| **MANDATORY before `create_shader`/`update_shader`** — custom Figma shaders | `figma-shaders/SKILL.md` |
| **MANDATORY before `create_generative_plugin`/`update_generative_plugin`** | `figma-generative-plugins/SKILL.md` |
| Build/edit Figma Weave workflow graphs & AI pipelines (`weave_*` tools) | `figma-weave-workflows/SKILL.md` |

### 5. End-to-End Multi-Step Workflows
| Need | Read Playbook (`references/<path>`) |
|---|---|
| Generate a FigJam project plan board from a PRD + codebase context | `generate-project-plan/SKILL.md` |
| Analyze a UI screen recording & map interaction states into Figma (5 Python scripts) | `video-interaction-mapper/SKILL.md` |

## Horus Super-Upgrades (OpenCode / Antigravity / DeepSeek Harness)
1. **Context Mode Paging (`horus-context-mode`):** `references/figma-use/references/plugin-api-standalone.d.ts` (403 KB) and `gotchas.md` (53 KB) are massive — **never `cat` them**. Query specific symbols via `ctx_search` or targeted `rg`.
2. **Mandatory Prerequisite Enforcement:** Always read `figma-use`, `figma-design-to-code`, `figma-generate-diagram`, `figma-shaders`, or `figma-generative-plugins` BEFORE calling their corresponding MCP tools.
3. **Rate-Limit, AI Credit & Mutation Consent Gate:** Starter/View seats are capped at 6 read calls/month — batch node fetches and reuse `get_design_context` results. Tell the user whenever `generate_image` uses Figma AI credits, and call OpenCode's native `question` tool (`header: "Figma"`, labels ≤ 30 chars) before mutating a shared production Figma file or switching to an external image provider.
4. **Visual Proof Loop:** After `figma-design-to-code` implements a UI, verify rendered layout against `get_screenshot` using `horus-browser` (`--session`) or `webapp-testing`, and close tasks via `plan.py done <id> --run "<verify_cmd>"`.
