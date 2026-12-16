---
title: "The big picture: board_f, relocation, board_r"
description: Why U-Boot starts in two C phases with a copy of itself in between, and what each phase can rely on.
post: "3.1"
uboot_version: v2026.10
# Hidden until Part 1 and Part 2 are written; revise against them, then remove.
draft: true
sidebar:
  order: 1
---

From reset to the command prompt, U-Boot proper goes through the same sequence on every Arm board:
a few instructions in `start.S`, then [`_main`](uboot:arch/arm/lib/crt0_64.S#L67) in
`crt0_64.S`, which calls `board_init_f()`, moves U-Boot to a new address with
`relocate_code`, and branches to `board_init_r()`. `board_init_r()` ends in `main_loop()`
and never returns. The rest of Part 3 takes these steps one at a time. This post explains why the
sequence has this shape: why there are two C phases instead of one, and why U-Boot copies itself
in the middle.

The comment at the top of `crt0_64.S` lays the sequence out in seven steps
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L18-L65)), and
[`doc/develop/init.rst`](uboot:doc/develop/init.rst#L40-L93) lists what each function may and may
not use. Both are worth reading next to this post.

## What a C program needs, and what reset gives

C code expects three things before `main()`: a stack, global variables it can write, and a BSS
that starts out as zeros. On a PC the OS loader provides all three. U-Boot has nobody to do it, and
at reset it is short of each one.

It runs from wherever it was put. On the lab's `qemu_arm64`, that is flash at address 0, and
flash does not behave like RAM. At the U-Boot prompt you can check: a write to flash is ignored,
while the same write to DRAM sticks.

```
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
=> mw.l 0x100 0x12345678
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
=> mw.l 0x40000100 0x12345678
=> md.l 0x40000100 1
40000100: 12345678                             xV4.
```

Any global variable linked into the image lives in that flash, so a C store to it goes nowhere.
On real boards there is a second problem: DRAM does not work until a driver has set up the memory
controller ([post 1.1](/understanding-uboot/intro/what-is-uboot/) shows where that happens on the
Orange Pi PC). And until DRAM is up, nobody knows how much of it there is, so the address where
U-Boot will finally run cannot be fixed when it is linked.

U-Boot's answer is to split startup at the point where DRAM becomes usable. Everything up to it is
`board_init_f()`, written to live with the shortages. Everything after it is `board_init_r()`,
which gets an ordinary C environment. Between them, U-Boot copies itself to an address it has just
chosen. The names fit that split, and the comments in `board_f.c` still speak of "executing from Flash" in the early phase and of moving "from Flash to RAM" afterwards
([board_f.c](uboot:common/board_f.c#L1095), [board_f.c](uboot:common/board_f.c#L1132-L1137)).

On `qemu_arm64` the two phases look like this. The addresses come from the
[lab](/understanding-uboot/intro/lab-setup/) (`bdinfo` and the GDB session in post 1.2):

| | `board_init_f()` | `board_init_r()` |
|---|---|---|
| Code runs from | where it was loaded: flash at `0x0` | the relocated copy at `0x7f48f000` |
| Stack and `gd` | early memory, `0x401fddf0` | planned by `board_init_f`: `gd` `0x7e44ed80`, stack `0x7e32dff0` |
| Writable globals, BSS | not available | available, BSS cleared |
| `malloc()` | a small early pool, 8 KiB (`CONFIG_SYS_MALLOC_F_LEN`) | the full heap, 16 MiB plus 256 KiB for the environment |
| Driver model | only devices marked for use before relocation | every device, bound again from scratch |
| Init list | `initcall_run_f()`, about 70 entries in the source | `initcall_run_r()`, about 65 entries |

## board_init_f: getting by without RAM

Before `board_init_f()` runs, `_main` sets up the one thing it cannot do without: a stack, with
room carved out of it for the global data structure `gd` and the early `malloc()` pool
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L72-L98)). The memory has to work straight after reset:
on-chip SRAM, a locked cache, or whatever the board provides. On `qemu_arm64` RAM already works,
so the board simply puts the initial stack at `0x40200000`
(`CONFIG_CUSTOM_SYS_INIT_SP_ADDR`) and `gd` ends up just below it, at `0x401fddf0`.

`gd` is how the early phase gets around the missing globals. It is a single structure,
`struct global_data`, and on arm64 its address is kept in register `x18` ([`doc/develop/global_data.rst`](uboot:doc/develop/global_data.rst#L13-L20)). Anything
`board_init_f()` learns and needs to pass on, such as the RAM size, the baud rate, the device
tree address or the relocation address, goes into `gd`. Post 3.4 looks at it and at the early
`malloc()` in detail.

`board_init_f()` itself is short: it sets up `gd->flags` and calls
[`initcall_run_f()`](uboot:common/board_f.c#L917-L1071), which is an ordered list of calls and,
as its comment asks, nothing else. Each entry goes through the
[`INITCALL()`](uboot:include/initcall.h#L15-L22) macro, which prints the failing function's name
and hangs if it returns non-zero. The first part of the list brings up what is needed to see and
talk to the board: the device tree, a first driver model, timers, the environment, the serial
console, the banner. Then `dram_init()` finds out how much RAM there is.

The early driver model is deliberately small. [`initf_dm()`](uboot:common/board_f.c#L846-L879)
calls `dm_init_and_scan(true)`, and `true` means "pre-relocation only": only drivers and
device tree nodes marked for this phase are bound, because every device costs memory from the 8 KiB
pool. Part 4 explains the markers.

With the RAM size known, the second half of the list
([board_f.c](uboot:common/board_f.c#L999-L1044)) plans the top of RAM. Each `reserve_*` call takes
a slice off the top and moves a pointer down: page tables, the frame buffer, the U-Boot image
itself ([`reserve_uboot()`](uboot:common/board_f.c#L494-L522)), the `malloc()` heap, the board
info, the new `gd`, a copy of the device tree, and finally the stack. Nothing is copied yet; this
is arithmetic on addresses stored in `gd`. Post 3.5 walks through it.

## Relocation

The last steps of the list prepare the move.
[`setup_reloc()`](uboot:common/board_f.c#L743-L778) computes `gd->reloc_off`, the distance
between where the image was linked and where it will run, and copies `gd` into the slot planned
for it. On Arm, `board_init_f()` then returns to `_main`, which switches `sp` and `x18` to the
new stack and the new `gd` and calls `relocate_code`
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L100-L132)).

<figure class="figure"><svg viewBox="0 0 770 400" role="img" aria-label="qemu_arm64: what moves during relocation"><defs><marker id="ah1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="20" y="30" class="tb">Flash</text><rect x="20" y="40" width="210" height="100" rx="6" class="mem"/><rect x="30" y="50" width="190" height="44" rx="6" class="ub"/><text x="40" y="67" class="ts mono">0x00000000</text><text x="40" y="85" class="t">U-Boot as linked</text><text x="30" y="128" class="ts">writes do not stick</text><text x="400" y="30" class="tb">DRAM</text><text x="450" y="30" class="ts mono">0x40000000 – 0x7fffffff</text><rect x="400" y="40" width="350" height="350" rx="6" class="mem"/><rect x="410" y="50" width="330" height="28" rx="6" class="ub"/><text x="420" y="68" class="ts mono">0x7fde0000</text><text x="514" y="69" class="t">page tables</text><rect x="410" y="84" width="330" height="28" rx="6" class="ub"/><text x="420" y="102" class="ts mono">0x7f5e0000</text><text x="514" y="103" class="t">frame buffer</text><rect x="410" y="118" width="330" height="28" rx="6" class="ub"/><text x="420" y="136" class="ts mono">0x7f48f000</text><text x="514" y="137" class="tb">U-Boot code, data, BSS</text><rect x="410" y="152" width="330" height="28" rx="6" class="ub"/><text x="420" y="170" class="ts mono">0x7e44f000</text><text x="514" y="171" class="t">malloc heap</text><rect x="410" y="186" width="330" height="28" rx="6" class="ub"/><text x="420" y="204" class="ts mono">0x7e44ed80</text><text x="514" y="205" class="t">gd, bd</text><rect x="410" y="220" width="330" height="28" rx="6" class="ub"/><text x="420" y="238" class="ts mono">0x7e34ed80</text><text x="514" y="239" class="t">device tree copy</text><rect x="410" y="254" width="330" height="28" rx="6" class="ub"/><text x="420" y="272" class="ts mono">0x7e32dff0</text><text x="514" y="273" class="t">stack, grows down</text><text x="575" y="304" text-anchor="middle" class="ts">⋮</text><rect x="410" y="312" width="330" height="28" rx="6" class="os"/><text x="420" y="330" class="ts mono">0x40400000</text><text x="514" y="331" class="t">free for kernel, DTB, initramfs</text><rect x="410" y="350" width="330" height="28" rx="6" class="ub"/><text x="420" y="368" class="ts mono">0x401fddf0</text><text x="514" y="369" class="t">early stack and gd</text><path d="M410,364 L370,364 L370,200 L408,200" class="ln" marker-end="url(#ah1)"/><circle cx="370" cy="280" r="9" class="step"/><text x="370" y="284" text-anchor="middle" class="stept">1</text><path d="M220,72 C300,72 330,132 408,132" class="ln" marker-end="url(#ah1)"/><circle cx="300" cy="98" r="9" class="step"/><text x="300" y="102" text-anchor="middle" class="stept">2</text></svg><figcaption><ol><li>board_init_f copies gd to the place it planned for it (setup_reloc).</li><li>relocate_code copies the image and fixes the pointers in it.</li></ol>qemu_arm64, QEMU virt with 1 GiB, values read with GDB at relocate_code. Not to scale.</figcaption></figure>

[`relocate_code`](uboot:arch/arm/lib/relocate_64.S#L22-L96) does two things. It copies the image,
from `__image_copy_start` to `__image_copy_end`, to the new address. Then it walks the
`.rela.dyn` table and, for every `R_AARCH64_RELATIVE` entry, adds the offset to the pointer
stored at that place. That second step is what makes the copy usable. Code that refers to data
through PC-relative instructions works at any address, but pointers stored in memory, such as
function pointers in a driver's operations table or the address of a string in an initialised
array, hold link-time addresses. The linker records where each such pointer is, and
`relocate_code` uses that list to fix them. Post 3.6 covers the details.

`_main` sets the link register before the call so that `relocate_code` "returns" into the new
copy rather than the old one. The comment puts it as "we'll return 'here' but relocated"
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L101-L104)). From that instruction on, the CPU executes
the copy at the top of RAM.

### Why the top of RAM

If U-Boot is already in RAM, as it is on the Orange Pi PC where SPL loads it at `0x4a000000`, it
still moves (to `0x7df88000` on that board). The reason there is placement, not writability. The
addresses where U-Boot later loads a kernel, a device tree and an initramfs are fixed values in the
environment, near the bottom of RAM: `kernel_addr_r=0x40400000` on `qemu_arm64`,
`0x42000000` on the Orange Pi PC. Sitting at the top keeps U-Boot, its heap and its stack out of
the way of whatever it loads, whatever the board's RAM size
([`doc/develop/memory.rst`](uboot:doc/develop/memory.rst#L18-L24)). The top depends on the RAM
size, which is only known at run time, which is why the destination is computed rather than
linked.

This also answers why BSS is cleared only after the move. The image is linked with BSS laid
over the `.rela.dyn` table ([armv8 `u-boot.lds`](uboot:arch/arm/cpu/armv8/u-boot.lds#L145-L166)):
in the `qemu_arm64` build both start at `0x140628`. The table is only needed once, by
`relocate_code`, so its space can serve as BSS afterwards. Clearing BSS earlier would wipe the
table before it was used.

Relocation can be turned off. `CONFIG_SKIP_RELOCATE` is meant for systems with very little RAM
([Kconfig](uboot:Kconfig#L483-L487)); `reserve_uboot()` turns it into the flag
`GD_FLG_SKIP_RELOC`, and `_main` tests that flag and jumps over the copy
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L110-L112)).

## board_init_r: a normal C program

Back in `_main`, now in the relocated copy, three steps remain: `c_runtime_cpu_setup`, clearing
BSS, and a branch to `board_init_r(gd, relocaddr)`
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L134-L173)). It is a branch (`b`), not a call: there is
nothing to come back to.

[`board_init_r()`](uboot:common/board_r.c#L779-L810) starts by distrusting what came from the
early phase. Its first statement clears the flags that say the serial console and logging are
ready, because "the pre-relocation drivers may be using memory that has now gone away". The first
entry of its list, [`initr_reloc()`](uboot:common/board_r.c#L97-L103), sets `GD_FLG_RELOC`,
which code such as the console and serial drivers tests to know which phase it is in.
[`initr_dm()`](uboot:common/board_r.c#L255-L273) throws away the early driver model and binds
every device again, this time without the pre-relocation filter. On `qemu_arm64` the boot log
then reports `Core:  51 devices, 14 uclasses`.

From there [`initcall_run_r()`](uboot:common/board_r.c#L595-L777) is the same kind of flat list
as in the early phase, and longer on features: the full `malloc()` heap (the boot log line
`using memory 0x7e44f000-0x7f48f000 for malloc()`), storage, the environment, the console as a
device, the network. Its last entry is
[`run_main_loop()`](uboot:common/board_r.c#L570-L586), which calls `main_loop()` in an endless
loop: autoboot, then the command line. Posts 3.7 and 3.8 cover this half.

## The same names elsewhere

SPL uses the same two names, `board_init_f()` and `board_init_r()`, with the same rules about
what is available, but it does not copy its code
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L44-L49)). Its `board_init_f()` brings up DRAM; with
`CONFIG_SPL_STACK_R` it then moves only its stack and `gd` into DRAM before `board_init_r()`
loads the next stage ([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L141-L156)). Part 8 is about SPL.

On other architectures the order is the same but the hand-off differs. On Arm, `board_init_f()`
returns and `_main` calls `relocate_code`. On most other architectures the last entry of `initcall_run_f()` is
[`jump_to_copy()`](uboot:common/board_f.c#L787-L821), which calls the architecture's
`relocate_code()` and does not return; x86 and ARC go through an extra `board_init_f_r()` step
in between.
