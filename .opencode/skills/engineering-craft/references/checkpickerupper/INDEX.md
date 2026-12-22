# CheckPickerUpper guides

18 on-demand guides from CheckPickerUpper/skills (MIT). Read only `<name>/GUIDE.md` for the matching row. Invoke by name with `/craft <name>`.

| Name | Use for |
|---|---|
| `antimatter-code-quality-review` | Review a diff or change before merge and report only proven problems, each with evidence and a before/after |
| `antimatter-codebase-structure-review` | Review folder and module structure and code placement |
| `audit-issues` | Audit a GitHub issue tracker: group duplicates by cause, find done or stale issues, and apply changes only after approval |
| `be-concise` | Cut replies to only what the reader needs |
| `close-issues` | Close GitHub issues only with proof |
| `compose-goal` | Turn a task or issues into a copyable /goal block with outcome, proof and stop conditions |
| `correct-by-construction` | Make a recurring bug class impossible to write instead of patching it again |
| `dependency-trace` | Work out what must exist first, and in what order, before building a feature |
| `explain-diff` | Explain a diff, branch, commit or PR as a self-contained HTML or Markdown page with walkthrough, risks and quiz |
| `facts-as-data` | Replace copied lists of names (file types, commands, error codes) with one data source |
| `goal` | Execute an agent goal until its verification passes |
| `issues-to-outcomes` | Write status updates that say what changed for the reader instead of listing issue titles |
| `pizza1` | Re-decide a choice on correctness |
| `prose-review` | Write prose that does not read like a chatbot and answers the question asked |
| `ruthless-bottleneck-destroyer` | Speed up slow tests and CI and stop repeated rework |
| `settle-blockers` | Decide whether a GitHub blocked-by link is real and record why |
| `to-issues-clearly` | File GitHub issues with titles readable without opening them |
| `zen-of-checkpickerupper` | Design principles for choosing between options that both seem fine |

## How these run under Horus
- Horus `AGENTS.md` wins wherever a guide disagrees, including plan tracking (`plan.py`), approvals and writing rules.
- A guide naming another of these "skills" means the sibling guide here. Do not call the `skill` tool for it.
- `prose-review` is an extra review pass on top of the `anti-ai-slop-writing` skill, not a replacement.
- `pizza1` and `zen-of-checkpickerupper` apply when the user asks to weigh a choice. Otherwise keep the minimal-delta rule.
- Get approval before closing, creating or editing GitHub issues, adding git hooks, or editing `AGENTS.md`.
- The GitHub guides need GitHub CLI 2.94+ (logged in). Scripted guides need Python 3.10+.
