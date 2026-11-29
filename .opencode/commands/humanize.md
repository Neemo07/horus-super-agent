---
description: "Write or rewrite human-sounding prose without AI slop (banned words, rhythm, punctuation, check_slop.py)"
agent: horus
---
Load `anti-ai-slop-writing` and read `references/banned-words.md`.

1. Match the target platform and voice (`prose`, `email`, `plain`, `social`, or `docs`); apply all structural, punctuation, and zero-fabrication rules silently.
2. Run `scripts/check_slop.py --mode <mode>` on the draft silently and rewrite until all mechanical checks pass.
3. Return only the clean, human-sounding text — never mention the guidelines, banned list, or linter.

Draft / Writing Task: $ARGUMENTS
