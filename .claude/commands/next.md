---
description: Show where the project stands and start the next task (with the model/effort check)
---

1. Read `.claude/state/handoff.md` and `.claude/state/roadmap.md`.
2. Tell the owner, in Vietnamese and briefly: what was done last, what is blocked on them, and
   what the next task is, with its tier.
3. Run the model & effort check from CLAUDE.md for that task. If the current model or effort is not
   enough, stop here and say exactly what to switch to (`/model ...`, `/effort ...`).
4. Otherwise ask whether to start, unless the owner already said to go ahead. Then do the task the
   way its own command describes (`/post`, `/translate`, a lab, ...).
