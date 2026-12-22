# Handoff

_Last updated: 2026-12-23 (2.2 approved and published, 2.3 and 2.4 are drafts waiting for the owner's review)_

**Numbering changed on 2026-12-10:** parts and posts now count from 1 (old Part 0 = Part 1, old
post 0.1 = 1.1, old 2.6 = 3.6, …). The roadmap, all pages, CLAUDE.md and the commands use the new
numbers. Decision entries dated before 2026-12-10 below keep the old 0-based numbers.

## Where we are

*Understanding U-Boot* by Huy D. Luong is live at https://huyluongme.github.io/understanding-uboot/
with the title page, the Contents page, the Preface, the Chapter 1 overview,
1.1-1.6, the Chapter 2 overview, 2.1 and 2.2 (EN and VI). The ten-chapter plan is in the roadmap. Every other chapter is hidden. Lab (`u-boot/` at
v2026.10, sandbox, qemu_arm, orangepi_pc on QEMU, captures in `.claude/lab/`), Vale
(`npm run check`) and the PDF prototype (`npm run book`) are set up.

## Next

1. The owner reviews 2.3 and 2.4 when they have time: `/vi/build-system/linker-script/` and
   `/vi/build-system/exercises/`, both `draft: true`. Apply the changes to EN and VI. When 2.3 is approved: drop
   `draft: true`, set it to done in the roadmap, and turn the two plain "Section 2.3" / "Mục 2.3" in 2.2
   (`kbuild-outputs.md`) into links, the second one to `#linker-lists` / `#linker-list`. A published page must not link to
   a draft: the link is dead on the live site and `npm run check` does not notice it. Same for 2.4.
2. [B] 3.1 "The big picture: board_init_f, relocation and board_init_r" (rewrite of the old draft, with the Chapter 3
   overview). 2.3 already explains why the addresses in the copy have to be corrected (`.rel.dyn`), that `.bss` lies on
   top of `.rel.dyn` and is cleared before `board_init_r()`, and the rule for code before relocation. It leaves `gd` to
   3.4 and `relocate_code()` to 3.6.
3. Optional (owner): say in 1.2 why `gnueabihf` and that other Arm toolchains build U-Boot too
   (needs `gcc-arm-linux-gnueabi` and `gcc-arm-none-eabi` installed to check in the lab).
4. Optional, small: 15 code boxes on the published pages 1.2-1.5 (EN) are wider than the page and get a scroll bar
   (1.2: 7, 1.3: 4, 1.4: 2, 1.5: 2). A box holds 77 characters, 74 inside an answer. 2.2-2.4 were checked and fit.

## Waiting on the owner

- Review of 2.3 and 2.4, Vietnamese pages first.
- The model table in CLAUDE.md and the tier line in the roadmap name Opus 5.5. The owner switched to Opus 5.6 on
  2026-12-21 and asked to go on, so say whether both should name Opus 5.6.

## Decisions

- 2026-12-23: **2.2 approved and published** (owner). 1.4 and 2.1 link to it now. `u-boot/build-kb-*` deleted. 2.3 and 2.4
  stay drafts until the owner has read them.

- 2026-12-22: **2.2, first remarks of the owner** applied, EN and VI. Three passages were hard to follow: `--whole-archive`
  (said what the flag does, not why), the map file (named `Discarded input sections` without showing it) and `OBJCOPY`
  (only numbers). Now `cmd/bdinfo.o` on qemu_arm runs through the first two (Figure "gc", one `grep` that shows both
  headings of the map with line numbers), and the ELF file is opened up (`xxd` of the header, Figure "elf"). Without
  `--whole-archive` qemu_arm keeps 13 of 115 commands (tried, `kbuild-link-parts.txt`). `do_bdinfo()` is called by name
  in `boot/image-board.c`, but only in a debug build of that file, so the text says "in the qemu_arm build".
  Same fault fixed in 2.3: the `.bss` part of `u-boot.lds` is now shown where the text talks about it.

- 2026-12-22: **2.3 and 2.4 drafted** (EN and VI, Vale clean, figures checked), captures and numbers in
  `.claude/lab/README.md`. 2.3 (about 2,000 words, figures `layout`, `run`, `list`) follows one question: `md` remembers where
  it stopped, so where is its variable when the image is in flash? Sections of mem.o -> `u-boot.lds` and the map ->
  `CONFIG_TEXT_BASE` and `.rel.dyn` -> `md` reads its own variables in flash and in RAM -> `__bss_end` as an array -> the
  list `cmd` with `KEEP`/`SORT`. Note box: SPL that no longer fits its `.sram`. No assembly is shown (3.2).
  2.4 has five exercises, all on qemu_arm and the Orange Pi PC (no sandbox, so the lab column changed from S V to V O):
  a setting of your own, the SD card image by hand, 64 KiB of zeros, a counter that starts at 33, U-Boot
  without `KEEP`. The reader builds in `build-ex` and undoes each change with `git checkout`.
- 2026-12-22: **2.2 corrected before the review**: Kbuild came to U-Boot in 2013 and Kconfig in 2014 (git log), so they were
  not taken over together. `mkimage` runs three times in the Orange Pi PC's build, not twice. `BINMAN` is not the last
  line, `OFCHK` is. The plain copy to `u-boot.bin` on qemu_arm comes from `OF_OMIT_DTB`, not from `OF_BOARD` directly.
  The `lib/efi_selftest` programs are rebuilt on every `make`, and the text says so now.

- 2026-12-21: **2.2 drafted** (EN about 1,800 words, VI, three figures in `.claude/figures/kbuild-outputs.py`, Vale
  clean, `npm run figures` clean). Story: `touch` one driver and read the build lines (tags table, `V=1`) ->
  Kbuild's `libs-y`/`obj-y` descent and `built-in.a` (Figure "descend", PL011 driver) -> the link command,
  `--whole-archive` + `--gc-sections`, `u-boot.map` with `do_bdinfo` kept and `bdinfo_print_size` discarded
  (this answers 1.4's "Section 2.2 explains the map file") -> the files in the build directory (Figure
  "outputs": plain copy on qemu_arm, CAT of u-boot.dtb on the Orange Pi PC, table of the side files) -> the
  SPL pass (`Makefile.xpl`, `PHASE_ := SPL_`) -> the two `mkimage` headers (eGON for the BootROM, the 64-byte
  legacy header for SPL) -> binman (Figure "pipeline", binman's map, the sector 0x40 + 0x10 that fixes
  `0x8000`, why binman exists). Note box: orangepi_pc2 without `BL31` fails with Error 103 but still writes
  a fake image (tried). Device tree syntax is not shown (binman node described in words, Chapter 4 not yet
  read). Captures `.claude/lab/kbuild-*.txt`.
  `npm run check` still warns that `vi/build-system/kconfig.md` is older than EN: the last commit changed
  only an EN figure label, so it is a false alarm. Touching the VI file in the next commit clears it.

- 2026-12-20: **Monospace labels in figures fixed** (owner's go-ahead). `.figure .mono` now uses
  `--__sl-font-mono`, which `scripts/book.css` defines for the PDF too. `npm run figures`
  (`scripts/check-figures.mjs`) measures the text of all figures, EN and VI. It found two labels that were cut off,
  1.3 "printenv, setenv, $name" and 2.1 (EN) "if (0) branch dropped", both fixed.
- 2026-12-20: **2.1 reworked with the owner, approved and published** (EN and VI): new "What Kconfig is", `depends on` /
  `select` / `imply` explained purpose first (the owner approved this way of explaining), `#ifdef` against
  `IS_ENABLED()` with a typo to try. It is now about 2,800 words (EN). 2.1.7 was rewritten twice: it now uses `MMC_WRITE` and three ideas only (two passes, two groups of lines, leave `SPL_` open). The owner
  decided not to split it. 1.4 and 1.6 link to it now.
- 2026-12-20: **`menuconfig` shown as screens** (owner asked for screenshots and a short introduction, 2.1.1).
  `screen()` in `figlib.py` draws a `tmux capture-pane -e -p` file as an SVG figure, so it is numbered like
  the others and prints well. Found on the way, fixed the same day: `.figure .mono` in custom.css uses
  `--sl-font-mono`, which Starlight does not define (it is `--__sl-font-mono`), so monospace labels in all
  figures show in the normal font. Fixing it makes labels wider, so every figure needs a new look.

- 2026-12-19: **The owner always reviews the Vietnamese page** (owner). Both languages are written in one
  task (CLAUDE.md "Two languages", `/post`). A chapter's `index.md` is written with its first section.

- 2026-12-19: **2.1 drafted** (EN, about 1,750 words, three figures, Vale clean). The lab is `qemu_arm` and the
  Orange Pi PC, not sandbox, because sandbox already has nearly every command on. Story: turn `mtest` on
  in `menuconfig` -> its default range 0x0-0x1000 erases the first 256 KiB of qemu_arm's flash (writing
  0x20 is the erase command, checked with a single `mw.l 0 20`) -> set the range in RAM -> `depends on`,
  `select`, `imply` on the Orange Pi PC -> `savedefconfig` -> `auto.conf`/`autoconf.h`, `#ifdef` vs
  `IS_ENABLED()` -> `sunxi_gpio.c` compiled twice for `CONFIG_IS_ENABLED()` -> `CFG_`. Not tested: the
  failed `select` warning, only read in `scripts/kconfig/symbol.c`.

- 2026-12-19: **Book layout finished.** Contents page (`contents.mdx`, EN and VI) before the Preface in the
  sidebar, with a second link on the title page. `src/components/BookContents.astro` builds it from the
  pages (chapters, sections, `##` headings), published pages only, drafts too on the dev server. The
  chapter list moved from `astro.config.mjs` to `src/chapters.mjs`, `published` included. The PDF skips this
  page and keeps its own contents. CLAUDE.md has a "Section skeleton" and fixed words: chapter, section,
  heading. `/post` and the `post:` key keep their names. Known print bug, left for P.4: the "when" figure
  of 1.5 is cut over more than 20 pages.

- 2026-12-19: **Fewer cross-references** (owner found "như Mục 1.4 đã làm" and the like too frequent).
  Recall-only references cut from 1.1-1.6, EN and VI, rule in CLAUDE.md "Style". Kept: prerequisites,
  forward pointers, steps or numbers to look up. In 1.3 the `bad CRC` line is now explained on the spot.

- 2026-12-19: **1.6 rewritten** on `qemu_arm`, EN and VI, approved by the owner, Vale clean. Five
  exercises: half the RAM (`-m 512M`, predict relocaddr and the crash address, 1.2/1.5), keeping the
  environment (`-drive if=pflash,index=1`, find the CRC in env.img, edit a byte, 1.2/1.3), a command the
  other board lacks (`flinfo`, 1.4), two lines of the log (`DRAM:` in flash, `Net:` in RAM, one GDB
  session, 1.3-1.5), a write past the end of RAM (`mw.l 0x7ffffff0 0x12345678 8`, 1.5). The old
  `gd->flags` question was dropped (`gd` is not introduced in Chapter 1). The owner said the 2026-12-19
  fixes to 1.3 and 1.4 are fine.
  Owner's first review, applied EN+VI: answers are numbered like the questions (rule in CLAUDE.md), "the
  first address after the RAM" is now "outside the RAM" with the last RAM address given, 1.6.2 explains
  how `saveenv` packs the variables and the CRC with a 16-byte example (Figure 1.6-1,
  `.claude/figures/exercises.py`, bytes from `mkenvimage`, not shown on the page to keep it short), 1.6.3 is rewritten around one question, why the Orange Pi PC has
  no `flinfo` (`mmc` dropped, and the answer tells "is not set" from no line at all in `.config`), and 1.6.5 asks which register holds the bad address.

- 2026-12-19: **1.5 rewritten** on `qemu_arm` (was qemu_arm64), EN and VI, approved by the owner, about 1,800
  words (EN), Vale clean. Story: crash at the prompt (`md.l 0x80000000 1`, just past the RAM) -> report ->
  `addr2line` -> reload symbols (`symbol-file`, `add-symbol-file -o`) -> callers (break `bad_mode`, set
  pc/sp/lr from the report, `bt`) -> `LOG_DEBUG` and early `printf()` through the debug UART -> crash
  with no report (`-d int`, `break data_abort`, `$lr - 8`) -> which tool when. Three figures in
  `.claude/figures/debug-toolkit.py` (lookup, symbols, when), new CSS class `cover` in custom.css.
  Dropped from the old draft: stepping through assembly (3.3), QEMU monitor, frame-record loop,
  the arm64 `efi_gd` story. Not checked on hardware: the JTAG note rests on `doc/develop/gdb.rst`.
  Owner's first review (2026-12-19), applied EN+VI: source excerpts are numbered when the text names a
  line (`@expressive-code/plugin-line-numbers`, off by default), "hay" meaning "or" is now "hoặc" on the
  title page, the Preface, 1.1, 1.3, 1.4 and 1.5 (`vi/boot-flow/armv7-primer.md` still has it, fix it with
  the rewrite of 3.1), and the "frame 2" passage now follows the bad pointer up to `argv[1]`. Both rules are in
  CLAUDE.md. `scripts/print-book.mjs` prints the numbers and the +/- of a diff. After a change to the
  code block config, stop the dev server and delete `.astro/data-store.json`, `--force` does not clear it.

- 2026-12-19: **Owner's reread of the published pages**, all fixed EN+VI:
  - Preface: VI wording of the C/command-line requirement. "Both Arm targets are 32-bit..." had no
    visible purpose: now "Chapter 10 needs an Orange Pi PC" where the labs are listed, and "32-bit
    Arm throughout" next to the 64-bit appendix page. No promise to move to newer releases: the
    book is written on v2026.10 only (replaces "upgrade about once a year" of 2026-12-06).
  - 1.2: VI "bảo make" -> "yêu cầu make", clearer ELF bullet (symbols and debug information).
  - 1.3 "Memory": the big-endian device tree read is gone (too hard for a first boot). Only the
    `0x12345678` write to RAM, read back with `md.l` and `md.b`, and a four-byte table for
    little-endian, then the flash write. Big-endian waits for 4.2 (roadmap note).
  - 1.4: the `U_BOOT_CMD` arguments are a bullet list. The compile database paragraph had no clear
    purpose: it is now its own skippable section, "Reading the code in an editor", and it no longer
    claims where "Go to Definition" lands (never tested in an editor). `make tags`/`cscope`
    dropped. 522 entries are 520 distinct files, text fixed.

- 2026-12-16: **Roadmap review** (owner agreed to all but upstream patches). 3.1 and 3.2 swapped:
  3.1 is the big picture (`boot-flow/overview.md`), 3.2 the Armv7 primer, right before 3.3 uses
  it (all "Section 3.1" references to the primer are now 3.2, CLAUDE.md "assembly after 3.2").
  Old 4.1 split into 4.1 "Reading a device tree" and 4.2 "Device tree in U-Boot", DM sections are
  4.3/4.4, exercises 4.5 (1.4 now says "Chapter 4" instead of section numbers). New 6.5 "What a
  driver asks for: clocks, resets, GPIOs, regulators" (sandbox), fixing-a-bug 6.6, exercises 6.7.
  Roadmap notes the boundaries 3.8/5.2 and 2.3/5.2/6.2. Sending patches upstream is not covered
  (owner has not done it). 46 sections, six appendix pages.

- 2026-12-16: **Armv7 primer moved from 1.5 to 3.1** (owner). Chapter 2 needs no assembly, so the
  reader now learns it right before Chapter 3 uses it, and Chapter 1 is run, read, find, debug.
  Chapter 1: 1.5 Debug toolkit, 1.6 Exercises. Chapter 3: 3.1 Armv7 primer, old 3.1-3.9 became
  3.2-3.10. Files: `intro/armv8-primer.md` -> `boot-flow/armv7-primer.md` (EN+VI, old ARMv8 draft,
  still to rewrite), figure script -> `armv7-primer.py`, frontmatter of debug-toolkit, exercises,
  overview renumbered. Every "Section/Mục/post/bài N.N" reference was renumbered on all pages
  (published: 1.1 -> 3.6, 1.2 -> 3.5 and 1.5, 1.3 -> 3.6 and 3.1, 1.4 -> 3.1, Chapter 1 opener ->
  1.6). Chapter 1 opener and the Preface's chapter list no longer promise assembly in Chapter 1,
  Chapter 3's list starts with the primer. CLAUDE.md: "assembly after 3.1", exercises "e.g. 1.6".
  The Preface's numbering example (3.6.2) is unchanged. 1.5 explains `pc`/`lr` in one sentence for
  crash reports, stepping through start-up assembly goes to 3.3.

- 2026-12-16: **1.4 approved and published** (owner). `draft: true` dropped (EN+VI), roadmap
  done/done, "Section 1.4"/"Mục 1.4" in 1.3 is a link now, and 1.4 links back to 1.3.

- 2026-12-16: **AI disclosure** (owner): Claude is not named as author, the byline stays Huy D.
  Luong. One sentence says the book was co-written with Claude: on the copyright block of the
  title page ("Co-written with Claude, an AI model by Anthropic." / "Viết chung với Claude, một mô
  hình AI của Anthropic."), at the start of the Preface's Feedback section ("I co-wrote this book
  with Claude, ..." / "Tôi viết cuốn sách này chung với Claude, ...") and in README.md. Kept short
  on purpose (owner): no section on the process.

- 2026-12-16: **Legacy (pre-driver-model) code** (owner asked whether the book should handle it,
  since vendor trees still use it). Decided: no parallel "old U-Boot" track. Legacy that is still
  in mainline v2026.10 is taught where it shows up, from the lab: SPL without DM on `orangepi_pc`
  (Chapter 8, 403/545 SPL defconfigs lack `SPL_DM`), `distro_bootcmd` next to standard boot (7.5),
  how drivers worked before DM and how to tell which kind a build uses (4.2). New appendix A.6
  "Reading an older or vendor U-Boot": old-to-new table and dating a vendor tree with
  `git log`/`git blame` on mainline, no vendor tree followed. Notes are in the roadmap under
  Chapters 4, 7 and 8. 1.4 is unchanged.

- 2026-12-16: **1.4 rewritten** on `qemu_arm` and `orangepi_pc` (was qemu_arm64), EN and VI,
  `draft: true`, prose about 1,700 words (EN), Vale clean. First section allowed to show C: the
  `env_set_default()` printf, `U_BOOT_CMD(md, ...)`, the start of `U_BOOT_DRIVER(serial_pl01x)` and
  its `pl01x_serial_id` table. No device tree syntax (the old `fdt print` block and the
  orangepi-pc.dts excerpt were dropped, one sentence each instead). Sections: the top level, what
  one board uses (defconfig -> `.config` grep -> directories), finding the code behind a log line /
  a command / a device (`git grep`, with the bad CRC line as the format-string example), which copy
  your build uses (`dram_init` x330, `.o` files, `u-boot.map`, compile database), the docs in
  `doc/`. Four figures in `.claude/figures/reading-the-source.py` (top, board, find, which).
  Lab capture `reading-source-qemu.txt` (md repeats on an empty line). Forward references as
  plain text: 1.5, 2.1, 2.2, 4.1, 4.3, 5.1, 5.2, 6.1, 9.1, Chapter 4.

- 2026-12-14: **1.3 approved and published** (owner). `draft: true` dropped (EN+VI), roadmap
  done/done, "Section 1.3"/"Mục 1.3" in 1.1 and 1.2 are links now.
  Then (owner asked how 1.3 links to a real board): new section "On a real board"/"Trên board
  thật" puts the orangepi_pc log next to qemu_arm and explains the lines qemu_arm lacks (ident
  string, CPU:, Model:, WDT:, MMC:, env on FAT with the failed saveenv, preboot USB). qemu_arm stays
  the main lab: saveenv fails on orangepi_pc (no FAT partition), it has no NOR flash, and its QEMU
  log has three fake errors. Prose is now about 2,300 words (EN), above the 2,000 target.

- 2026-12-14: **1.3 rewritten** on `qemu_arm` (was qemu_arm64), EN and VI, prose about 1,800
  words (EN) and 1,900 (VI), Vale clean, no source code (commands and output only). New captures
  `first-boot-arm*.txt`, runner `qemu-arm-run.py`, figure script `.claude/figures/first-boot.py`
  (4 figures: boot log steps with relocation marked, autoboot flowchart, the environment's three
  places, the virt address range with the two `mw` writes). Fixed from the old draft: "No USB
  controllers found" comes from board_late_init(), not preboot. The log block shows the bad CRC
  line as the terminal shows it (the "Loading Environment" text is overwritten by `\r`), and the
  text says so. The `fdt` command part was dropped (device tree syntax waits for Chapter 4).
  Owner review ("too detailed for a first boot?"): agreed in part. Cut the heap size and
  CONFIG_UNIT_TEST detail, the env size/CRC line, the #32 naming, the 56-vs-51 rows, the sector
  count. Links in prose now read as plain words ("board code", "flash driver", "default") instead
  of function names the reader has not met (dram_init(), dm_announce(), ...). Kept: the line-by-line
  reading (1.2 promises it), the bad CRC overwrite note, the md.l endianness note, every link.
  VI reworded paragraph by paragraph after the owner found it clunky (EN clause order kept in
  Vietnamese), EN bad-CRC, countdown and closing paragraphs smoothed too.
  Owner asked why env variables appear before the Environment section: order kept (log ->
  autoboot follows the screen, env was met in 1.1/1.2), but the Flash: paragraph now recalls what
  the environment is and links to the section, and the qemu-arm.env detail is said only there.
  VI explanatory colons replaced by "vì"/"ví dụ"/new sentences.
  Prose now about 1,690 words (EN), 1,820 (VI). Rule for 1.1-1.3: no function names as link text.
  The countdown line in 1.1 and 1.2 (EN+VI) had two spaces before the digit, fixed to one as in
  the real output (owner, 2026-12-14).

- 2026-12-13: **1.2 approved and published** (owner). `draft: true` dropped (EN+VI), roadmap
  done/done. "Section 1.2"/"Mục 1.2" in 1.1 and the Preface are links now, and 1.2 links back to
  1.1. 1.2 still names 1.3, 1.6, 3.4 and Chapters 2, 3, 8 as plain text (hidden pages).

- 2026-12-13: **Only show code the reader can read** (owner, on the `env_import()` excerpt in 1.2:
  "không phải cái gì cũng show code… người đọc chưa có khái niệm gì về cấu trúc code"). 1.2 (EN+VI)
  keeps commands and output (apt list, make, `-h`, `.config` greps, `bdinfo`, logs) and drops all
  eight source excerpts (Makefile line, `-D` callback, sandbox.dtsi node, `lmb_reserve()`,
  `env_import()`, binman node, SY8106A code, crt0.S lines): each is one sentence plus a link now.
  CLAUDE.md "Show, then link" rewritten: source code only when needed and readable (C after 1.4,
  assembly after 1.5, device tree after Chapter 4). Prose about 2,020 words (EN), 2,140 (VI).

- 2026-12-13: Emphasis fillers count as AI tells (owner): "đúng trường hợp…", "đây chính là",
  "thật ra", "ngay trên máy", repeated "tức". Removed from 1.2 (EN "right where", "in fact",
  "your own PC" too). New Vale rule `.vale/styles/BookVI/Emphasis.yml` (warning). The four hits on
  published VI pages were fixed at the owner's request (preface "ngay trên máy", "chính là" →
  "cũng là", intro/index "ngay trên máy", what-is-uboot "chính là"). The old drafts 1.3-1.7 still
  have some, fixed when each is rewritten.

- 2026-12-13: 1.2 reread for clarity (owner: "thư mục đó là thư mục gì? … đọc vào không hiểu gì"),
  EN and VI rewritten paragraph by paragraph: every "that directory"/"đó" names the thing, terms
  are explained by what they do (cross compiler, `-j$(nproc)`, `-nographic`, symbols, `relocaddr`
  vs `reloc off`), the three apt packages are a list, the `.config` values are a list, the three
  QEMU-only log lines are a list, `bad CRC` now shows `env_import()` (env/common.c:443-455), the
  GDB block shows the `pgprot_set_attrs` line it explains, the `dd` paragraph says what
  `seek=8` and `conv=notrunc` do (580,688 bytes without notrunc, checked). Prose is now about
  2,200 words (EN), above the 2,000 target: clarity first, owner to decide if it should be cut.

- 2026-12-13: 1.2 review (owner): **show the command or code instead of only citing it**,
  wherever it fits. 1.2 (EN+VI) now shows the apt-get list from gcc.rst, the Makefile line that
  needs efitools, the `-D` callback, the sandbox.dtsi reserved node and the `lmb_reserve()` check,
  part of `-h`, `.config` greps for qemu_arm and orangepi_pc (real output), the binman node
  (trimmed), the SY8106A/clock code and the two crt0.S lines. Links stay next to each excerpt.
  `dts` is not a language Expressive Code knows: device tree excerpts use a plain fence. Made a
  general rule ("Show, then link" in CLAUDE.md, Writing a post step 4) at the owner's request.

- 2026-12-13: **Printed book prototype** (owner asked for a PDF that looks like a book, not a
  browser print). `npm run build && npm run book [-- --lang vi]` →
  `build-print/understanding-uboot-<lang>.pdf` (git-ignored). `scripts/print-book.mjs` reads the
  page order from the built sidebar (so only published pages go in), cleans each page in Chrome
  (Expressive Code → plain `<pre>`, ids prefixed per page, `uboot:` links → footnotes with
  file:lines, other web links → URL footnotes, links between pages → links inside the PDF), adds
  cover, copyright page and contents, and lays it out with Paged.js (`pagedjs` + `puppeteer-core`
  devDependencies, system Google Chrome, no Chromium download). `scripts/book.css`: B5
  (176x250 mm), Noto Serif body, Noto Sans headings, Noto Sans Mono code, chapters on a right-hand
  page, sections on a new page, roman numbers in the front matter, footnotes numbered per section.
  Page numbers, running heads and the contents' page numbers are computed in `folios()` after
  layout, because Paged.js's `counter-reset: page` does not hold in Chrome 159 and its
  `string-set` values lose their closing quote. Paged.js also cannot parse `:is()` in CSS, so
  custom.css avoids it. Known limits: figures drawn 770 px wide shrink to about 6 pt text on B5,
  fonts come from the system. Owner approved the prototype: keep it and use it to publish the PDF
  when the book is written, fixing the print layout then (roadmap "PDF edition", P.2-P.5).

- 2026-12-13: **Source links in print** (owner). Printed/PDF pages lose link targets, so
  `plugins/uboot-links.mjs` (hast plugin `ubootLinksPrint`) gives every `uboot:` link a
  `data-src="path:lines"`, or `data-src-lines=":lines"` when the link text already is the whole
  path, and `@media print` in `custom.css` prints it after the link in small grey text
  ("leaves the CPU clock as it is (board/sunxi/board.c:667-670)"). No change on the web and no
  change to how posts are written. Print CSS also keeps headings with the next block and hides the
  heading anchor icons. Checked with Chrome print-to-PDF of 1.2. Footnotes (Paged.js or similar)
  are a later option if a real print layout is wanted. The dev server must be restarted after a
  plugin change (it keeps the old module).

- 2026-12-13: **1.2 rewritten** on the 32-bit lab (EN ~1,460 words of prose, VI ~1,580, Vale
  clean). Sections: three targets, source and tools, one tree three builds, sandbox, qemu_arm,
  Orange Pi PC on QEMU, attaching GDB. Five figures (lab, builds, dt, qmap, sd), captions are
  number + title only, qmap keeps its numbered steps. GDB part cut to connect + break at
  `board_init_f` + `bt` (before relocation). Reloading symbols after relocation moved to 1.6. GDB
  prints warnings and names `pgprot_set_attrs` at pc 0: a weak function dropped by
  `--gc-sections` whose debug info still says address 0 (checked with nm and readelf aranges),
  explained in one paragraph. Sandbox `ERROR ... -17`: sandbox.dtsi reserves the last 8 KiB of RAM,
  U-Boot already holds the top, `lmb_reserve()` returns -EEXIST. All three builds redone clean,
  captures `.claude/lab/lab-setup-{sandbox,qemu-arm,opi,gdb}.txt`. VI title shortened to "Dựng
  lab: sandbox và QEMU". Later sections are named as plain text ("Section 1.3"), not links, while
  they are hidden.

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
