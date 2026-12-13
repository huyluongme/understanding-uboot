# Handoff

_Last updated: 2026-12-13 (Chapter 1 overview and 1.1 approved and published; 1.2-1.7 hidden; book is 32-bit Arm)_

**Numbering changed on 2026-12-10:** parts and posts now count from 1 (old Part 0 = Part 1, old
post 0.1 = 1.1, old 2.6 = 3.6, …). The roadmap, all pages, CLAUDE.md and the commands use the new
numbers. Decision entries dated before 2026-12-10 below keep the old 0-based numbers.

## Where we are

*Understanding U-Boot* by Huy D. Luong is live at https://huyluongme.github.io/understanding-uboot/
with only the title page and the Preface (EN and VI). The ten-chapter plan is in the roadmap,
every other chapter is hidden (`draft: true`). Chapter 1 is being rewritten in the Preface's style: the
overview and 1.1 are approved by the owner and published (`published: true` for `intro`), 1.2-1.7
are still `draft: true` in the older style and stay hidden until each one is approved. Lab (`u-boot/` at v2026.10, sandbox, qemu_arm64, orangepi_pc
on QEMU, captures in `.claude/lab/`) and Vale (`npm run check`) are set up.

## Next

1. [B] Rewrite 1.2 "Setting up the lab" on the 32-bit lab (sandbox, `qemu_arm`, orangepi_pc), EN
   and VI together. Show the owner, then drop its `draft: true` once approved.
2. [B] Then 1.3-1.7 the same way, one section per session, on the 32-bit lab (`qemu_arm`, not
   qemu_arm64: redo the captures). 1.5 becomes "Just enough Armv7" and is tier [A] (xhigh). Then
   the Chapter 1 index if anything changed.
3. Each time a Chapter 1 section is approved, drop its `draft: true`. When 1.2 and 1.3 go live, turn "Section 1.2"/"Section 1.3" in 1.1 (EN and VI) back
   into links, they are plain text now so the site has no dead links.
4. [C] Book-layout leftovers: a Contents page, a fixed section skeleton in CLAUDE.md and `/post`,
   "chapter/section" wording in CLAUDE.md, the glossary and `.claude/commands/`.
5. [B] Chapter 2, starting with 2.1 "Kconfig, defconfig and CONFIG_IS_ENABLED()" (sandbox lab).

## Waiting on the owner


## Decisions

- 2026-12-13: **Captions are the figure number and a short title only** (owner: "Addresses from…",
  "Not to scale" and sentences that repeat the text add nothing). Only exception: a numbered list of
  steps when the figure has step numbers. Colour keys go inside the figure as a legend. Sources of
  numbers go in comments in the figure script. Rule in CLAUDE.md "Figures first". 1.1 updated: all
  captions cut, the BootROM section now states the 8 KiB / 128 KiB SD offsets in the text, "most
  boards/SoCs/bootloaders" softened to "many" (no data), Figure 1.1-7 sentence moved before the SPL
  DRAM paragraph, DTB named where the device tree is first explained.
- 2026-12-13: Real board for Chapter 10 stays the **Orange Pi PC** (owner). Compared with BeagleBone
  Black (no QEMU model of AM335x, so lab and board would be different chips) and Raspberry Pi 2 (GPU
  firmware loads U-Boot, no SPL, no DRAM init in U-Boot). Fallback if the Orange Pi PC cannot be
  bought: **Orange Pi PC Plus** (same Allwinner H3, adds 8-bit eMMC, `orangepi_pc_plus_defconfig`).
  Then update 10.x, the Preface line "an Orange Pi PC, the same board that QEMU emulates" (EN+VI) and
  the roadmap. The QEMU lab stays `orangepi_pc` either way.
- 2026-12-13: **The book is 32-bit Arm throughout** (owner chose plan B). Reason: the boot-chain
  example (Orange Pi PC, Allwinner H3, Cortex-A7) is 32-bit, and QEMU 10.2.1 has no 64-bit Allwinner
  board (only orangepi-pc, bpim2u, cubieboard), so a 64-bit lab could not show BootROM → SPL. Changes:
  lab V is now `qemu_arm` (built, captures `.claude/lab/qemu-arm-*.txt`, same flash/RAM layout as
  virt arm64), 1.5 becomes "Just enough Armv7" (rename `armv8-primer.md` → `armv7-primer.md` when
  rewriting, tier A), old 8.4 "SPL with TF-A and OpenSBI" became appendix A.5 "64-bit Arm and TF-A"
  (U-Boot has no TF-A page of its own, only lines in spl.rst / spl_boot.rst and board docs: sunxi.rst,
  qemu-arm.rst "Building (secure)"), 8.5 exercises → 8.4. The real board in Chapter 10 is an
  **Orange Pi PC** (the board QEMU emulates), no longer an Orange Pi Zero Plus. It has no SPI flash
  (SPI0 only on the 40-pin header, schematic), so 10.2 is "FEL recovery and booting without the SD
  card". Preface (EN+VI) and 1.1 updated, CLAUDE.md build line now qemu_arm. Every older draft and
  lab capture built on qemu_arm64 (1.2-1.7, 3.1) is redone on qemu_arm when its section is rewritten.
- 2026-12-13: 1.1 "What is on a board" reworked three times with the owner. Final shape: block
  list → two facts → "Each block has a place in the address range" (Figure 1.1-3, address map of
  the Allwinner H3 with the CPU and bus, memory vs registers legend; text: the CPU only reads and
  writes addresses, the bus routes by address, memory holds data, a controller address is a
  register) → "Example: the DRAM" (Figure 1.1-4, two numbered writes: SPL to the registers at
  0x01c62000, a program to 0x42000000 through the DRAM window). How SPL fills the registers (type
  from the build, bus width and size detected, `DRAM: 1024 MiB` from board/sunxi/board.c) is one
  paragraph in "BootROM, SPL and U-Boot". Teach the general idea first, then the DRAM example.
  Owner wording rules from this review: "truy cập" not "với tới", "Allwinner H3" in full
  everywhere, no "để" that reads as purpose when it means "put".
- 2026-12-13: **No path figure on chapter openers** (owner). Figure 1-1 removed from the Chapter 1
  overview and `.claude/figures/intro-index.py` deleted: the chapter is a straight line that the
  sidebar and the opening paragraphs already show. CLAUDE.md "Reading order" updated (a path
  figure only if a chapter's path branches).
- 2026-12-13: Owner: show the Chapter 1 overview and 1.1 first, hide the rest. `intro` is
  `published: true`, 1.2-1.7 stay `draft: true`. Overview rewritten ("Chapter"/"Section", no
  "skim" hint for 1.5: per CLAUDE.md the section itself says so in its opening sentence).
- 2026-12-13: **1.1 rewritten** (EN and VI, about 2,000 words of prose each, Vale clean). Same
  story and figures as before, in the Preface's voice: "Section"/"Chapter" (VI "Mục"/"Chương"),
  forward references by number, "many" boards. Cut: the separate "The lab" section (the Preface
  and 1.2 cover it), the TPL/VPL figure (one sentence instead), the release-cycle paragraph (in the
  Preface), most of the TF-A and PSCI detail (8.4 covers it). 13 figures. VI text now says
  "DRAM controller"/"MMC controller" to match the figures (glossary updated). For figure checks
  without the dev server: render the page's `<figure>` lines into a standalone HTML with
  Starlight's `dist/style/props.css` + `src/styles/custom.css` and screenshot it with headless
  Chrome at 630px (light and `data-theme="dark"`).
- 2026-12-13: **Chapter 1 hidden as well.** The site shows only the title page and the Preface.
  All of Chapter 1 is `draft: true` and is rewritten in the Preface's style from the next session
  (owner). The roadmap marks 1.1-1.7 `rewrite`. This replaces "only Chapter 1 is published" in the
  restructure entry below.
- 2026-12-13: Preface and wording rules (owner): the book says "Chapter"/"Section" (VI
  "Chương"/"Mục"), not "Part"/"post". No "Deep dive" badges. No lines that vouch for the text
  ("output is real", "answers from a real run", "checked"), and the book's writing rules are never
  explained to the reader (both removed from the Preface, Vale rule `SelfAssurance`). The Preface
  lists the ten chapters plainly, with no grouping. Opening line says "the bootloader on many
  embedded Linux boards" (owner chose "many" over "most": no data to back a share).
- 2026-12-13: Git history squashed into one first commit, "Understanding U-Boot: start the book"
  (owner), force-pushed. Git user name for this repo is "Huy Duc Luong". The `Co-Authored-By: Claude`
  trailer stays (owner). Names of the model books and of the third-party site the book does not cite
  were removed from repo files and kept in Claude's memory only.

- 2026-12-13: **Book restructured around one flow** (owner): what U-Boot is (Chapter 1) → how the
  code is organised and written (2 Build system, 3 Boot flow, 4 Device tree & Driver Model, 5 How
  the code is organised) → writing, changing and porting (6 Writing code, 7 Booting an OS, 8 SPL,
  9 Porting a board, 10 On real hardware), plus the appendix. The flow is only the chapter order:
  the owner does not want it written into the book as three parts (corrected the same day). 45
  sections + exercise pages, 1,500-2,000 words of prose each, about 350-400 pages. Old buses,
  storage and security chapters cut (topics listed in the roadmap backlog), `core/` became `code/`,
  `writing-code/` is new, binman moved to 2.2, MMC added as 7.1, coding conventions + tests became
  5.5, first driver/uclass moved to Chapter 6. Only Chapter 1 is published: the other chapters are
  `draft: true` and their sidebar groups show on the dev server only (`published` flag in
  `astro.config.mjs`). Chapter 1 and the 3.1 draft were renumbered to match (e.g. relocation is now
  3.5, MMU 3.8, env 7.4, standard boot 7.5, SPL+TF-A 8.4, porting Part 9). The Preface lists the
  ten chapters. `npm run check` now flags Vale findings only on changed lines, older findings are
  counted.

- 2026-12-13: Prose style check with Vale 3.31 (owner asked for a tool that flags machine-written
  text). Installed in `~/.local/bin` from the GitHub release (checksum checked). Rules: `.vale.ini`,
  `.vale/styles/Book` (semicolons = error, AI words, "not just … but", "this is where … comes in",
  em dash = warnings) and `.vale/styles/BookVI` (Vietnamese stock phrases, "Điều này" openers).
  `npm run check` lists findings for pages with uncommitted changes (errors fail the check) and a
  count for other pages. At setup the only findings were 96 semicolons in 1.3-1.6 and 3.1, fixed as
  each post is reworked. Not run in CI (deploy only builds).

- 2026-12-13: License changed (owner: free to read and share for learning, nobody may modify or sell
  it). Text, figures and the PDF: **CC BY-NC-ND 4.0** (`LICENSE`, official legalcode.txt). Example
  code, site code and scripts stay **MIT** (`LICENSE-CODE`), so readers can reuse the example
  drivers. U-Boot excerpts stay GPL-2.0+. Versions published 2026-12-06..13 remain CC BY-SA 4.0.
  Copyright page should say "for translations or other uses, contact the author". Author name
  (owner): **Huy D. Luong** on EN pages, **Lương Đức Huy** on VI pages (family name last in
  English). Done: README License section, LICENSE-CODE holder, `<meta name="author">`. To do: title
  page, copyright page, Preface signature. Owner may set the GitHub profile name to "Huy Duc Luong".

- 2026-12-13: The book is called **Understanding U-Boot** (owner), no subtitle on the title page
  (owner agreed, as in the classic books used as models). One-line description: "A book on how U-Boot's code works and how
  to write and change it." (VI "Sách về cách code U-Boot hoạt động, và cách tự viết, tự sửa nó.").
  The copyright block follows the usual copyright page: "Copyright © … Some rights reserved.",
  license, trademark note, no-warranty disclaimer, contact.
  Repo, Pages URL and package renamed to `understanding-uboot` (GitHub repo renamed with `gh`, now
  installed and logged in; deployed, old URL is 404). Goal: a PDF ebook later, built from
  the same Markdown as the site (keep both). The book stays concise and QEMU-first.

- 2026-12-12: Post 1.1 got two short sections after 1.1.1 (owner's request): 1.1.2 "What U-Boot looks
  like" (real orangepi_pc boot log from QEMU and version / mmc info / help md, trimmed with `...`,
  capture `.claude/lab/what-is-uboot-demo.txt`) and 1.1.3 "The lab" (what it is, the three targets,
  QEMU explained once there). 1.1.9 no longer re-explains QEMU. Sections now 1.1.1-1.1.12.

- 2026-12-12: Owner: do not cite the datasheet, the schematic or the sunxi-blobs dump in posts. State the
  facts plainly (rule in CLAUDE.md "Figures first"). Removed from 1.1 text and captions of Figures
  1.1-2, 1.1-3, 1.1-4. Sources stay recorded in this file (entries below) and in ref/.

- 2026-12-12: Post 1.1 restructured so it follows one board before widening out (owner: the jump
  from the board section to the qemu_arm64 reset vector broke the story). Order now: 1.1.1 what a
  bootloader does, 1.1.2 what is on a board, 1.1.3 at power-on (new Figure 1.1-4 poweron: reset vector
  0xffff0000 in the BootROM, MMC reads the SD card, image into SRAM), 1.1.4 BootROM/SPL/U-Boot,
  1.1.5 how the BootROM finds an image, 1.1.6 where each stage sits in memory, 1.1.7 boards without a
  BootROM and other chains (qemu_arm64 simple case, three chains, phases, TF-A, OpenSBI), then U-Boot
  proper, what is left, one code base. 14 figures. Rule kept: no names the reader has not met
  (removed CONFIG_SPL_MAX_SIZE and kernel_addr_r/environment from the early sections).

- 2026-12-12: Section 1.1.2 ends with Figure 1.1-3 "One write to RAM" (CPU -> bus -> DRAM controller ->
  DDR3, address minus 0x40000000, window bar half used), the real mw.l/md.l log at 0x42000000 from
  QEMU orangepi-pc (`.claude/lab/what-is-uboot-ram.txt`), and a note "Who decides these addresses".
  Later figures renumbered again (reset vector is now 1.1-4).

- 2026-12-12: The owner put vendor documents in `ref/` (git-ignored): `Allwinner_H3_Datasheet_V1.2.pdf`
  (614 pages, memory map in section 4.1, pages 84-85) and `OrangePi_pc_schematic_v1.3.pdf` (DDR3 2x16
  p.5, SY8106A on S-TWI p.7, DEBUG header = UART0 p.15). Figure 1.1-2 now cites them. Settled: H3
  N-BROM 0xffff0000-0xffff7fff (32K), SRAM A1 64K at 0 (U-Boot's cpu_sun4i.h "16 KiB" is a generic
  value), A2 32K at 0x44000, C 44K at 0x10000, DRAM window 0x40000000-0xbfffffff (2G). The earlier
  notes below about the SRAM size and the sunxi-blobs dump are superseded by this.

- 2026-12-12: Post 1.1 got a new section "What is on a board" (Figure 1.1-2, the Orange Pi PC as
  blocks: SoC with CPU, BootROM, SRAM, controllers; DRAM chips and other parts on the board), at the
  owner's request. Later figures renumbered. New CSS classes for hardware diagrams: board, soc,
  memry, ctrl, part, bus. SRAM size left out: U-Boot's cpu_sun4i.h says A1 is 16 KiB, QEMU maps
  64 KiB. Waiting for the owner's review.
  Section 1.1.2 is a list from the outside in (board, SoC, CPU, BootROM/SRAM, bus, controllers,
  parts), saying plainly that the H3 is the SoC and the CPU is inside it (owner was confused).
  BootROM is "just below 4 GiB" (mach-sunxi/Kconfig SUNXI_SRAM_ADDRESS help), not QEMU's 0xffff0000:
  do not quote QEMU addresses as if they were the real board's.
  Later the same day: the real H3 BootROM is at 0xffff0000, from the NBROM dump in
  github.com/smaeul/sunxi-blobs (sun8iw7p1/nbrom: sections "0xffff0000 text", symbols start
  "0xffff0000 reset"; dumped with U-Boot `md`). sun8iw7p1 = H3 (Allwinner SDK name). linux-sunxi.org
  and forum.armbian.com refuse automated fetches; the H3 datasheet could not be downloaded. Check
  with `md.l 0xffff0000` on a real H3 board when one is available.

- 2026-12-12: No semicolons in prose or captions (owner: they look machine-written). Removed from
  1.1, 1.2, the Part 1 overview and 1.7, EN and VI. Posts 1.3-1.6 still have them: remove them
  during each rework. Rule in CLAUDE.md "Style".

- 2026-12-12: QEMU's orangepi-pc has no BootROM code; QEMU copies SPL from the SD image into SRAM
  before the CPU starts (lab capture `what-is-uboot-reset.txt`). Post 1.2 now says so in a note
  instead of "QEMU emulates the BootROM".

- 2026-12-06: U-Boot pinned to **v2026.10** (latest stable). Upgrade about once a year, not every release.
- 2026-12-06: Site tool **Astro Starlight** (MkDocs Material went into maintenance mode in 11/2025;
  its successor Zensical supports one language per site). Node 26 LTS installed in `~/.local`.
- 2026-12-06: English is the default language; Vietnamese at `/vi/` with fallback to English.
- 2026-12-06: Source links go to the official repo `git.u-boot-project.org` (GitLab), not the GitHub mirror.
- 2026-12-06: Licenses: writing CC BY-SA 4.0 (`LICENSE`), code MIT (`LICENSE-CODE`).
- 2026-12-06: Real board planned later: Orange Pi Zero Plus (Allwinner H5), bought around Part 4/7.
- Plan: 12 parts (0-11) + appendix, 73 entries; tiers and labs in `roadmap.md`.
- 2026-12-06: Git identity for this repo (local config): Huy Duc Luong (since 2026-12-13, was "Huy Luong Duc") <huyluongme.cs@gmail.com>.
- 2026-12-06: Lab captures are kept in `.claude/lab/` (committed with the repo), not in the scratchpad.
- 2026-12-06: Labs use the unmodified defconfigs (-Os), since that is what runs on boards; posts
  mention `CONFIG_CC_OPTIMIZE_FOR_DEBUG` where line-level stepping needs it.
- 2026-12-06: Figures are hand-written inline SVG inside the .md (no diagram dependency), coloured
  with Starlight variables so they follow light/dark mode; styles in `src/styles/custom.css`
  (`.figure`, box classes `rom`/`ub`/`fw`/`os`). Text in the SVG is real text, translated per page.
  Generator for post 0.1's figures: `.claude/figures/what-is-uboot.py <en|vi>`. Check the layout
  with headless Chrome at the content column width (~630px) before publishing.
- 2026-12-06: Posts are written in roadmap order, part by part; no jumping ahead (the owner found
  2.1 assumed source-tree and ARMv8 knowledge that Part 0 had not given yet). A new post 0.3
  "First boot" (boot log + first commands) goes before the source-tree post (now 0.4).
- 2026-12-06: Posts written ahead of order are parked with Starlight's `draft: true` (dev only).
- 2026-12-06: Part 9 "Working with upstream" (9.1 sending patches, 9.2 tracking releases) dropped
  by the owner as not needed; "On real hardware" is now Part 9 (posts 9.1-9.4).
- 2026-12-06: Goal of the handbook (owner): after reading in order, the reader understands how
  U-Boot code is organised and written and can write and change it. Written into CLAUDE.md.
- 2026-12-06: Restructure: Core infrastructure moved up to Part 4 (Boot OS needs lmb and hush,
  2.8 needs commands); new Part 5 "Buses & peripherals" (subsystem map, GPIO/pinctrl/clk/reset,
  serial, I2C, SPI, USB, Ethernet/MDIO/PHY, PCIe/NVMe/virtio) and Part 6 "Storage & filesystems"
  (MTD, SPI NOR, raw NAND, UBI/UBIFS, block devices, filesystems); old 3.8 tour became 5.1, old
  5.1 storage-stack became 6.5; new 4.1 "How U-Boot code is written". Then SPL 7, Boot OS 8,
  Porting 9, Security 10, Real hardware 11. Protocol background stays short (owner: it is general
  embedded knowledge); the depth goes to U-Boot's side.
- 2026-12-06: Against "reader gets lost": concepts introduced lightly in 0.3, lab-first posts,
  richer part index pages, "Deep dive" sidebar badge (1.3, 2.2, 2.6, 2.9, 2.10, dropped on
  2026-12-13), an exercise per part. Rules in CLAUDE.md "Reading order".
- Open: UBI/UBIFS is not enabled in sandbox_defconfig; post 6.4 needs a config fragment and a
  check that it works on the sandbox NAND emulator (drivers/mtd/nand/raw/sand_nand.c).
- 2026-12-06: Possible upstream issue (not reported, not checked against master): on qemu_arm64
  (EFI_LOADER=y) a fault before relocation recurses forever in do_sync(), because
  efi_restore_gd() reads efi_gd from BSS that is not cleared yet. Details in the lab README.
- 2026-12-10: Book-style numbering (owner): sidebar groups "1. Getting started" … "12. …" (appendix
  unnumbered), page titles and sidebar links "1.1. …", headings "1.1.1.", "1.1.1.1.". Generated, not
  typed: `plugins/heading-numbers.mjs` (mdast, keeps the unnumbered heading ids) and
  `src/route-numbers.ts` (Starlight route middleware). Parts and posts count from 1 (owner asked, same day; renumbered everywhere). Part index pages
  are not numbered. `github-slugger` added as a direct dependency.
- 2026-12-10: Abbreviations are spelled out on first use in the handbook (rule in CLAUDE.md).
- 2026-12-10: "Figures first" approved by the owner after three passes on post 1.1; written into
  CLAUDE.md and `/post`.
- 2026-12-10: Owner found the first rewrite of 1.1 too long and wordy. 1.1 now opens with "The reset
  vector": a memory-map figure of qemu_arm64 and orangepi-pc at reset (from QEMU `info mtree` and
  GDB at the first instruction, `.claude/lab/what-is-uboot-reset.txt`), then the chain figure with
  one short paragraph, then a short BootROM section. Prefer figures and short paragraphs for
  concepts like this.
- 2026-12-10: Post 1.1 starts from the whole boot chain (power on → BootROM → SPL → U-Boot →
  kernel → init) and what a BootROM does (Allwinner H3 as the example, eGON header hexdump in
  `.claude/lab/what-is-uboot-egon.txt`) before saying what U-Boot is (owner's request).
- 2026-12-06: Part 0 approved by the owner; each part index ends with a small lab exercise whose
  answers (from a real run) sit in <details> blocks.
