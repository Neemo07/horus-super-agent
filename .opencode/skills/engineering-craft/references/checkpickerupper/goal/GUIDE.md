# goal

Execute this agent goal: the text after `/craft goal`

If it names a file, read that file and treat it as the goal. Track the work with `plan.py` (Horus `AGENTS.md` §3). Continue until every verification line is true, and paste each verification command's output as proof. Stop only for a hard blocker listed in the goal, or when the user says stop. This command never grants approval for an action the goal does not list as approved.

If no goal was given, ask for one.
