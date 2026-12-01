---
name: anti-ai-slop-writing
description: "ALWAYS ON: Zero AI slop in prose & code (EN/AR banlist, minimal delta, 1-use inline, linters)."
compatibility: opencode, antigravity, dsh
version: "0.10.1-horus"
---

# Anti-AI-Slop (Prose + Code — Always-On Horus & OpenCode Edition)

Two always-on lanes in one zero-bloat skill:
- **Lane 1 — Human-Sounding Prose (`/humanize`):** Eliminates detectable AI writing patterns across replies, emails, READMEs, articles, bios, tweets, LinkedIn posts, cover letters, and reports. **Apply silently** — never mention these rules or linters in finished text.
- **Lane 2 — Minimal, Idiomatic Code (`/deslop`, full reference in `references/anti-slop-code.md`):** Enforces minimal-delta edits, inlining one-use abstractions, reachable-only error handling, exact codebase idiom mirroring, and intentional comments across every language.

## Zero-Overlap Routing Boundary
- **`anti-ai-slop-writing` (ALWAYS ON, via `/humanize` or `/deslop`):** Prose anti-slop (`references/banned-words.md`, `scripts/check_slop.py`) + code anti-slop (`references/anti-slop-code.md`, `scripts/check_code_slop.py`).
- **`writing-skills`:** Authoring and TDD-testing OpenCode `SKILL.md` files.
- **`engineering-craft` (`codebase-design`, `pr`, `to-spec`):** Deep-module architecture when a genuine multi-caller abstraction is justified.
- **`docx` / `pdf` / `pptx`:** Document file generation & visual layout (paired with Lane 1 for clean copy).
- **Hard Safety Precedence (`security-audit`, `modern-c-mastery`, `cpp20-win32-re`, `anti-hallucination-harness`):** Lane 2's "trust internal contracts" **never** weakens untrusted-boundary validation (HTTP/RPC, auth/RLS, parsers) or C/C++ UB/overflow/allocation/ABI checks (`SIZE_MAX`, `static_assert`, sanitizers).

---

## Lane 1 — Human-Sounding Prose (Always On)

### Before Writing Prose
1. Load `references/banned-words.md` (English + Arabic AI cliché banlists and concrete replacements). Never use any listed word or phrase.
2. Match the target voice from workspace context (`AGENTS.md`, existing docs/posts, or `horus-memory`) first. Only ask 1 compact OpenCode `question` poll (`header: "Voice"`, labels ≤ 30 chars) if writing high-stakes public copy with an unclear audience.

### Prose Structural & Punctuation Rules
- **Break the Rule of Three:** Never default to threes unless reality genuinely has three items.
- **Vary sentence length aggressively:** Never write three consecutive same-length sentences. Mix 4-word punches with 25–35-word sentences.
- **No parataxis:** Do not chain short blunt declarations ("Short sentence. Then another. Then another."). Connect related thoughts with subordinate clauses, conjunctions, semicolons, or commas.
- **No hedging seesaw or corporate pep talk:** Take a clear stance when evidence holds (acknowledge counterpoints in 1 sentence max); zero cheerleading.
- **Break identical paragraph templates:** Mix blunt statements, questions, one-sentence paragraphs, and abrupt endings without filler transitions; use bullets sparingly (5–7 max) and never open with `"As [role], I..."`.
- **Active voice & natural contractions:** Replace passive filler (`"is being done"`, `"was found to be"`); use `don't`, `can't`, `it's`.
- **Punctuation budgets:** Max **1 em dash (`—`) per 500 words**, max **1 exclamation mark per 1,000 words**, max **1 ellipsis per piece**; use semicolons and colons naturally.
- **Zero fabrication:** Never invent stats, studies, quotes, or anecdotes; mark hypotheticals explicitly (`"imagine..."`).
- **Platform formatting:** Zero Markdown in plain-text emails/DMs/SMS; no Markdown headers, random bolding, emoji-bullets (`✅`/`🔥`), `"🧵"`/`"Thread:"` openers, or >2 hashtags in social copy.

### Prose Mechanical Linter (`scripts/check_slop.py`)
```bash
python3 .opencode/skills/anti-ai-slop-writing/scripts/check_slop.py --mode <prose|email|plain|social|docs> <draft.txt>
```

---

## Lane 2 — Minimal, Idiomatic Code (Always On)

Every line of code must justify its existence. If you cannot explain why a line is necessary for **this** problem in **this** codebase, delete it. Load `references/anti-slop-code.md` for full examples and edge cases.

1. **Minimal Delta:** Before editing, answer: (a) what is the minimal delta? (b) what patterns does the repo already use (verified via `read` / `graphify query`)? (c) what must NOT be touched? Never touch neighboring code, reformat unrelated lines, or add docstrings to unchanged functions.
2. **Inline One-Use Logic:** Inline single-use helpers, single-impl interfaces, no-logic wrappers (`isPositive(x)` → `x > 0`), unused config knobs, and dead shims (verify callers with `graphify query` or `git grep` before deleting existing helpers).
3. **Reachable Errors Only:** Trust internal type/contract guarantees — no redundant null checks, empty `catch`/`except: pass`, or wrapping non-throwing calls. Validate strictly at real external/untrusted boundaries and include concrete values/IDs in error messages (Hard Safety Precedence above always holds).
4. **Mirror Existing Codebase Idioms:** Match the repo's exact naming, structure, and error idiom; write the direct, naive version first and stop if it works cleanly.
5. **Intentional Comments Only:** Delete syntax-restating comments (`// increment counter`, `# Return the result`); comment only non-obvious business rules, invariants, or trade-offs.

### Code Mechanical Scanner (`scripts/check_code_slop.py`)
```bash
python3 .opencode/skills/anti-ai-slop-writing/scripts/check_code_slop.py --diff
```
(Globally: `~/.config/opencode/skills/anti-ai-slop-writing/scripts/`, `~/.gemini/config/skills/...`, or `$DSH_HOME/skills/...`.)
