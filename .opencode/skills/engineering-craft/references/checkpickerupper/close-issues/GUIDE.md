
# Close issues

Close every issue through `scripts/close_issue.py`, which refuses a close
without proof or with open work under it, and reads the issue back afterwards.
Never close with a bare `gh issue close`.

A checklist box is a view of what landed, never a claim. Each line starts with
a short id, `- [ ] cleanse: Cleanse effects`, and a line is done only when a
commit on the landing branch names it: `Part of #N: cleanse` (several ids
separated by commas; `Closes #N: cleanse` on the last). The script works out
every box from those commits and resets any box ticked by hand. A line leaves
the body only with a record under `## Checklist changes`:
`- cleanse: moved to #M` (the script checks #M has it) or
`- cleanse: dropped, <reason>`; it reads the body's edit history to find lines
that disappeared. Run every command inside a checkout of the repository.

<what-to-do>
1. **Check it can close.** Run
   `python3 <folder of this GUIDE.md>/scripts/close_issue.py ready --repo OWNER/REPO --issue N`
   (repeat `--issue` to check several issues in one batch).
   Finish each thing it lists, move it under an open parent, or close it with its
   own reason first. `close_issue.py sync --repo R --issue N` (also repeatable
   with `--issue`) sets the boxes to what has landed.
2. **Pick the reason from the evidence:**
   - **Completed.** Read the current code and run the check that proves each
     "Done when" line: the passing test, the commit that shipped it, a walk
     through the product.
     When the issue has a reproduction ("Steps to reproduce", "Reproduction"),
     rerun those exact steps on the fixed code and record what happened:
     `close_issue.py reran --repo R --issue N --ran "<the reproduction's command>" --saw "<what it did>" --result fixed`.
     Passing tests are not this rerun, and the script refuses a rerun that runs
     none of the reproduction's commands. If the reproduction still fails,
     record `--result still-fails`, leave the issue open, and keep working.
     `ready` and `completed` refuse until a rerun shows it fixed.
     `close_issue.py completed --repo R --issue N --proof "<commit url>" --proof "<test and its result>"`
     adds the proof under `## Proof`, keeping any proof from an earlier close, and closes it. A commit with
     `Closes #N` closes the issue when it is pushed: the pre-push check includes
     its outgoing commits in the proof, and `completed` records the commit as
     proof and verifies the closed state right after the push.
     When a "Done when" line can only pass once the commit exists, such as an
     exact-commit gate or a push, the commit says `Part of #N`, and after the
     real pass a `## Proof` line `- <line id>: <link to the pass>` proves it;
     then `ready` and `completed` close the issue with that commit as proof.
     Never add an empty commit to carry `Closes #N`.
     A commit that does only part of the work says `Part of #N: <line id>`.
     Never tick a box by hand; the script derives it.
   - **Duplicate.** Copy every detail the surviving issue lacks into its
     body, word for word, under a line ending `(was #N)`, then run
     `close_issue.py duplicate --repo R --issue N --of M`.
   - **Out of date.** The code or release the issue describes has moved on
     ("Release 0.1.166" after 0.1.170 shipped). It needs no owner:
     `close_issue.py out-of-date --repo R --issue N --evidence "<the commit, release or code that moved on>"`.
   - **Not planned.** Dropping work, including closing a bug as won't fix, is
     the owner's call. Ask them, then quote their answer:
     `close_issue.py not-planned --repo R --issue N --owner-said "<their words>"`.
     Age, noise and "nobody has touched it" are never reasons.

**Offer one pre-push check per repository**, unless a shared dispatcher already
runs it, so a `Closes #N` commit cannot close an issue on push while the script
would refuse it. A hook changes how the owner's `git push` behaves, so ask
before adding it. Find the hook with `git rev-parse --git-path hooks/pre-push`
(this follows `core.hooksPath` and worktrees). If it is missing, create it as
an executable file starting with `#!/bin/sh`. Add:
`python3 "<folder of this GUIDE.md>/scripts/close_issue.py" pre-push "$1" "$2" || exit 1`.
The script reads the pushed refs on stdin, so in a hook that already reads
stdin, save it to a file and feed it to both readers.
Partial work stays pushable; a push that supplies the last required proof on
the default landing branch needs a supported closing keyword, and a premature
closing reference is refused with its missing proof. A shared dispatcher runs
`pre-push --json`, then sends each plan to `complete-push REMOTE URL --branch
BRANCH`, which checks the remote holds the pushed tip and closes through the
same transition as `completed`. For a different landing remote, pass
`--remote` to `completed`; `--branch` selects its landing branch. A wrapper
sets `CLOSE_ISSUES_DRY_RUN=1` for a simulated push so neither the shared nor
the repository pre-push check treats it as publication.

`complete-push` reads one JSON plan returned by `pre-push --json` on stdin.
It records the pushed commit as proof and reads the closed state and saved
proof back from GitHub. Partial issues remain open.

When a close leaves its milestone with no open issue, the script closes the
milestone too.

Done when the script printed "closed as <reason>" for the issue.
</what-to-do>

