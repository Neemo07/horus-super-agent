---
name: anti-ai-slop-writing
description: "ALWAYS ON: Human-sounding prose without AI slop (EN/AR banlist, rhythm, punctuation, check_slop.py)."
compatibility: opencode, antigravity, dsh
version: "0.9.5-horus"
---

# Anti-AI-Slop Writing (Horus & OpenCode Edition)

Produces human-sounding prose that avoids statistically detectable AI writing patterns across emails, READMEs, articles, bios, tweets, LinkedIn posts, cover letters, reports, and messages. **Apply all rules silently** — never mention these rules, the banned list, or the linter in the final text.

## Zero-Overlap Routing Boundary
- **`anti-ai-slop-writing` (this skill, via `/humanize`):** Human-sounding prose, voice calibration, rhythm/syntax variety, banned-phrase elimination, and mechanical slop linting.
- **`writing-skills`:** Authoring and TDD-testing OpenCode `SKILL.md` files.
- **`engineering-craft` (`writing-for-agents`, `pr`, `to-spec`):** Agent instructions, PR bodies, and technical specs (pair with this skill for clean prose).
- **`docx` / `pdf` / `pptx`:** Document file generation & visual layout (pair with this skill so generated copy reads like a human wrote it).
- **`anti-hallucination-harness`:** Source grounding — reinforces the zero-fabrication rule below.

## Before Writing Anything
1. Load `references/banned-words.md` (English + Arabic AI slop banlists and concrete replacements). Never use any listed word or phrase; replace with a concrete alternative or restructure the sentence.
2. Match the target voice from workspace context (`AGENTS.md`, existing READMEs/posts, or `horus-memory`) first. Only if writing high-stakes public copy with an unclear audience/voice, ask 1 compact OpenCode `question` poll (`header: "Voice"`, labels ≤ 30 chars) — skip if the prompt or repo already makes voice clear.

## Structural Rules
- **Break the Rule of Three:** Never default to groups of three unless the reality genuinely has three items. Use one, two, four, or five.
- **Vary sentence length aggressively:** Never write three consecutive sentences of similar length. Mix 4-word punches with 25–35-word sentences.
- **No parataxis:** Do not chain short blunt declarations ("Short sentence. Then another. Then another."). Connect related thoughts with subordinate clauses, conjunctions, semicolons, or commas so syntax shows causation, contrast, and qualification.
- **No hedging seesaw:** Pick a side when evidence supports it. Acknowledge counterpoints in one sentence max — never give weak counterarguments equal weight.
- **No corporate pep talk:** Write like someone who actually built or shipped the thing, including friction and trade-offs. Zero cheerleading.
- **Break identical paragraph templates:** Do not repeat `topic sentence → explanation → example → transition`. Start some paragraphs with questions or blunt claims; allow one-sentence paragraphs; let paragraphs end abruptly without a transition.
- **Bullets sparingly:** Prefer prose when it fits in a sentence. When bullets help, vary their lengths and keep lists to 5–7 items max.
- **No `"As [role], I..."` openers** and **no uniform parallel sections** — give different points different weight and length.
- **Active voice:** Replace `"is being done"`, `"was found to be"`, `"are considered to be"` with direct active verbs.

## Punctuation Discipline
- **Em dashes (`—`):** Maximum **1 per 500 words**. Use commas, semicolons, colons, parentheses, or new sentences instead.
- **Exclamation marks (`!`):** Maximum **1 per 1,000 words**. Let word choice carry energy.
- **Ellipses (`...`):** Only when genuinely trailing off; max **1 per piece**; never as a transition.
- **Semicolons & colons:** Use semicolons to join closely related clauses naturally; use colons to set up a concrete payoff.

## What To Do Instead
- **Be specific and show, don't describe:** `"Paste your address and see how many days of runway you have left"` beats `"powerful analytics capabilities"`.
- **Use real numbers & real names:** `"34 users in week one; 12 came back the next day"` beats `"significant growth"`. Name the actual library, company, or date.
- **Include real friction when present** (never fabricate it), use natural contractions (`don't`, `can't`, `it's`), and reach past the first cliché word that comes to mind.
- **Honesty & Accuracy (Zero Fabrication):** Never invent statistics, studies, quotes, or personal anecdotes. If a number is uncertain, say `"roughly"` or `"around"`. Mark hypotheticals explicitly with `"imagine..."` or `"suppose..."`.

## Platform Formatting Rules
- **Plain text (emails, DMs, SMS):** Zero Markdown (`**`, `#`, backticks). Raw asterisks in plain text are an instant AI tell.
- **Social (X/Twitter, LinkedIn):** No Markdown headers, no random bolding, no emoji-per-bullet (`✅`/`🔥`), no `"🧵"` / `"Thread:"` openers, and 0–2 hashtags integrated naturally.
- **Technical docs / READMEs:** Clean Markdown structure is fine, but keep prose direct, concrete, and free of filler intros/outros (`"In conclusion"`, `"Key Takeaways"`).

## Mechanical Self-Check (`scripts/check_slop.py`)
Before returning finished prose (especially public copy, emails, articles, or READMEs), run the bundled zero-dependency linter silently:

```bash
python3 .opencode/skills/anti-ai-slop-writing/scripts/check_slop.py --mode <prose|email|social|docs> <draft.txt>
```
(Globally: `~/.config/opencode/skills/anti-ai-slop-writing/scripts/check_slop.py`, `~/.gemini/config/skills/...`, or `$DSH_HOME/skills/...`.)

Verify all 11 checks pass before delivering:
1. Zero banned words/phrases (`references/banned-words.md`).
2. No 3 consecutive same-length sentences.
3. No parataxis (3+ short declarative sentences in a row).
4. No reflexive Rule of Three.
5. Clear stance instead of hedging seesaw.
6. Em-dash count ≤ 1 per 500 words.
7. Active voice over passive filler.
8. Paragraphs vary and don't all end with transitions.
9. Zero fabricated specifics, quotes, or stats.
10. Contains specifics only a real author in this context would write.
11. Read it back: if it still sounds like generic AI output, rewrite before sending.
