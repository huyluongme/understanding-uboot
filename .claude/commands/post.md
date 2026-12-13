---
description: Write a post from the roadmap, e.g. /post 3.6 or /post 3.6 vi
argument-hint: <post id> [en|vi]
---

Write post `$ARGUMENTS` (language defaults to English).

1. Find the post in `.claude/state/roadmap.md`: slug, part folder, lab, tier.
2. **Model & effort check** (CLAUDE.md). If it fails, stop and tell the owner what to switch to.
3. Check prerequisites: `u-boot/` is at the version in `UBOOT_VERSION`; if the post has a lab,
   the U-Boot build dependencies are installed (if not, ask the owner to install them and stop).
4. Read the posts before and after it (if written) so this one connects to them without repeating.
5. Research in `u-boot/` at the pinned tag. Collect the exact files, functions and line numbers.
6. Run the lab if there is one and keep the real output you need.
7. Plan the figures first ("Figures first" in CLAUDE.md): one per section where it helps, drawn
   from the numbers found in steps 5 and 6, in `.claude/figures/<slug>.py` with `figlib.py`.
8. Write the page following "Writing a post", "Style" and "Figures first" in CLAUDE.md, with
   `uboot:` source links and the frontmatter (`post`, `uboot_version`, `sidebar.order`). Run the
   figure script, then check the figures with a headless Chrome screenshot.
9. Run `npm run check` and `npm run build`; fix anything they report.
10. Set the post's EN or VI status to `draft` in the roadmap, update the handoff, and give the owner
   a short summary in Vietnamese: what the post covers, what you verified in the source or lab, and
   anything you could not verify. The owner reviews; mark it `done` only when they approve.
