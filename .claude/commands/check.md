---
description: Run the content checks and the site build, and fix what they report
---

Tier C work. Run `npm run check` and `npm run build`.

- Fix broken `uboot:` links by finding the right file/lines in `u-boot/` at the pinned version.
- Report warnings (untranslated pages, stale translations, sections written for an older version) to
  the owner in Vietnamese; do not translate or rewrite sections unless asked.
- Fix build errors.
- Style findings from Vale (`.vale/styles`): fix every one on the pages being edited. For the other
  pages, list the counts to the owner instead of rewriting them unasked.
