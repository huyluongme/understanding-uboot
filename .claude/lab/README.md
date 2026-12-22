# Lab captures

Raw output from lab runs, kept for writing posts. Built from v2026.10, qemu_arm64 and sandbox
defconfigs unchanged (-Os, no debug options). Captured 2026-12-06.

- `sandbox-bdinfo.txt`  `./build-sandbox/u-boot -d .../sandbox.dtb -c "version; bdinfo"`
- `qemu-bdinfo.txt`     QEMU virt, -m 1G: boot log, `bdinfo`, a few env vars
- `qemu-gdb-serial.txt` serial log of the GDB run
- `session.gdb` / `gdb-session.txt`  GDB at board_init_f, relocate_code, board_init_r, with
  `print *(gd_t *)$x18` before relocation and gd->flags after (0x8801100)
- `orangepi-pc-boot.txt`  orangepi_pc from SD image (`dd ... bs=1k seek=8` into a 64M file),
  `-M orangepi-pc -drive if=sd,format=raw,file=sd.img`: SPL + U-Boot banners, `bdinfo`, `version`
- `post.gdb` / `gdb-post.txt`  the shorter session quoted in post 1.2

Run a GDB script: start `qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic
-bios build-qemu_arm64/u-boot.bin -s -S` from `u-boot/`, then, also from `u-boot/`,
`gdb-multiarch -q -batch -x ../.claude/lab/post.gdb build-qemu_arm64/u-boot`.

Facts noted for later posts (verified in this run):
- qemu_arm64 is POSITION_INDEPENDENT with TEXT_BASE 0, so relocaddr == reloc_off == 0x7f48f000 (1 GiB).
- Pre-reloc gd (x18) = 0x401fddf0, just under CUSTOM_SYS_INIT_SP_ADDR 0x40200000. New gd 0x7e44ed80.
- board_init_r is entered with `b`, so GDB's caller frame is stale LR (crt0_64.S:139).
- -Os merges gd->flags writes: breakpoint in board_init_r reports board_r.c:100 (initr_reloc).
- orangepi_pc: TEXT_BASE 0x4a000000, relocaddr 0x7df88000, reloc_off 0x33f88000. SPL prints
  "Failed to set core voltage" because QEMU has no SY8106A. `-kernel u-boot` (ELF) prints nothing
  with the default OF_SEPARATE config.
- orangepi_pc SD layout: u-boot.img header (magic 27051956) is at 40 KiB of the card (8 KiB SPL
  offset + SPL padded to 32 KiB), while CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_SECTOR=0x40 (32 KiB).
  How SPL maps one to the other is not worked out yet: start at
  board_spl_mmc_get_uboot_raw_sector() in arch/arm/mach-sunxi/board.c (Part 8).
- orangepi_pc env: kernel_addr_r=0x42000000 fdt_addr_r=0x43000000 ramdisk_addr_r=0x43400000.
- `qemu-flash-write.txt`  qemu_arm64: `mw` to flash at 0x100 does not change it, `mw` to DRAM does
  (used in post 3.1 for "code runs from memory it cannot write")
- qemu_arm64 System.map: __image_copy_end = __bss_start = __rel_dyn_start = 0x140628,
  __bss_end 0x150a68, __rel_dyn_end 0x16f3e0. BSS overlays .rela.dyn (armv8/u-boot.lds OVERLAY).
- `overview.gdb` / `overview-gdb.txt`  qemu_arm64 at relocate_code: the planned layout from gd
  (ram_top 0x7fe00000, TLB 0x7fde0000 size 0x14000, video 0x7f5e0000-0x7fde0000, relocaddr
  0x7f48f000, mon_len 0x150a68, bd 0x7e44ef90, new_gd 0x7e44ed80, fdt 0x7e34ed80, sp 0x7e32dff0).
  Used for the figure in post 3.1. Why ram_top is 0x7fe00000 and not 0x80000000 (RELOC_ADDR_TOP=y,
  get_mem_top()) is not worked out yet: post 3.5.
- `first-boot-raw.txt` / `first-boot.txt`  qemu_arm64 boot (key pressed) and a command session:
  version, help (124 entries), bdinfo, printenv, dm tree, dm uclass, coninfo, bootflow scan -l,
  mtd list, flinfo, md/mw, setenv, pci. `.txt` has the ANSI escapes stripped (ESC 7 / ESC 8 leave
  a stray "78" before "Cannot persist EFI variables").
- `first-boot-saveenv.txt`  help md, setenv bootdelay 5, saveenv, reset (env OK after reset, full
  autoboot run with bootflow scan), md.l 0x40000000 (DTB magic), fdt addr/print/list.
- qemu_arm64 facts: the malloc() line is a debug() that shows because CONFIG_UNIT_TEST=y defines
  DEBUG in common/dlmalloc.c. Env at 0x4000000 (bank 2), bad CRC at every fresh QEMU start; saveenv
  survives `reset` but not QEMU exit. flinfo: bank 1 sectors 0x0-0x17ffff RO (U-Boot), bank 2
  0x4000000-0x403ffff RO (env), set by cfi_flash.c flash_protect.
- `source-tree-pl011.txt`  qemu_arm64 `fdt print /pl011@9000000` (compatible "arm,pl011").
- Source-tree facts for post 1.4 (v2026.10): 6851 .c files in git; `int dram_init(void)` defined in
  330 files (242 board/, 85 arch/, 2 drivers/, 1 include/); drivers/serial has 55 .c, qemu_arm64
  builds 2; gen_compile_commands.py -d build-qemu_arm64 gives 544 entries (529 .c, 15 .S);
  178 defconfigs set CONFIG_ARCH_SUNXI=y; u-boot.map: dram_init from qemu-arm.o / board/sunxi/board.o.
- Post 1.5 (ARMv8 primer), qemu_arm64, captured 2026-12-06. Scripts run as in "Run a GDB script":
  `armv8-calls.gdb`/`.txt` (x29/x30 in apply_core_errata, registers at board_init_f),
  `armv8-sysregs.gdb`/`.txt` (x1, x9, VBAR_EL1, CPACR_EL1, MIDR stepping),
  `armv8-el.gdb`/`armv8-el.txt` (cpsr and CurrentEL with -machine virt / virt,virtualization=on /
  virt,secure=on), `armv8-sctlr.gdb`/`.txt` (SCTLR_EL1 at _start, relocate_code, main_loop; VBAR and
  cpsr at main_loop), `armv8.gdb`/`armv8-gdb.txt` (first combined session), `armv8-objdump.txt`
  (objdump of the reset path, _main with its literal pool, start of board_init_f).
- ARMv8 facts: QEMU virt starts U-Boot at EL1 (cpsr 0x3c5), EL2 with virtualization=on (0x3c9),
  EL3 with secure=on (0x3cd); all three boot to the prompt. With secure=on the log shows
  "Core: 49 devices, 12 uclasses" and "Flash: 32 MiB" (not explained yet). MIDR_EL1 = 0x411fd070
  (Cortex-A57 r1p0); QEMU's gdbstub does not expose MIDR but does expose SCTLR_EL1, VBAR_EL1,
  CPACR_EL1, CNTFRQ_EL0 (62500000; CONFIG_COUNTER_FREQUENCY=0 so start.S leaves it). SCTLR_EL1
  & 0x1005 is 0 at _start and relocate_code, 0x1005 at main_loop. VBAR_EL1 0x2800 -> 0x7f491800
  after relocation. lowlevel_init is 3 instructions on qemu_arm64 (no GIC, no MULTIENTRY).
  GDB `x/i` decodes the _TEXT_BASE data word as `udf #0` (objdump knows it is data): worth a line
  in post 1.6.
- Post 1.6 (debug toolkit), qemu_arm64, captured 2026-12-06. `debug-run.py <out> <cmd>...` boots
  qemu_arm64 with pexpect and runs commands (env QEXTRA adds QEMU options);
  `debug-gdbcrash.py <gdb-out> <qemu-out> <gdb cmd>...` boots to the prompt with `-s`, attaches GDB
  with symbols at 0x7f48f000, breaks in do_sync, types `md.l 0x5000000000 1`, then runs the commands.
  - `debug-abort.txt` the report; `debug-abort-lookup.txt` GDB info line / list, addr2line;
    `debug-abort-gdb.txt` frame-record walk from pt_regs->regs[29] (ends in flash at 0xf0: stale
    x29 from lowlevel_init, _main never writes x29); `debug-abort-gdb-regs.txt` setting $pc/$sp/
    $x29/$x30 from pt_regs then `bt` (gets 3 frames, stops at do_mem_md; not used in the post);
    `debug-abort-qemu-int.log` `-d int` for the same crash (then hvc PSCI calls for the reset).
  - `debug-step.gdb/.txt` display/i, stepi, x/i on _TEXT_BASE (`udf #0`), bt in lowlevel_init
    (stops: start.o has no .eh_frame), bt in initf_dm (inlined frames). `debug-nexti.gdb/.txt`
    nexti at `bl apply_core_errata` steps into it; `advance *0xec` works.
  - `debug-early-printf.patch` / `debug-early-crash.patch` (printf + read of 0x5000000000 at the
    top of board_init_f). Built in `u-boot/build-dbg` (defconfig + DEBUG_UART_ANNOUNCE; still holds
    the crash build). `debug-uart-announce.txt` printf build; `debug-nouart-prebuffer.txt` same
    with DEBUG_UART off (line still shows, via PRE_CONSOLE_BUFFER, implied by ARCH_QEMU);
    `debug-early-crash-uart.txt` crash build with debug UART (marker + printf, then nothing;
    without debug UART: 0 bytes). `debug-early-crash-qemu-int.log`: ext abort 0x96000010 at ELR
    0x311b8, then endless alignment faults 0x96000021 FAR 0x443 ELR 0x37594 (puts).
    `debug-early-crash.gdb/.txt`: do_sync -> efi_restore_gd() sets x18 = efi_gd = 0x403.
    `debug-early-crash-monitor.txt`: QEMU monitor info registers (PC 0x2a00, X18 0x403, SP
    0x40000000) and info mtree -f.
  - Why efi_gd = 0x403 before relocation: BSS is not cleared yet and overlays .rela.dyn
    (build-dbg: __bss_start = __rel_dyn_start = 0x140680, efi_gd 0x14b4e8 = r_info of rela entry
    1860, R_AARCH64_RELATIVE = 1027). So do_sync() cannot report a pre-relocation fault on
    qemu_arm64 (EFI_LOADER=y). Possibly worth an upstream report; not checked against master.
  - Seen in `-d exec` but not explained: `cpu_io_recompile` at 0x17c/0x180, i.e. save_boot_params
    storing x0-x3 into saved_args, which before relocation is in flash (0x137000) on qemu_arm64,
    so the stores are probably lost. Look at this for post 3.2.
- Part 1 exercise (index page), 2026-12-06: `part0-exercise-mw.txt` (`mw.l 0x5000000000 0`:
  esr 0x96000045, elr 0x2089c = do_mem_mw, cmd/mem.c:170, `str w20, [x1]`), `part0-exercise.gdb`
  / `.txt` (break announce_dram_init at 0x31360, inlined into board_init_f, GD_FLG_RELOC clear).
- `what-is-uboot-egon.txt`  first bytes of the orangepi_pc SD image: the eGON header the BootROM checks (post 1.1)
- `what-is-uboot-reset.txt`  PC at reset and QEMU's memory map for qemu_arm64 and orangepi-pc (post 1.1)
- `lab-setup-sandbox-dt.txt`  sandbox with and without -D (2026-12-12, post 1.2): 116 devices / 62
  uclasses with u-boot.dtb, 30 / 15 with the auto-built tree (only /binman).
- `what-is-uboot-ram.txt`  orangepi_pc in QEMU: kernel_addr_r, bdinfo (DRAM 0x40000000 size
  0x40000000), md.l/mw.l/md.l at 0x42000000 (reads 00000000, then 12345678). Run with
  `python3 .claude/lab/opi-run.py <out> <sd.img> <cmd>...` (SD image as in post 1.2). QEMU maps
  0x40000000-0x40000fff as dramc.row-mirror: do not use it for RAM examples.
- `what-is-uboot-demo.txt`  orangepi_pc in QEMU: full boot log, then version, mmc info, help md
  (post 1.1, "What U-Boot looks like").
- 2026-12-13, the book switched to 32-bit Arm (owner): `qemu_arm` replaces `qemu_arm64` as lab V.
  Build: `make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig all`.
  Run: `qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin`.
  `qemu-arm-reset.txt`: PC 0x0 at reset, first instruction `b 0x2e8 <reset>`, flash0 0x0-0x3ffffff,
  flash1 0x4000000-0x7ffffff, RAM 0x40000000-0x7fffffff (same layout as virt arm64).
  `qemu-arm-boot.txt`: boot log, version, bdinfo (Build = 32-bit, relocaddr 0x7f6c6000, TEXT_BASE 0,
  serial PL011 at 0x09000000). Older captures (`qemu-bdinfo.txt`, `qemu-gdb-serial.txt`, `qemu-flash-write.txt`, `armv8-*`, `debug-*`, `overview*`, `gdb-*`,
  `session*`, `post*` and `first-boot*` are from qemu_arm64 and must be redone on qemu_arm when their
  sections are rewritten.

- Section 1.3 (qemu_arm, 32-bit), captured 2026-12-14. `qemu-arm-run.py <out> [--autoboot] <cmd>...`
  boots qemu_arm with pexpect from `u-boot/` (key pressed unless --autoboot) and runs commands.
  `first-boot-arm.txt`: help (115 entries), help md, version, printenv, dm tree (56 rows), coninfo,
  md/mw on RAM (0x40000000 DTB magic, 0x42000000 write sticks) and flash (0 unchanged), flinfo
  (bank 1 sectors 0x0-0x13ffff RO, bank 2 0x4000000-0x403ffff RO), mtd list, setenv/saveenv/reset.
  `first-boot-arm-autoboot.txt`: the full `bootflow scan -lb` run. A fresh QEMU after a saveenv
  session shows bad CRC and bootdelay=2 again (bank 2 has no backing file).
- qemu_arm facts: "No USB controllers found" is printed by board_late_init() -> usb_init() in
  board/emulation/qemu-arm/qemu-arm.c (USB_KEYBOARD=y), before Net:, not by preboot (preboot's
  `usb start` returns at once since usb_started is set). env/env.c prints "Loading Environment
  from Flash...\r", so on a terminal the bad CRC warning overwrites it (captures show both).
  The countdown is "\e[2K\rHit any key to stop autoboot: %d" (one space before the digit).
  Heap = SYS_MALLOC_LEN 16 MiB + ENV_SIZE 256 KiB (TOTAL_MALLOC_LEN, include/env_internal.h).
  virtio-net#32 takes its number from virtio-pci.l#0 (virtio seq 32, after 32 virtio_mmio slots).

- 1.3 endianness (2026-12-14): `md.b 0x40000000 8` gives `d0 0d fe ed 00 10 00 00`, `md.l 0x40000000 2` gives `edfe0dd0 00001000`.
- `mw.l 0x42000000 0x12345678` then `md.b 0x42000000 4` gives `78 56 34 12` (CPU writes little-endian). libfdt reads with fdt32_to_cpu = be32_to_cpu (include/linux/libfdt_env.h:22).
- orangepi_pc on QEMU (2026-12-14): `saveenv` gives "Saving Environment to FAT... Unable to use mmc 0:0... Failed (1)" (sd.img has no partitions), `flinfo` is "Unknown command". Boot log: preboot `usb start` finds 8 buses (usb@1c1a000 ... usb@1c1d400), 0 storage devices. bootcmd is `run distro_bootcmd` (not bootflow).

- Section 1.4 (2026-12-16). `reading-source-qemu.txt`: `help md`, `md.l 0x40000000 4` then an empty
  line (md repeats from 0x40000010), `dm tree` (serial_pl01x row). Source facts at v2026.10:
  `git grep -n "Warning - bad CRC" -- '*.c'` finds nothing, `"using default environment"` finds
  env/common.c:393 (env_set_default) and tools/env/fw_env.c; `'"memory display"'` -> cmd/mem.c:1317;
  `U_BOOT_DRIVER(serial_pl01x)` -> drivers/serial/serial_pl01x.c:416, of_match list at :371-375.
  `git grep "^int dram_init(void)" -- '*.c' | wc -l` = 330 (246 board/, 83 arch/, 1 drivers/,
  324 files). drivers/serial/ has 55 .c; qemu_arm builds serial-uclass + serial_pl01x, orangepi_pc
  serial-uclass + ns16550. u-boot.map: dram_init at 0x00002ad8 size 0x20 (qemu-arm.o) and
  0x4a002818 size 0x36 (board/sunxi/board.o). .config set options: 529 (qemu_arm), 563
  (orangepi_pc), defconfigs 72 and 16 lines. 178 defconfigs with ARCH_SUNXI=y. Compile database
  for qemu_arm (`gen_compile_commands.py -d build-qemu_arm -o <scratch>`): 522 entries, 500 C,
  22 .S, 520 distinct files, only qemu-arm.c of the 324 files that define dram_init() is in it; the tree has 6851 .c files. doc/usage/cmd/ has 121 pages. HELP_Q is ", .q" only when
  __LP64__ (include/compiler.h:149-153).

- Section 1.5 (2026-12-19), qemu_arm, replaces the arm64 `debug-*.txt` captures above.
  `gdb-arm-session.py <port> <bin> <elf> <stopped 0/1> <out> <gdb cmd>...` runs QEMU and GDB together
  (a command `QEMU:text` continues and types text at the U-Boot prompt). Use other ports to run several at once.
  - `debug-arm-abort.txt` report of `md.l 0x80000000 1`, `debug-arm-abort-int.txt` its `-d int` log
    (DFSR 0x210, external abort). `debug-arm-who-called.txt` break bad_mode, `set $pc/$sp/$lr` from
    the report, full `bt` (.debug_frame makes 32-bit Arm unwind well), frame 2, `buf`, argv[1].
  - `debug-arm-reload.txt` symbols at reloc off, `((gd_t *)$r9)->reloc_off` at relocate_code. With both
    symbol sets loaded a breakpoint gets two locations, but variables are read from the flash copy
    (usb_started 224 instead of true), so the post discards the first set. GDB disables breakpoints
    set before the reload.
  - `debug-arm-print.txt` `#define LOG_DEBUG` on line 1 of common/board_f.c (Relocation Offset
    7f6c5000, 0x1000 lower than the normal build) and printf at the top of board_init_f().
  - `debug-arm-early-crash.txt` a data abort before interrupt_init() never prints: get_bad_stack in
    arch/arm/lib/vectors.S stores to IRQ_STACK_START_IN, still 0x0badc0de, and aborts again. Tried before
    relocation (patched build) and after it (in initr_env, by setting pc). interrupt_init() runs
    after "Err:" and before "No USB controllers found". `$lr - 8` at data_abort is the failed instruction.
  - `debug-opi-early-printf.txt` orangepi_pc, DEBUG_UART off: the early printf comes out just before
    the banner (pre-console buffer). Reading 0x80000000 there does not abort in QEMU.
  - `debug-sandbox-gdb.txt` sandbox under gdb-multiarch. With `-m 512M`, reloc off is 0x5f6c6000.
  - `u-boot/build-debug` holds the LOG_DEBUG build of qemu_arm. `build-dbg` is the old arm64 one.

- Section 1.6 (2026-12-19), qemu_arm, replaces the arm64 `part0-exercise*` captures.
  - `exercises-arm-512m.txt` `-m 512M`: relocaddr 0x5f6c6000, crash at 0x60000000, same reloc pc 0x958b4.
  - `exercises-arm-env1.txt` / `env2` / `env3`: QEXTRA="-drive if=pflash,format=raw,index=1,file=env.img" with
    a 64 MiB file (QEMU refuses other sizes). Save bootdelay=5, boot again (OK, 5), boot after byte 143
    was changed to 9 (bad CRC, 2). `exercises-arm-env-file.txt` is the hexdump of env.img. The CRC is zlib
    crc32 over bytes 4 to 0x3ffff, checked: 0xe830f364.
  - `exercises-opi-flinfo.txt` orangepi_pc: `flinfo` unknown, `help mmc`.
  - `exercises-arm-log-lines.txt` one GDB session: announce_dram_init 0x2acc8, reload, initr_net 0x7f6f1400.
  - `exercises-arm-mw2.txt` `mw.l 0x7ffffff0 0x12345678 8` and `md.l` after the reset (four numbers
    written). `exercises-arm-mw-gdb.txt` the same in GDB: after setting pc/sp/lr, `info locals` in
    do_mem_mw() prints wrong values (registers not restored), so the page uses the report's registers.

Section 2.1 (Kconfig), 2026-12-19, build directories removed afterwards:
- `kconfig-mtest-default.txt`  qemu_arm with CMD_MEMTEST=y and the default range: bare `mtest` (Ctrl-C), then
  `md.l` at 0, 0x3fff0 (both erased) and 0x40000 (untouched). Second part: one `mw.l 0 20` erases the same
  256 KiB. `reset` boots again because QEMU reloads the -bios image.
- `kconfig-mtest.txt`  the same with SYS_MEMTEST_START/END 0x41000000/0x42000000: 0 errors.
- `menuconfig-main.ans`, `-search.ans`, `-memtest.ans`  screens of `menuconfig` on qemu_arm (tmux, 80x24, the last
  one 80x26), `tmux capture-pane -e -p` with colours. Drawn by `screen()` in `.claude/figures/figlib.py`.
  Leave `menuconfig` from its own menu (Esc twice, No) before closing tmux. After `tmux kill-session` alone,
  `mconf` keeps running and takes a whole CPU core (2026-12-20). Check with `pgrep -a mconf`.

Section 2.2 (Kbuild, outputs, binman), 2026-12-21. Fresh builds in `u-boot/build-kb-qemu`, `build-kb-opi`
(same `.config` as `build-qemu_arm` / `build-orangepi_pc`, checked with diff) and `build-kb-pc2`:
- `kbuild-qemu-build.txt`, `kbuild-opi-build.txt`  full logs of `make -j` after the defconfig.
- `kbuild-qemu-touch.txt`  rebuild after `touch drivers/serial/serial_pl01x.c`. `common/version.o` and the
  `lib/efi_selftest` apps are rebuilt on every `make`, so `u-boot` is always linked again.
- `kbuild-v1-one-file.txt`  `make V=1 drivers/serial/serial_pl01x.o`. The gcc line is 1,555 characters.
- `kbuild-outputs.txt`  `ar t` of cmd/built-in.a (61 objects, thin archive of 9,668 bytes), sizes of all
  outputs, `cmp u-boot.bin u-boot-nodtb.bin` (qemu_arm, identical: OF_OMIT_DTB=y, Makefile L1509-L1522), the two map lookups
  (do_bdinfo kept at 0x4a009be8, bdinfo_print_size discarded, only arch/microblaze calls it), `xxd` of the
  eGON header (checksum at 0xc, length 0x6000 at 0x10), `mkimage -l u-boot.img`, binman's map and command.
- `kbuild-link-parts.txt`  (2026-12-22) qemu_arm: the six functions of bdinfo.o, the two headings of u-boot.map with the
  lines of do_bdinfo and bdinfo_print_size, the link without `--whole-archive` (13 of 115 commands left, 12 of 99 on
  the Orange Pi PC, done with `--start-group` in `build-kb-*`), the parts of the ELF file, and `-bios u-boot` (silent).
- `kbuild-pc2-missing-bl31.txt`  orangepi_pc2 (H5, aarch64-linux-gnu-) without BL31: binman warns, make exits
  with Error 103, but u-boot-sunxi-with-spl.bin (884,245 bytes) is written with fake bl31.bin/scp.bin
  (0-byte files in binman-fake/).
- Facts from the source: SPL finds u-boot.img at SYS_MMCSD_RAW_MODE_U_BOOT_SECTOR (0x40) +
  ..._DATA_PART_OFFSET (0x10) = sector 0x50 = 40 KiB (common/spl/spl_mmc.c L424-L429,
  board_spl_mmc_get_uboot_raw_sector() in arch/arm/mach-sunxi/board.c takes the max with the eGON length).
  mkimage pads sunxi-spl.bin to 8 KiB (PAD_SIZE in tools/sunxi_egon.c). `_start` is in arch/arm/lib/vectors.S
  (.vectors, first in u-boot.lds), start.o comes right after it.

Section 2.3 (linker script), 2026-12-21, on `build-qemu_arm` and `build-orangepi_pc`:
- `ldscript-sections.txt`  `size -A` of mem.o, serial_pl01x.o and u-boot, the three map lookups (do_mem_md 0x1bffc,
  dp_last_length 0x111b6c, dp_last_addr 0x11b78c), `-Ttext` of every build, md's entry from `make cmd/mem.i`, `nm` of
  the list `cmd` (115 entries of 28 bytes between 0x117bc0 and 0x118854). `.rel.dyn` is 0x23148 bytes = 17,961 entries.
- `ldscript-md-vars.txt`  qemu_arm, `-m 1G`, relocaddr 0x7f6c6000: `md` reads its own variables and its own list
  entry, in flash and in RAM. `.bss` and `.rel.dyn` both start at 0x11b240 (OVERLAY).
- `ldscript-wrong-text-base.txt`  qemu_arm with CONFIG_TEXT_BASE=0x10000 prints nothing at all.
- `ldscript-spl-overflow.txt`  orangepi_pc, SPL_FS_FAT=y and CC_OPTIMIZE_FOR_SPEED=y: `.sram` overflows by 2,552
  bytes. The limit is 0x5fa0 = 24,480 bytes. One of the two alone still fits (22,832 and 22,376 bytes).

Section 2.4 (exercises), 2026-12-21, each change tried in a scratch copy of the pinned tree, `u-boot/` stayed clean:
- `ex2-own-setting.txt`  BOARD_HELLO: the question `make` asks, the files compiled with the setting off and on, the boot
  log, the link error without `IS_ENABLED()`. With no input (a script), `make` waits at the question.
- `ex2-image-by-hand.txt`  `cp`/`tr`/`cat` give the same file as binman (`cmp`), and the boot without the padding.
- `ex2-64k.txt`  a 64 KiB array in `.bss` (+48 bytes) and in `.data` (+65,584), relocaddr 0x7f6b6000 in both.
- `ex2-early-static.txt`  `static int calls` in dram_init(): 33 on qemu_arm (0x20, first word of `.rel.dyn`), 24 on the
  Orange Pi PC (type 0x17 + 1, so relocate.S skips the entry and 0x7df88020 keeps 0x4a000060), `= 0` changes
  nothing, `__section(".data")` gives 1.
- `ex2-no-keep.txt`  u-boot.lds without KEEP: 317,616 bytes, no command left, stops at initf_dm().
