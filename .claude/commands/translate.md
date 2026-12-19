---
description: Translate a written section to the other language, e.g. /translate 3.1 vi
argument-hint: <section number> <vi|en>
---

Translate section `$ARGUMENTS`. This is tier B work (Opus 5.5, high): do the model & effort check first.

1. Find the section in `.claude/state/roadmap.md` and read the source-language page.
2. Write the target page at the same relative path (`src/content/docs/vi/...` for Vietnamese).
3. Keep code blocks, commands, output, identifiers, file paths, `uboot:` links and frontmatter keys
   unchanged; translate `title` and `description`.
4. Follow `.claude/glossary.md`; add any new term you had to decide on.
5. It must read as if written in the target language by an engineer, not translated word by word.
   Same style rules as CLAUDE.md.
6. Run `npm run check` and `npm run build`, update the roadmap status, and update the handoff.
