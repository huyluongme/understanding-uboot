# Roadmap

Status of every planned section. Update this file whenever a section changes state.

The chapters follow one flow (owner, 2026-12-13): what U-Boot is (Chapter 1) → how its code is
organised and written (Chapters 2-5) → writing, changing and porting it yourself (Chapters 6-10).
This is only the order of the chapters. It is not a grouping and is not written into the book as
parts. Every section must serve that flow. Topics outside it wait in the backlog at the end.

- **Size:** 46 sections, ten chapter exercise pages and six appendix pages, about 350-400 pages
  in print. Aim for 1,500-2,000 words of prose per section, not counting code and figures. A
  section that grows past that is split or cut. 2.1 is about 2,800 and stays one section (owner, 2026-12-20).
- **Status:** `todo` → `draft` → `review` → `done` (separately for EN and VI). `rewrite` = an old
  page exists but is redone in the current style.
- **Tier:** model/effort the section needs, see "Model & effort policy" in CLAUDE.md
  (A = Opus 5.5 xhigh, B = Opus 5.5 high, C = Opus 5.5 low/medium or Sonnet 5.5)
- **Lab:** S = sandbox, V = QEMU virt, 32-bit Arm (`qemu_arm`), O = QEMU orangepi-pc, H = real board
  (Orange Pi PC), - = reading only. The book is 32-bit Arm throughout (owner, 2026-12-13): both Arm
  targets and the real board use Armv7 cores. What changes on 64-bit Arm is one appendix page (A.5).
- **Published:** the title page, the Contents page, the Preface, the Chapter 1 overview, 1.1-1.6, the Chapter 2 overview,
  2.1 and 2.2 are on the site (`published: true` for `intro` and `build-system`). Every other page is `draft: true` and shows only on the dev
  server. A section goes live (drop `draft: true`) when the owner approves it. Other chapters get
  `published: true` in `src/chapters.mjs` when their first section is approved.
- **File:** `src/content/docs/<chapter>/<slug>.md` (EN) and `src/content/docs/vi/<chapter>/<slug>.md` (VI)

## Chapter 1: Getting started (`intro/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 1.1 | what-is-uboot | What U-Boot is and where it sits | - | B | done | done |
| 1.2 | lab-setup | Setting up the lab: sandbox and QEMU | S V O | B | done | done |
| 1.3 | first-boot | First boot: reading the log and trying commands | V | B | done | done |
| 1.4 | reading-the-source | Finding your way around the source | V | B | done | done |
| 1.5 | debug-toolkit | Debug toolkit: GDB, QEMU and the debug UART | V | B | done | done |
| 1.6 | exercises | Exercises | V O | B | done | done |

Chapter 1 is complete: 1.1-1.6 are published. `rewrite` = the old page exists but must be redone.
The Armv7 primer moved to 3.2 (owner, 2026-12-16), right before 3.3 uses it: 1.5 explains `pc` and `lr` in a sentence where
a crash report needs them, and stepping through start-up assembly moves to 3.3.

## Chapter 2: Build system (`build-system/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 2.1 | kconfig | Kconfig, defconfig and CONFIG_IS_ENABLED() | V O | B | done | done |
| 2.2 | kbuild-outputs | Kbuild, its outputs and binman | V O | B | done | done |
| 2.3 | linker-script | The linker script, sections and linker lists | V O | A | draft | draft |
| 2.4 | exercises | Exercises | V O | B | draft | draft |

## Chapter 3: Boot flow (`boot-flow/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 3.1 | overview | The big picture: board_init_f, relocation and board_init_r | - | B | draft (hidden) | todo |
| 3.2 | armv7-primer | Just enough Armv7 to read U-Boot (old page: `boot-flow/armv7-primer.md`, an ARMv8 draft moved here from 1.5) | V | A | rewrite | rewrite |
| 3.3 | reset-to-main | From reset to _main | V | A | todo | todo |
| 3.4 | global-data | _main, global data and the early malloc | V | B | todo | todo |
| 3.5 | board-init-f | board_init_f and the memory map | V | B | todo | todo |
| 3.6 | relocation | Relocation | V | A | todo | todo |
| 3.7 | board-init-r | board_init_r | V | B | todo | todo |
| 3.8 | main-loop | main_loop, autoboot and the command line | V S | B | todo | todo |
| 3.9 | mmu-cache | MMU and caches | V | A | todo | todo |
| 3.10 | exercises | Exercises | V | B | todo | todo |

Boundaries (2026-12-16): 3.8 follows the flow from `main_loop()` to the prompt and autoboot. How a
command is found and run, and the hush parser, are 5.2. 2.3 explains what a linker list is and how
it works. 5.2 (commands) and 4.3/6.2 (drivers) use it without explaining it again.

## Chapter 4: Device tree & Driver Model (`driver-model/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 4.1 | reading-dt | Reading a device tree: nodes, properties, `compatible`, `reg`, phandles, includes, `.dts`/`.dtsi`/`.dtb` | S | B | todo | todo |
| 4.2 | device-tree | Device tree in U-Boot: `*-u-boot.dtsi`, `bootph-*`, `OF_SEPARATE`/`OF_BOARD`/`OF_UPSTREAM`, the control DTB | S | B | todo | todo |
| 4.3 | dm-concepts | Driver Model: udevice, driver, uclass | S | B | todo | todo |
| 4.4 | dm-binding | Binding and probing: before and after relocation, ofnode and the live tree | S | B | todo | todo |
| 4.5 | exercises | Exercises | S | B | todo | todo |

4.2 explains big-endian from the header of the device tree blob (owner, 2026-12-19, moved out of 1.3):
on `qemu_arm`, `md.b 0x40000000 8` gives `d0 0d fe ed 00 10 00 00` and `md.l 0x40000000 2` gives
`edfe0dd0 00001000`. 1.3 has introduced little-endian only.

Old 4.1 split in two (owner, 2026-12-16): device tree syntax and U-Boot's own use of it did not fit
in one section of about 2,000 words.

Legacy code (owner, 2026-12-16): 4.3 adds a short part on how drivers worked before the driver
model and how to tell which kind a build uses (`CONFIG_DM_*` and `CONFIG_SPL_DM` in `.config`,
which `.o` files are built, as in 1.4). Facts: `doc/develop/driver-model/migration.rst` still lists
subsystems as "In progress" past their deadlines, and 166 defconfigs use legacy I2C at v2026.10.

## Chapter 5: How the code is organised (`code/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 5.1 | code-layers | How the source is layered, and how generic code reaches board code | S V | B | todo | todo |
| 5.2 | commands | Commands and the hush parser | S | B | todo | todo |
| 5.3 | console-log | Console and logging | S | B | todo | todo |
| 5.4 | malloc-lmb | Memory: malloc and lmb | S V | B | todo | todo |
| 5.5 | code-conventions | Writing code the U-Boot way: style, errors and tests | S | B | todo | todo |
| 5.6 | exercises | Exercises | S | B | todo | todo |

## Chapter 6: Writing code (`writing-code/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 6.1 | add-command | Adding a command | S | B | todo | todo |
| 6.2 | first-driver | Writing a driver | S | B | todo | todo |
| 6.3 | new-uclass | Writing a uclass | S | B | todo | todo |
| 6.4 | bus-driver | A driver on a bus: an I2C device | S | B | todo | todo |
| 6.5 | driver-resources | What a driver asks for: clocks, resets, GPIOs, regulators (the consumer APIs only, on sandbox's clk/reset/gpio/regulator drivers and their `test/dm/` tests) | S | B | todo | todo |
| 6.6 | fixing-a-bug | Changing existing code: finding and fixing a bug | S V | B | todo | todo |
| 6.7 | exercises | Exercises | S | B | todo | todo |

6.5 added (owner, 2026-12-16): real drivers and board ports nearly always need clocks, resets and
GPIOs, and the subsystem tours stay in the backlog. Sending patches upstream is not covered (owner).

## Chapter 7: Booting an OS (`booting-os/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 7.1 | storage | Where images come from: MMC, block devices and filesystems | S V | B | todo | todo |
| 7.2 | image-formats | Image formats: legacy and FIT | S V | B | todo | todo |
| 7.3 | bootm | Inside bootm | V | B | todo | todo |
| 7.4 | env-scripts | Environment and boot scripts | S | B | todo | todo |
| 7.5 | bootstd | Standard boot: bootdev, bootmeth, bootflow | S V | B | todo | todo |
| 7.6 | exercises | Exercises | V | B | todo | todo |

Legacy code (owner, 2026-12-16): 7.5 also covers `distro_bootcmd`, the older script-based boot
that `orangepi_pc` still uses (`bootcmd` is `run distro_bootcmd`), next to standard boot. 7.2
already covers the legacy image format.

## Chapter 8: SPL (`spl/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 8.1 | why-spl | Why SPL exists, and one tree for several binaries | S O | B | todo | todo |
| 8.2 | spl-flow | What SPL does at runtime | S O | B | todo | todo |
| 8.3 | sunxi-dram | Case study: Allwinner H3, from BootROM to DRAM | O | A | todo | todo |
| 8.4 | exercises | Exercises | O | B | todo | todo |

Legacy code (owner, 2026-12-16): SPL without the driver model is a main topic, not a side note.
403 of the 545 defconfigs with SPL do not set `CONFIG_SPL_DM`, and `orangepi_pc` is one of them:
its SPL builds the legacy serial driver (`spl/drivers/serial/serial_ns16550.o`, `serial.o`) and
legacy I2C (`CONFIG_SPL_SYS_I2C_LEGACY`, `mvtwsi.o`, `i2c_core.o`), which prints
`Failed to set core voltage!` (seen in 1.1 and 1.2). 8.2 explains it, 8.3 uses it.

## Chapter 9: Porting a board (`porting/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 9.1 | board-anatomy | Anatomy of a board port | - O | B | todo | todo |
| 9.2 | fake-board | A new board from scratch on QEMU | V | A | todo | todo |
| 9.3 | bringup-checklist | A bring-up checklist | V O | B | todo | todo |
| 9.4 | exercises | Exercises | V | B | todo | todo |

## Chapter 10: On real hardware (`real-board/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| 10.1 | bringup | Bringing up an Orange Pi PC | H | B | todo | todo |
| 10.2 | fel-boot | FEL recovery and booting without the SD card (the Orange Pi PC has no SPI flash: FEL over USB, network boot) | H | B | todo | todo |
| 10.3 | port-variant | Porting a board variant | H | A | todo | todo |
| 10.4 | exercises | Exercises | H | B | todo | todo |

## Appendix (`appendix/`)

| ID | Slug | Title | Lab | Tier | EN | VI |
|---|---|---|---|---|---|---|
| A.1 | glossary | Glossary | - | C | todo | todo |
| A.2 | command-cheatsheet | U-Boot command cheat sheet | S | C | todo | todo |
| A.3 | gd-fields | global_data fields | - | B | todo | todo |
| A.4 | gdb-recipes | GDB recipes | V | C | todo | todo |
| A.5 | arm64-tfa | 64-bit Arm and TF-A: BL31, U-Boot as BL33, PSCI from TF-A, OpenSBI in one line. Points to U-Boot's docs (`doc/develop/spl.rst`, `doc/usage/spl_boot.rst`, `doc/board/allwinner/sunxi.rst`, `doc/board/emulation/qemu-arm.rst` "Building (secure)", `doc/usage/fit/multi_spl.rst`). Old 8.4. | - | B | todo | todo |
| A.6 | older-uboot | Reading an older or vendor U-Boot: legacy drivers vs the driver model, a table from old to new (`#define CONFIG_` in `include/configs/*.h` → Kconfig, pinmux in `board_init()` → device tree, legacy drivers → `U_BOOT_DRIVER`, `distro_bootcmd` → standard boot, legacy image → FIT), and using `git log`/`git blame` on mainline to date a vendor tree. Built only from mainline history, no vendor tree is followed (cannot be checked). Owner, 2026-12-16. | - | B | todo | todo |

## PDF edition

The printed book is built from the site with `npm run build && npm run book` (EN) and
`npm run book -- --lang vi` (VI), see `scripts/print-book.mjs` and `scripts/book.css`. The
prototype (front matter, Chapter 1 overview, 1.1) was approved by the owner on 2026-12-13 as the
way to publish the PDF. It is used when the book is written. Fix the print layout then, as needed:

| ID | Task | Tier | Status |
|---|---|---|---|
| P.1 | Prototype: cover, copyright, contents, folios, running heads, source-link footnotes, EN and VI | C | done |
| P.2 | Figure text in print (about 6 pt on B5 now): let figures use the outer margin, or a print font size | C | todo |
| P.3 | Bundle the fonts (Noto Serif/Sans/Sans Mono) so every machine prints the same | C | todo |
| P.4 | Full-book pass when all chapters are written: page breaks, long code blocks, tables, appendix, exercises with `<details>` answers. Seen 2026-12-19: the "when" figure of 1.5 is cut over more than 20 mostly blank pages | C | todo |
| P.5 | Publish: where the PDF goes (release asset or site download) and a version/date on the copyright page | C | todo |

## Backlog (not in the first edition)

Cut on 2026-12-13 to keep the book to its flow and its length. Each can come back as a section or an
appendix page if the owner wants it later.

- Subsystem tours: GPIO, pinctrl, clocks and resets, serial in depth, SPI and spi-mem, USB,
  Ethernet with MDIO and PHY, PCIe, NVMe and virtio. 6.4 shows the pattern on one bus, 6.5 the
  consumer side of clocks, resets and GPIOs, and 5.1 maps the subsystems.
- Raw flash: MTD, SPI NOR in depth, raw NAND, UBI and UBIFS.
- Events, bloblist, bootstage and cyclic in depth (5.1 names them as ways code is hooked in).
- The boot flow on sandbox, 64-bit Arm and RISC-V (old 3.10).
- UEFI in U-Boot, network boot as its own section (7.5 covers PXE/TFTP within standard boot).
- Security and production: verified boot with signed FIT, firmware updates (A/B, bootcount,
  capsules), a secure boot chain with TF-A and OP-TEE. binman moved to 2.2.
- Comparing real ports (Allwinner, Raspberry Pi, i.MX), now a part of 9.1.
- Appendix "Memory map of qemu_arm", now part of 3.5.
