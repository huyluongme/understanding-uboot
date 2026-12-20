# Understanding U-Boot — project instructions

*Understanding U-Boot* is a bilingual (English + Vietnamese) book on U-Boot internals, built with
Astro Starlight and published to GitHub Pages at https://huyluongme.github.io/understanding-uboot/.
The owner is learning U-Boot from source while writing it, so every page must be technically right
and checkable.

The goal: a reader who goes through the handbook in order understands how U-Boot's code is
organised and written, and can write and change it themselves (drivers, commands, board ports).

Talk to the owner in **Vietnamese**. Repo metadata, code, commit messages and these instruction
files are in English.

## Session protocol

**At the start of every session** (the SessionStart hook prints the state for you; if it did not,
read the files yourself):

1. Read `.claude/state/handoff.md` (where we are, what is next, what is blocked) and the relevant
   part of `.claude/state/roadmap.md`.
2. Pick the task: what the owner asked for, otherwise the first item under "Next" in the handoff.
3. Run the **model & effort check** below *before* starting the task.

**Before the session ends**, or after finishing a task, update the state (`/handoff` does this):
roadmap statuses, the "Next" list, decisions made, and anything the owner has to do.

## Model & effort policy

Each roadmap item has a tier. You know which model you are from your system prompt. The effort
level is reported by the SessionStart hook from the saved settings; it can be stale if the owner
changed it with `/effort` during the session, so when the tier is A or B and the hook did not show
the effort level, ask once.

| Tier | Work | Model + effort |
|---|---|---|
| **A** | Assembly, relocation, MMU/caches, SPL/DRAM init, TF-A/OP-TEE, UEFI, verified boot, porting from scratch | Opus 5.5, **xhigh** |
| **B** | Most sections, labs (building, QEMU, GDB), reviewing a section before publishing, translating a section | Opus 5.5, **high** |
| **C** | Site config, CSS, workflows, scripts, link fixes, roadmap upkeep, glossary/cheat-sheet pages | Opus 5.5 **low/medium**, or Sonnet 5.5 |

Rules:

- **Stop and ask the owner to switch** before starting when the task needs more than the current
  setup: tier A/B on a model other than Opus 5.5 (or Fable 5.2), or tier A at effort below xhigh.
  Say exactly what to type, e.g. "Mục 3.6 là tier A, bạn gõ `/effort xhigh` rồi gọi lại `/post 3.6`."
  Do not start the content work until the owner has switched or explicitly says to go ahead anyway.
- When the task is tier C and the session runs at high/xhigh, **suggest** lowering effort to save
  usage, but do not block.
- A session that mixes tiers: do the higher-tier work first, then suggest stepping down.

## Repository layout

```
CLAUDE.md                  this file
UBOOT_VERSION              pinned U-Boot version (v2026.10). Change only when the owner decides.
u-boot/                    local U-Boot clone (git-ignored). Created by scripts/setup-uboot.sh
ref/                       datasheets and schematics (git-ignored, vendor copyright). Read them with
                           `pdftotext -layout` and grep for the section, never the whole PDF
astro.config.mjs           site config
src/chapters.mjs           the list of chapters: names, order, `published`. Feeds the sidebar and Contents
src/components/BookContents.astro   the Contents page, built from the pages (never edited by hand)
plugins/uboot-links.mjs     turns `uboot:` links into official source URLs, and gives each a print
                           label (file:lines) that custom.css shows on paper (.md only)
plugins/external-links.mjs  opens links that leave the site in a new tab (.md only)
src/content/docs/<chapter>/       English pages
src/content/docs/vi/<chapter>/    Vietnamese pages (same paths)
scripts/check.mjs          link / version / translation / style checks (npm run check)
scripts/print-book.mjs     the printed book: PDF from the built site via Paged.js (npm run book),
scripts/book.css           with its page layout. Output in build-print/ (git-ignored)
.vale.ini, .vale/styles/   Vale style rules for the prose (Book, BookVI), run by npm run check
.claude/state/handoff.md   current status and next steps
.claude/state/roadmap.md   every planned section with tier, lab and EN/VI status
.claude/glossary.md        EN/VI terminology
.claude/commands/          /next, /post, /translate, /check, /handoff
```

**Words:** a *chapter* is a folder (Chapter 3), a *section* is one page (Section 3.6), and the `##`
headings of a page are its *headings* (3.6.2). "Post" and "part" are old words for section and chapter.
They survive only in names: the `/post` command and the `post:` frontmatter key.

Chapters (folder → number, counted from 1 like a book): `intro` 1 Getting started ·
`build-system` 2 · `boot-flow` 3 · `driver-model` 4 · `code` 5 How the code is organised ·
`writing-code` 6 · `booting-os` 7 · `spl` 8 · `porting` 9 · `real-board` 10 · `appendix`. The
chapters follow one flow: what U-Boot is (1) → how its code is organised and written (2-5) →
writing, changing and porting it (6-10). That flow is only their order, never written into the
book as parts or groups. Every section serves that flow, and each is kept to
about 1,500-2,000 words of prose (roadmap "Size"). Only published chapters (`published: true` in
`src/chapters.mjs`) are on the site. The rest are `draft: true` and show on the dev server only.

## Commands

```sh
scripts/setup-uboot.sh     # clone/update ./u-boot from the official repo and check out UBOOT_VERSION
npm run dev                # local preview: http://localhost:4321/understanding-uboot/
npm run build              # must pass before any commit
npm run check              # must report no errors before any commit
npm run figures            # with the dev server up: text that does not fit in a figure (EN and VI)
npm run book               # after a build: build-print/understanding-uboot-en.pdf (-- --lang vi)
```

Node.js 26 and Vale 3.31 (the prose style checker) live in `~/.local/bin` (installed without sudo).
If `node` or `vale` is not found, use `export PATH=$HOME/.local/bin:$PATH`. `npm run check` runs Vale
on every page: pages with uncommitted changes get each finding listed (a semicolon in prose is an
error), other pages get a one-line count. Run `vale <file>` to see one page's findings.

Build U-Boot out of tree inside the clone so nothing leaks into the repo:

```sh
cd u-boot
make O=build-sandbox sandbox_defconfig && make O=build-sandbox -j$(nproc)
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig all -j$(nproc)
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- orangepi_pc_defconfig all -j$(nproc)
```

Host packages for building U-Boot are listed in `u-boot/doc/build/gcc.rst` and need sudo
(sandbox also needs `efitools`). Never run sudo yourself; ask the owner.

## Writing a section

1. **Research in the source first.** Read the code at the pinned tag in `u-boot/`. Every function
   name, file, line number, config option and behaviour in the section must come from that tree or
   from a lab run. Never write from memory: if you cannot confirm something, say so in the section or
   leave it out.
2. **Run the lab** when the roadmap lists one, and use real output (logs, `bdinfo`, GDB sessions)
   in the section. Trim long output, never invent it.
3. **Write** `src/content/docs/<chapter>/<slug>.md` (or the `vi/` path). Frontmatter:

   ```yaml
   ---
   title: Relocation
   description: One sentence, plain.
   post: "3.6"
   uboot_version: v2026.10
   sidebar:
     order: 6          # the number after the dot in the section number
   ---
   ```

4. **Link to source** with `uboot:` links, which always point to the pinned version:
   `[relocate_code](uboot:arch/arm/lib/relocate_64.S#L22)` or a range `#L22-L40`.
   Quote only short excerpts of U-Boot code (it is GPL-2.0+), always with a link.
   **Show, then link** (owner, 2026-12-13): show what the reader types or sees, not only a link to
   it: commands (the install command from the docs), their output, a `grep` of `.config` for the
   values the text names, `bdinfo`. Show **source code** (C, device tree, assembly, Makefile) only
   when the point needs it **and** the reader can read it by then: C after the source tree is
   introduced (1.4), assembly after 3.2, device tree syntax after Chapter 4 introduces it, so 1.1-1.3
   show no source code. Otherwise say in one sentence what the code does and link to it. Before 1.4 the link text is plain
   words ("the board code", "the flash driver"), not a function name the reader has not met. Keep
   excerpts short (mark cuts with `...`), with the `uboot:` link next to them. Device tree
   excerpts use a plain ```` ``` ```` fence (Expressive Code has no `dts` grammar).
   When the text or the output next to it names a line by number ("line 187"), number the excerpt
   with the real line numbers of the file: ```` ```c showLineNumbers startLineNumber=184 ````.
   This needs an excerpt without cuts.
5. **Check**: `npm run check` and `npm run build` pass. Then update the roadmap status.

### Section skeleton

Every section has the same four pieces in this order, as in 1.1-1.5 (exercises have their own format,
see "Reading order"):

1. **Opening**, one paragraph with no heading: what the section does or which questions it answers, then
   what the reader needs (a build, an earlier section) and the directory the commands run from.
2. **Body**, about five to ten `##` headings that tell one story in order. Each one starts from a question or
   something the reader can see (a command and its output, a figure), then explains it, then links to the
   source. Use `###` only when a heading has separate cases. Headings are short and name the thing, not
   "Introduction", "Background" or "Summary".
3. **Differences on a real board**, only where there are some: a `:::note[On a real board]` box (VI
   `:::note[Trên board thật]`), or a last `##` heading when there is a lot to say.
4. **Key points**, a `:::tip[Key points]` box (VI `:::tip[Điểm chính]`) of three to five lines. It is the last
   thing on the page: no closing paragraph, no "next section" line (the page has previous/next links).

### Style

The model is a classic programming book: short chapter openers, numbered sections, numbered
figures, exercises at the end of each chapter, plain and exact text. It must stay easy to
read for someone new to embedded work. The owner does not want text that reads as machine-written:
every page must sound like a person wrote it, in English and Vietnamese. Reread each draft for AI
tells (stock words like "crucial" or "delve", "not just X but Y", "đóng vai trò quan trọng",
"không chỉ… mà còn", paragraphs of the same shape, a closing line that restates the paragraph,
lines that vouch for the text such as "output is real" or "answers from a real run") and clear what
Vale reports before showing it to the owner. Rules about how the book is written stay in this file
and are never explained to the reader.

- Write like an engineer explaining to a colleague: plain sentences, concrete, specific.
- Prefer prose. Use lists for real lists (steps, options), tables for real comparisons.
- No semicolons in prose or captions (the owner finds they read as machine-written): use a full
  stop, a comma with "and"/"but", or two sentences. Code is exempt.
- No filler ("Let's dive in"), no hype, no emoji. Side remarks go in `:::note[...]` boxes.
- Keep the section focused on one idea; link to other sections instead of repeating them.
- Refer to another section only when the reader needs to go there: something this section requires, a
  concept a later section explains, or steps and numbers to look up. Do not say where something was met
  before ("as Section 1.1 showed", "mà Mục 1.4 đã tìm ra"): drop it, or restate the fact in a few words.
  Test: if the sentence loses nothing without the reference, cut it (owner, 2026-12-19).
- Spell out an abbreviation the first time the handbook uses it, in brackets:
  "SPL (Secondary Program Loader)", "MMU (memory management unit)". Do the same in the Vietnamese
  page. Everyday ones (USB, CPU, RAM) can stay as they are.
- Do not type section numbers. Titles, the sidebar and the `##`/`###` headings of a section are
  numbered like a book from `post:` ("1.1.", "1.1.2.", "1.1.2.1.") by
  `plugins/heading-numbers.mjs` and `src/route-numbers.ts`; heading ids stay unnumbered, so link
  to `#where-it-sits` and refer to sections by name.
- Vietnamese "or" is "hoặc", not "hay", which also means "often" (owner, 2026-12-19). Keep "hay"
  only for a choice between two outcomes ("… hay là …"). For "often" write "nhiều khi", "phần lớn".
- Short descriptions and titles. Repo/site metadata stays short too.

### Figures first

Section 1.1 is the reference for how figures are used. Each `##` heading opens with a figure, then a few
short lines (three to six) that explain it, then links to the source. The text explains the
figure; it does not repeat it.

- **A figure must read as one connected story.** Every step joins the next with an arrow, in order.
  Numbered markers scattered around a diagram with nothing between them are not enough.
- **Show who does what.** When a step copies or loads something, it must be clear which program
  is running and where it runs from. For sequences of stages, draw one panel per step and mark the
  running code (box class `run`, tag "running" / "đang chạy"); draw only the action of that step.
- **Pick the figure type by content:**
  - a flow, left to right, for "what happens, in order";
  - a stack of stages, each box saying where it is stored and where it runs, set next to a bullet
    list that explains each stage (`<div class="figure-side">`, see 1.1.3);
  - a yes/no flowchart for decisions (`hexagon` shapes, see the BootROM figure);
  - a memory map with addresses for "what is where", and before/after maps for things that move;
  - a block diagram of the chip or board for "which part talks to which".
- **Numbers come from the source or a lab run** (addresses, sizes, order of steps), never from
  memory. Note where they come from in a comment in the figure script, never in the caption.
- **Facts checked in vendor documents** (datasheets, schematics, ROM dumps in `ref/`) are stated
  plainly. Do not write "according to the datasheet", cite the document or mention a dump in the
  text or the caption. Note where each fact came from in the handoff or `.claude/lab/README.md`.
- **Not every heading needs a figure.** Kconfig syntax, command lists or driver code are clearer
  as code blocks.
- **How to draw:** figures are inline SVG generated by a Python script per section in
  `.claude/figures/<slug>.py`, built on the shared helpers in `.claude/figures/figlib.py` (boxes,
  arrows, numbered steps, chains, stage boxes, hexagons, legends) and the CSS classes in
  `src/styles/custom.css`, so they follow light/dark mode. The page holds a placeholder
  `<figure class="figure" data-fig="NAME"></figure>`; running the script fills it in on the EN
  and VI pages. Strings in the figure are translated in the script. Check every figure with a
  headless Chrome screenshot at the content width before showing it to the owner, and run
  `npm run figures`, which finds clipped and overlapping text in both languages.
- **Figures are numbered** per section, "Figure 1.1-3" / "Hình 1.1-3" (on a chapter overview, which has
  no `post`, "Figure 1-1"). The script numbers them in page order and gives each one the id
  `fig-NAME`. In the text, introduce each figure with a sentence before it and refer to it as
  `[Figure](#fig-NAME)` (VI `[Hình](#fig-NAME)`): the script rewrites the link text to the current
  number. The caption is the number and a short title, nothing more (owner, 2026-12-13): no
  source, no "not to scale", no sentence that repeats the text. The only exception is a numbered
  list of steps when the figure carries step numbers. A colour key goes inside the figure as a
  legend.
- Cite U-Boot's own documentation and source. Third-party sites that mirror or explain the source
  are not cited (the owner's list is kept outside the repo).

### Reading order

Sections are written in roadmap order, chapter by chapter. A reader going through them in order must never
meet something the handbook has not introduced yet.

- Start each section from something the reader can see in the lab (a log line, command output, a GDB
  stop), then go into the code that produces it.
- Never use a name (function, subsystem, concept) the reader has not met. If a later section covers
  it, explain it in one sentence on first use and link forward.
- Buses and storage (6.4, 7.1): keep hardware and protocol background to one or two paragraphs
  and link out for more. The depth goes to U-Boot's layers, APIs and drivers.
- No "Deep dive" badges or skippable sections (dropped 2026-12-13). If part of a section can be
  skimmed by some readers, the section says so in its opening sentence, which works on the site and
  in print.
- A chapter's `index.md` is its chapter opener: two short paragraphs on what the chapter does,
  who it is for and how it goes about it (only words the reader already knows), a line on reading
  order, and "What you can do after this chapter" in plain words. See `intro/index.md`. No figure
  of the path through the sections (dropped 2026-12-13: the sidebar and the opening paragraphs
  already give the order). Add one only if the path branches.
- Each chapter ends with an `exercises.md` section (the last number of the chapter, e.g. 1.6): a few
  tasks on the lab that use several sections, each answer from a real run inside `<details>`. An
  exercise says what the reader is trying to find out, then asks numbered questions, and each number is
  a real question (hints go outside the list). The answer follows the same numbers ("**1.** ...") and
  starts with the answer itself. See `intro/exercises.md` (owner, 2026-12-19).
- A section written ahead of order gets `draft: true` (dev server only) until its chapter is reached.

### Two languages

- English and Vietnamese pages share the same path; Starlight falls back to English when the
  Vietnamese page is missing.
- **The owner reviews the Vietnamese page, always** (owner, 2026-12-19). Never hand over an English page
  alone: write both languages in the same task, then point the owner to the `/vi/` page. Changes the
  owner asks for go into both. Track EN and VI status separately in the roadmap.
- A chapter's `index.md` is written together with the first section of that chapter, not left as a stub.
- A translation keeps code, identifiers, commands, output and links unchanged, and follows
  `.claude/glossary.md` (most U-Boot terms stay in English in the Vietnamese text).
- When the English page changes, the Vietnamese page must be updated too; `npm run check` flags
  translations that are older than their English page.

## Git

- Default branch is `master`; pushing to it deploys the site.
- Commit only when the owner asks. When the owner says to commit, push to `origin/master` too, without
  asking again (owner, 2026-12-19).
- Never commit `u-boot/`, build output, or `node_modules/`.
