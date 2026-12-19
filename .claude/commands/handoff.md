---
description: Save the project state so the next session knows what to do
---

Update the state files so a new session can continue without this conversation:

1. `.claude/state/roadmap.md`: EN/VI status of every section touched in this session.
2. `.claude/state/handoff.md`:
   - set "Last updated" to today's date;
   - "Where we are": two or three sentences on the current state;
   - "Next": ordered list, each item with its tier, or `[owner]` if the owner must do it;
   - "Waiting on the owner": anything blocked on them;
   - "Decisions": append decisions made in this session with the date. Never delete old ones.
3. Add any new terminology to `.claude/glossary.md`.
4. Tell the owner in Vietnamese, in a few lines, what was saved and what comes next.

Keep the handoff short: it is read at the start of every session.
