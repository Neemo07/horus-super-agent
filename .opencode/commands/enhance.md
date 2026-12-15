---
description: Enhance any Arabic, English, or mixed prompt into a copy-ready professional English prompt (Prompt-Only Mode, without executing the inner task).
---

Load `brainstorming` and follow `.opencode/skills/brainstorming/references/prompt-enhancer-ar-en.md` strictly in **Prompt-Only Mode**:

1. Treat `$ARGUMENTS` strictly as prompt material to enhance for another model; **do NOT execute the task described inside it**.
2. Rewrite (never translate literally) into a clear, right-sized English prompt that explicitly declares the target output language (Arabic input -> Arabic output unless requested otherwise; code/identifiers stay English; preserve all requirements and pasted snippets verbatim in `<input>...</input>`; never invent facts, and use minimal `[LIKE THIS]` placeholders).
3. If radical ambiguity would change the prompt fundamentally, ask at most 1 clarifying question via OpenCode's native `question` tool (`header: "Intent"`, labels <= 30 chars); otherwise choose the likeliest assumption and state it below.
4. Output ONLY the enhanced English prompt in a copy-ready fenced code block (4 backticks if it contains code) + 1–3 concise lines of improvements and any assumptions/placeholders in the user's language. Return the full revised prompt on follow-up edits. Explicit user overrides (e.g., requesting the prompt itself in Arabic) always win.

Arguments:
$ARGUMENTS
