# Verify changed behavior

Exercise the changed flows on the last kept version using the project's browser tools: `horus-browser` (isolated `--session`, `@eN` snapshots, built-in `axe` a11y) for fast interactive verification, or `webapp-testing` (`with_server.py` + Playwright) for committed regression suites. Inspect real browser placement whenever layout matters, covering every agreed language, theme, and viewport size that applies to the changed surface.

- Navigate with both keyboard and pointer to check focus visibility, hover states, activation, dismissal, focus return, and IME input composition wherever Enter or Escape is intercepted.
- Resize and zoom while interacting with the screen so clipping, wrapping, scroll containers, and right-to-left (`dir="rtl"`) layouts are exercised under stress.
- Verify `@media (prefers-reduced-motion: reduce)` whenever animations or transitions changed.
- For floating controls, keep them open across ancestor scrolling, anchor movement, pane resizes, and content updates, checking viewport-edge placement and onscreen keyboard clearance where applicable.
- For asynchronous UI states, test slow responses, failures, retries, and selection changes while controls remain open.

Reproduce any behavioral defect before fixing it, add regression tests where practical, and recheck affected paths after the fix. If a behavioral fix alters the judged appearance, recapture and rejudge within the agreed round budget or flag the visual delta as unverified. Pair with read-only `reviewer` when authorized, and report both what you exercised and any material gaps (`NOT_PROVED`).
