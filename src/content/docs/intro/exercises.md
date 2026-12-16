---
draft: true
title: Exercises
description: Two tasks on qemu_arm64 that use what Part 1 taught, with answers.
post: "1.6"
uboot_version: v2026.10
sidebar:
  order: 6
---

Two tasks on `qemu_arm64`. Each one uses several posts of Part 1, so do them after post 1.5. Try
each task before opening its answer.

## A write that crashes

At the prompt, write to the address post 1.5 read from:

```
=> mw.l 0x5000000000 0
```

Before looking at the report in detail, predict how `esr` differs from the one in post 1.5 and
why. Then find the function and the source line that faulted, and the instruction, and check it
against the `Code:` line.

<details>
<summary>Answer</summary>

```
"Synchronous Abort" handler, esr 0x96000045, far 0x5000000000
elr: 000000000002089c lr : 0000000000020854 (reloc)
...
Code: 17fffff8 d1000400 710012df 54000081 (b9000034) 
```

`0x96000045` is `0x96000005` with bit 6 set: the "write, not read" bit, since `mw` stores. The
exception class and the fault status (translation fault, level 1) are the same.

```
$ gdb-multiarch -q -batch -ex 'info line *0x2089c' -ex 'x/i 0x2089c' build-qemu_arm64/u-boot
Line 170 of "../cmd/mem.c" starts at address 0x2089c <do_mem_mw+176> and ends at 0x208a0 <do_mem_mw+180>.
   0x2089c <do_mem_mw+176>:	str	w20, [x1]
```

The store is in [`do_mem_mw()`](uboot:cmd/mem.c#L168-L170), the command itself, and `b9000034` in
the `Code:` line is that `str`. `x1` in the report holds `0x5000000000`.

</details>

## Where a log line comes from

Find the function that prints `DRAM:` in the boot log. Stop
there in GDB and answer: which function calls it, and has U-Boot relocated yet? Answer the second
question in two ways: from the address GDB stops at, and from `gd->flags`.

<details>
<summary>Answer</summary>

`git grep -n '"DRAM:' common/` finds `puts("DRAM:  ");` in
[`announce_dram_init()`](uboot:common/board_f.c#L184-L188).

```
+break announce_dram_init
Breakpoint 1 at 0x31360: file ../common/board_f.c, line 186.
+continue

Breakpoint 1, announce_dram_init () at ../common/board_f.c:186
186		puts("DRAM:  ");
+bt
#0  announce_dram_init () at ../common/board_f.c:186
#1  initcall_run_f () at ../common/board_f.c:985
#2  board_init_f (boot_flags=<optimized out>) at ../common/board_f.c:1081
#3  0x00000000000032e0 in _main () at ../arch/arm/lib/crt0_64.S:98
+p/x $pc
$1 = 0x31360
+p/x ((gd_t *)$x18)->flags & 1
$2 = 0x0
```

It is one of the init calls that `board_init_f()` runs, inlined into it like `initf_dm()` in post
1.6. U-Boot has not relocated: `pc` is a link address in flash, the breakpoint was hit without
loading the symbols at an offset, and `GD_FLG_RELOC` (bit 0) is clear.

</details>

Part 2 explains how the build decides what goes into this binary, starting with Kconfig.
