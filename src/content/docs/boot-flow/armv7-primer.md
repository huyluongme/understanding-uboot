---
draft: true
title: Just enough ARMv8 to read U-Boot
description: The AArch64 registers, exception levels, instructions and system registers that U-Boot's start-up code uses, tried on qemu_arm64.
post: "3.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

[Post 1.3](/understanding-uboot/intro/first-boot/) read two words of flash at `0x100` and said they
were U-Boot's own instructions:

```
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
```

A disassembler turns them back into instructions. The cross toolchain from
[post 1.2](/understanding-uboot/intro/lab-setup/) has one, `objdump`. Run it on the ELF of the
`qemu_arm64` build, from the `u-boot/` directory:

```
$ aarch64-linux-gnu-objdump -d --start-address=0xf8 --stop-address=0x114 build-qemu_arm64/u-boot
...
00000000000000f8 <apply_core_errata>:
  f8:	aa1e03fd 	mov	x29, x30
  fc:	d5380000 	mrs	x0, midr_el1
 100:	d344fc00 	lsr	x0, x0, #4
 104:	92402c00 	and	x0, x0, #0xfff
 108:	f1340c1f 	cmp	x0, #0xd03
 10c:	54000100 	b.eq	12c <apply_a53_core_errata>  // b.none
 110:	d5380000 	mrs	x0, midr_el1
```

Each line has an address, the instruction's encoding and the instruction. Every instruction is
exactly four bytes, which is why `md.l` showed one per word: `lsr x0, x0, #4` and
`and x0, x0, #0xfff`. They come from
[`apply_core_errata`](uboot:arch/arm/cpu/armv8/start.S#L212-L224) in `start.S`, where U-Boot asks
the CPU which core it is so that it can work around known bugs (errata) in Cortex-A53 and A57
cores.

These seven lines already use most of what this post covers: general-purpose registers (`x0`,
`x29`, `x30`), a read of a system register (`mrs`), arithmetic, a compare and a conditional
branch. Part 3 reads U-Boot's start-up code line by line: the parts that run before any C,
[`start.S`](uboot:arch/arm/cpu/armv8/start.S), [`crt0_64.S`](uboot:arch/arm/lib/crt0_64.S) and
[`relocate_64.S`](uboot:arch/arm/lib/relocate_64.S). This post gives you what you need to read
them: what the registers are for, what an exception level is and which one U-Boot runs at in the
lab, how the instructions in those files read, and what system registers are.

A note on names. ARMv8-A is the architecture. AArch64 is its 64-bit execution state, and A64 the
instruction set used in that state. An ARMv8 CPU can also run 32-bit code (AArch32). The Orange Pi
PC from the lab is an older 32-bit ARMv7 design, with different register names and different
instructions. Its start-up code is in `arch/arm/cpu/armv7/`.
Everything below is AArch64, on `qemu_arm64`.

## Registers

AArch64 has 31 general-purpose registers, `x0` to `x30`, each 64 bits wide. The same registers can
be used as 32-bit `w0` to `w30`, which are their lower halves. Writing a `w` register clears the
upper 32 bits. Two more names share the encoding of register 31, and the instruction decides
which one it means: `sp`, the stack pointer, and `xzr` (or `wzr`), which reads as zero and
discards whatever is written to it. The program counter `pc` is not a general-purpose register:
branches change it, and code reads it only indirectly, through instructions such as `adr` that
compute an address relative to it.

To the hardware, `x0` to `x29` are interchangeable, and `x30` is special only because `bl` writes
the return address into it and `ret` returns to it. Their roles come from a convention, the
[Procedure Call Standard for AArch64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
(AAPCS64). GCC follows it, and assembly code has to follow it wherever it calls C or is called
from C:

| Register | Role |
|---|---|
| `x0`–`x7` | Arguments, in order. `x0` also carries the return value |
| `x8` | Address where a function should write a large return value |
| `x9`–`x15` | Temporaries. A called function may overwrite them |
| `x16`, `x17` | Temporaries the linker may use in code it inserts between a call and its target |
| `x18` | The platform register, for the platform's own use |
| `x19`–`x28` | Callee-saved: a function that uses them restores them before it returns |
| `x29` | Frame pointer (`fp`) |
| `x30` | Link register (`lr`): the return address of the last call |

`_main` follows the convention when it calls C
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L83-L98)):

```
	ldr	x0, =(SYS_INIT_SP_ADDR)
	bic	sp, x0, #0xf	/* 16-byte alignment for ABI compliance */
	mov	x0, sp
	bl	board_init_f_alloc_reserve
	mov	sp, x0
	/* set up gd here, outside any C code */
	mov	x18, x0
	bl	board_init_f_init_reserve
	...
	mov	x0, #0
	bl	board_init_f
```

[`board_init_f_alloc_reserve(top)`](uboot:common/init/board_init.c#L81-L93) receives the initial
stack address in `x0` and returns, also in `x0`, a lower address. The space between the two now
holds `gd` and the early `malloc()` pool. The returned address becomes the stack pointer. Then
`board_init_f(0)` gets its one argument in `x0`. Post 3.4 looks at what is set aside and why.

### x18 holds gd

The platform register is the one U-Boot takes for itself. Post 1.2 printed `$x18` in GDB to find
`gd`, the global data structure. Here is why that works. All of U-Boot's C code for arm64 is
compiled with `-ffixed-x18` ([arch/arm/config.mk](uboot:arch/arm/config.mk#L6-L10)), which tells
GCC never to use `x18` for anything of its own, and `gd` is declared as a variable that lives in
that register ([global_data.h](uboot:arch/arm/include/asm/global_data.h#L135-L136)):

```c
#define DECLARE_GLOBAL_DATA_PTR		register gd_t *gd asm ("x18")
```

So `gd` itself costs no memory and no load, and every `gd->field` in C becomes an access at an
offset from `x18`. The first lines of `board_init_f()`
([board_f.c](uboot:common/board_f.c#L1073-L1079))

```c
	gd->flags = boot_flags;
	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
	gd->boardf = &boardf;
```

compile to this (from `objdump`, trimmed):

```
   31184:	9264f800 	and	x0, x0, #0xfffffffff7ffffff
   ...
   31198:	f9002240 	str	x0, [x18, #64]
   3119c:	9100c3e0 	add	x0, sp, #0x30
   311a0:	f9001640 	str	x0, [x18, #40]
```

`boot_flags` arrives in `x0`. The compiler has merged the two assignments into one `and` that
clears bit 27 (`GD_FLG_HAVE_CONSOLE` is `0x8000000`) and one store to `x18 + 64`, the offset of
`flags` in `struct global_data`. The next store puts the address of the local `boardf`, which is
on the stack, at `x18 + 40`. None of this would work if `x18` did not already point at `gd`. That
is why `_main` sets it with `mov x18, x0` "outside any C code", before the first C function runs.

When U-Boot is built with Clang or with LTO, `gd` is instead an inline function that reads `x18`
with one instruction ([global_data.h](uboot:arch/arm/include/asm/global_data.h#L115-L131)). The
register is the same. Other architectures use other registers, listed in
[`doc/develop/global_data.rst`](uboot:doc/develop/global_data.rst#L13-L37).

## Reading the instructions

The start-up files end in `.S` with a capital S, which means they go through the C preprocessor
before the assembler. That is why they can `#include` headers, test `#if defined(CONFIG_...)`, and
use C-style comments. Three macros from
[`include/linux/linkage.h`](uboot:include/linux/linkage.h#L53-L70) mark functions: `ENTRY(name)`
starts a global function, `ENDPROC(name)` ends one, and `WEAK(name)` starts a function that a board
or SoC can replace by defining its own with the same name. `apply_core_errata`, `lowlevel_init`
and `save_boot_params` in `start.S` are weak for that reason. Assembler macros (`.macro`), such as
`switch_el`, come from [`asm/macro.h`](uboot:arch/arm/include/asm/macro.h).

Because of the `#if` blocks, the source holds more than any one build runs. `lowlevel_init`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L301-L358)) is 58 lines of source. `qemu_arm64` sets
neither `CONFIG_GICV2`/`CONFIG_GICV3` nor `CONFIG_ARMV8_MULTIENTRY`, so in its binary the function
is three instructions:

```
0000000000000134 <lowlevel_init>:
 134:	aa1e03fd 	mov	x29, x30
 138:	aa1d03fe 	mov	x30, x29
 13c:	d65f03c0 	ret
```

When it is hard to tell from the source and the configuration what runs, disassemble your own
build. Expect the disassembler to spell some instructions differently from the source, because
A64 has aliases: `mov x29, lr` in the source prints as `mov x29, x30` (`lr` is just a name for
`x30`, [macro.h](uboot:arch/arm/include/asm/macro.h#L65)), `bic sp, x0, #0xf` prints as
`and sp, x0, #0xfffffffffffffff0`, and `b.lo` prints as `b.cc` with its other names in a comment.

### Syntax

An instruction is a name followed by operands, destination first:
`subs x9, x0, x1` computes `x0 - x1` into `x9`. A `#` marks a constant, square brackets mark a
memory address, and `//` starts a comment in GNU assembler syntax for AArch64 (the `/* */`
comments in U-Boot's files are removed by the preprocessor). A label is a name followed by a
colon. Numeric labels such as `1:` can be reused, and a reference to one says which way to look:
`1f` is the next `1:` forward, `0b` the nearest `0:` backward. `switch_el x1, 3f, 2f, 1f`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L120-L138)) branches to one of the three labels just
below it.

### The instructions in the start-up files

These cover almost every line of `start.S`, `crt0_64.S` and `relocate_64.S`:

| Example from the tree | What it does |
|---|---|
| [`mov x0, #0`](uboot:arch/arm/lib/crt0_64.S#L97) | `mov` copies a register or a constant |
| [`add lr, lr, x9`](uboot:arch/arm/lib/crt0_64.S#L130) | `add` and `sub` add and subtract |
| [`subs x9, x0, x1`](uboot:arch/arm/cpu/armv8/start.S#L86) | `subs` and `ands` do the same as `sub` and `and`, and also set the condition flags |
| [`cmp x2, x3`](uboot:arch/arm/cpu/armv8/start.S#L102) | `cmp` and `tst` are `subs` and `ands` that keep only the flags |
| [`orr x0, x0, #0xf`](uboot:arch/arm/cpu/armv8/start.S#L123) | `and`, `orr` and `bic` are bitwise AND, OR and AND NOT |
| [`lsr \xreg, \xreg, #4`](uboot:arch/arm/include/asm/macro.h#L101) | `lsr` shifts right |
| [`ldr x0, [x18, #GD_FLAGS]`](uboot:arch/arm/lib/crt0_64.S#L111) | `ldr` and `str` load and store one register |
| [`ldp x10, x11, [x1], #16`](uboot:arch/arm/lib/relocate_64.S#L51) | `ldp` and `stp` load and store two registers, 16 bytes |
| [`b relocate_code`](uboot:arch/arm/lib/crt0_64.S#L132) | `b` branches |
| [`bl board_init_f`](uboot:arch/arm/lib/crt0_64.S#L98) | `bl` branches and puts the return address in `x30` |
| [`ret`](uboot:arch/arm/lib/relocate_64.S#L95) | `ret` branches to the address in `x30` |
| [`br x0`](uboot:arch/arm/cpu/armv8/start.S#L204) | `br` branches to the address in a register |
| [`b.lo pie_fix_loop`](uboot:arch/arm/cpu/armv8/start.S#L103) | `b.eq`, `b.ne`, `b.lo`, `b.gt`, `b.lt` branch if the flags say equal, not equal, lower (unsigned), greater or less (signed) |
| [`cbz x0, slave_cpu`](uboot:arch/arm/cpu/armv8/start.S#L203) | `cbz` and `cbnz` branch if a register is zero, non-zero |
| [`tbnz x0, 11, ...`](uboot:arch/arm/lib/crt0_64.S#L112) | `tbz` and `tbnz` branch if one bit of a register is 0, 1 |
| [`adr x0, _start`](uboot:arch/arm/cpu/armv8/start.S#L84) | `adr` and `adrp` compute an address relative to `pc` (next section) |
| [`mrs x0, scr_el3`](uboot:arch/arm/cpu/armv8/start.S#L122) | `mrs` and `msr` read and write a system register ([below](#system-registers)) |
| [`isb`](uboot:arch/arm/cpu/armv8/start.S#L147) | `isb` makes later instructions see earlier system register writes |
| [`wfi`](uboot:arch/arm/cpu/armv8/start.S#L75) | `wfi` and `wfe` wait, in low power, for an interrupt or an event |

The flags are four bits in the CPU's state: N (negative), Z (zero), C (carry) and V (overflow).
`cmp` sets them and `b.<cond>` reads them. `cbz` and `tbnz` test a register directly and leave the
flags alone.

Memory operands come in three forms. `[x18, #64]` is the address `x18 + 64`, and `x18` does not
change. `[x0], #8` uses `x0`, then adds 8 to it, which is how the loop that clears BSS (the section for global variables that start
at zero) walks through memory
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L165-L168)):

```
clear_loop:
	str	xzr, [x0], #8
	cmp	x0, x1
	b.lo	clear_loop
```

Store zero at `x0`, advance by 8, repeat while `x0` is below `x1`. The third form, `[sp, #-32]!`,
first subtracts 32 from `sp` and then uses it: that is how a stack frame is made, below.

Two lines from `_main` show how assembly reaches fields of a C structure
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L110-L112)):

```
	/* Skip relocation in case gd->gd_flags & GD_FLG_SKIP_RELOC */
	ldr	x0, [x18, #GD_FLAGS]		/* x0 <- gd->flags */
	tbnz	x0, 11, relocation_return	/* GD_FLG_SKIP_RELOC is bit 11 */
```

`GD_FLAGS` is not written by hand. The build compiles
[`lib/asm-offsets.c`](uboot:lib/asm-offsets.c#L33), which states `offsetof(struct global_data,
flags)`, and turns the result into a header that assembly can include,
`include/generated/generic-asm-offsets.h` in the build directory:

```
#define GD_FLAGS 64 /* offsetof(struct global_data, flags) */
```

It is the same 64 that the compiler used for `gd->flags` in `board_init_f()` above.

### Where code runs, and where it was linked

Part 3 leans on this more than on anything else in this post. An address can get into a register
in three ways, and they do not give the same answer when U-Boot runs somewhere other than the
address it was linked for.

`adr x0, label` adds the distance to `label` to `pc`, so it gives the label's address where the
code is running now. It reaches 1 MiB either way. `adrp` and `add` together do the same over
±4 GiB: `adrp x2, label` gives the 4 KiB page that holds `label`, relative to the page `pc` is in,
and `add x2, x2, #:lo12:label` adds the lower 12 bits of the address. Those 12 bits are fixed when
the image is linked, so this pair is only right if U-Boot runs at the same offset inside a 4 KiB
page as it was linked at. That is why `start.S` checks first that it was loaded at a 4 KiB-aligned
address, and stops in a `wfi` loop if it was not
([start.S](uboot:arch/arm/cpu/armv8/start.S#L61-L77)).

`ldr x1, label` is different: it loads the value stored at `label`, and that value is whatever the
linker wrote there. `ldr x0, =value` is a shorthand for the same thing: the assembler stores
`value` in a literal pool after the function and loads it from there. The first instruction of
`_main`, `ldr x0, =(SYS_INIT_SP_ADDR)`, looks like this in the binary:

```
00000000000032b8 <_main>:
    32b8:	58000480 	ldr	x0, 3348 <clear_loop+0x18>
    ...
    3348:	40200000 	.word	0x40200000
    334c:	00000000 	.word	0x00000000
```

The 64-bit word at `0x3348` holds `0x40200000`, the initial stack address
(`CONFIG_CUSTOM_SYS_INIT_SP_ADDR`) from post 1.2.

`pie_fixup` in `start.S` puts the two kinds side by side
([start.S](uboot:arch/arm/cpu/armv8/start.S#L83-L87)):

```
pie_fixup:
	adr	x0, _start		/* x0 <- Runtime value of _start */
	ldr	x1, _TEXT_BASE		/* x1 <- Linked value of _start */
	subs	x9, x0, x1		/* x9 <- Run-vs-link offset */
	beq	pie_fixup_done
```

`_TEXT_BASE` is a 64-bit word near the start of the image that holds `CONFIG_TEXT_BASE`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L36-L38)). `x9` ends up as the difference between
where U-Boot runs and where it was linked, and when that is zero there is nothing to fix. On
`qemu_arm64` both are 0, as GDB shows below. Relocation, post 3.6, is built on exactly this
difference.

## Calls and the stack

`bl` puts the address of the next instruction in `x30` and branches. `ret` branches to `x30`.
There is only one `x30`, so a function that calls another must save its own return address first.
Once there is a stack, the usual way is a pair store at the start and a pair load at the end, as in
[`relocate_code`](uboot:arch/arm/lib/relocate_64.S#L22-L96):

```
	stp	x29, x30, [sp, #-32]!	/* create a stack frame */
	mov	x29, sp
	...
	ldp	x29, x30, [sp],#32
	ret
```

C functions compiled by GCC do the same. `board_init_f()` starts with
`stp x29, x30, [sp, #-80]!`. The stack grows down, and `sp` must stay a multiple of 16 whenever it
is used to access memory: the AAPCS64 requires it, and the CPU can be set to fault otherwise. That
is the reason for `bic sp, x0, #0xf` in `_main`.

Before `_main` sets `sp`, there is no stack at all. The helper functions in `start.S` keep the
return address in `x29` instead: `mov x29, lr` on entry, `mov lr, x29` before `ret`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L212-L224)). It works because they call nothing that
uses `x29` in turn.

GDB shows all of this. Start QEMU with `-s -S` and attach GDB as in
[post 1.2](/understanding-uboot/intro/lab-setup/#gdb-on-qemu). Lines starting with `+` are the
commands. Stop at `apply_core_errata`, step over the `mov`, and look at `x29` and `x30`:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+break apply_core_errata
Breakpoint 1 at 0xf8: file ../arch/arm/cpu/armv8/start.S, line 214.
+continue

Breakpoint 1, apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+stepi
218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x29
$1 = 0xec
+p/x $x30
$2 = 0xec
```

`0xec` is the instruction after `bl apply_core_errata` at `0xe8`. Line 218 is a macro, so GDB
shows the macro's name for all the instructions it expands to. Now continue to the first C
function:

```
+break board_init_f
Breakpoint 2 at 0x31180: file ../common/board_f.c, line 1078.
+continue

Breakpoint 2, board_init_f (boot_flags=0) at ../common/board_f.c:1078
1078		gd->flags &= ~GD_FLG_HAVE_CONSOLE;
+info registers x0 x18 x29 x30 sp
x0             0x0                 0
x18            0x401fddf0          1075830256
x29            0xf0                240
x30            0x32e0              13024
sp             0x401fddf0          0x401fddf0
+x/i $x30 - 4
   0x32dc <_main+36>:	bl	0x31180 <board_init_f>
```

`x0` is the argument, 0. `x18` and `sp` are the same address: `board_init_f_alloc_reserve()`
returned the start of the area it set aside, `gd` begins there, and the stack grows down from the
same address. `x30` points just after the `bl` in `_main`, and that is how GDB found the caller frame
`_main () at crt0_64.S:98` in post 1.2's backtrace. `x29` is not a frame pointer yet: `0xf0` is
left over from `lowlevel_init`, which kept its return address there. That is one reason why
backtraces in the earliest code cannot be trusted. Post 1.5 has more.

Post 1.2 also explained why `_main` ends with `b board_init_r` and not `bl`: it never expects to
come back, so it does not need a return address.

## Exception levels

AArch64 code always runs at one of four exception levels, EL0 to EL3. The higher the number, the
more privilege: EL0 is for applications, EL1 for an OS kernel, EL2 for a hypervisor and EL3 for the
secure monitor, the firmware that sits above everything else and switches between the secure and
non-secure worlds. TF-A's BL31, from [post 1.1](/understanding-uboot/intro/what-is-uboot/), runs there.
Each level has its own stack pointer and its own copy of the most important control registers. A
CPU comes out of reset at the highest level it implements. Code moves to a lower level with the
`eret` instruction, and the only way back up is an exception: an interrupt, a fault, or a
deliberate call to the level above (`svc`, `hvc`, `smc`).

<figure class="figure"><svg viewBox="0 0 700 272" role="img" aria-label="AArch64 exception levels and where U-Boot runs"><defs><marker id="ah5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><path d="M24,254 L24,14" class="ln" marker-end="url(#ah5)"/><path d="M56,14 L56,254" class="ln" marker-end="url(#ah5)"/><text x="14" y="134" transform="rotate(-90 14 134)" text-anchor="middle" class="ts">exception</text><text x="70" y="134" transform="rotate(90 70 134)" text-anchor="middle" class="ts mono">eret</text><rect x="84" y="10" width="604" height="56" rx="6" class="mem"/><text x="100" y="43" class="tb">EL3</text><text x="146" y="43" class="t">secure monitor (TF-A BL31)</text><rect x="400" y="16" width="280" height="44" rx="6" class="ub"/><text x="412" y="35" class="t">U-Boot as the first firmware</text><text x="412" y="52" class="ts mono">QEMU: -machine virt,secure=on</text><rect x="84" y="74" width="604" height="56" rx="6" class="mem"/><text x="100" y="107" class="tb">EL2</text><text x="146" y="107" class="t">hypervisor</text><rect x="400" y="80" width="280" height="44" rx="6" class="ub"/><text x="412" y="99" class="t">U-Boot after TF-A (BL33)</text><text x="412" y="116" class="ts mono">QEMU: -machine virt,virtualization=on</text><rect x="84" y="138" width="604" height="56" rx="6" class="mem"/><text x="100" y="171" class="tb">EL1</text><text x="146" y="171" class="t">OS kernel</text><rect x="400" y="144" width="280" height="44" rx="6" class="ub"/><text x="412" y="163" class="t">U-Boot in this handbook's lab</text><text x="412" y="180" class="ts mono">QEMU: -machine virt</text><rect x="84" y="202" width="604" height="56" rx="6" class="mem"/><text x="100" y="235" class="tb">EL0</text><text x="146" y="235" class="t">applications</text></svg><figcaption>A higher EL has more privilege. Code moves up only by taking an exception and comes back down with <code>eret</code>. The blue boxes are where U-Boot starts, depending on what ran before it. The QEMU options give each case in the lab.</figcaption></figure>

U-Boot does not need any particular level. Its arm64 notes say it "can run at any exception level
it is entered in", and recommend EL3 when U-Boot does the job of the first firmware (setting up
hardware, CPU errata, starting the other cores) and EL2 when it is mainly a boot loader, which is
the case when TF-A runs first ([`doc/arch/arm64.rst`](uboot:doc/arch/arm64.rst#L16-L22)). It
starts at whatever level the previous stage leaves it in.

In the lab, that is up to QEMU. GDB's `cpsr` register shows the CPU's current state (PSTATE, the
processor state. The name `cpsr`, Current Program Status Register, comes from 32-bit Arm), and GDB decodes the level from it. Restart QEMU and GDB, and look at
the first instruction:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+info registers pc cpsr
pc             0x0                 0x0 <_start>
cpsr           0x400003c5          [ SP EL=1 F I A D BTYPE=0 Z ]
```

EL1. The `virt` machine emulates neither EL2 nor EL3 unless asked to. The same `u-boot.bin` with
other machine options:

| QEMU `-machine` | `cpsr` at `_start` | U-Boot starts at |
|---|---|---|
| `virt` | `0x400003c5` | EL1 |
| `virt,virtualization=on` | `0x400003c9` | EL2 |
| `virt,secure=on` | `0x400003cd` | EL3 |

All three boot to the prompt. The lab stays with plain `virt`, which means that the EL3 and EL2
paths in the code below are there for real boards and do not run in the lab. In the rest of the
`cpsr` line, `Z` is the zero flag, `SP` means the CPU uses the stack pointer of the current level
(what `msr SPSel, #1` in [`start.S`](uboot:arch/arm/cpu/armv8/start.S#L206-L208) makes sure of),
and `F I A D` are interrupt masks, covered below.

Code finds out its level from the system register `CurrentEL`, which holds it in bits [3:2]: `0x4`
for EL1, `0x8` for EL2, `0xc` for EL3. The `switch_el` macro reads it and branches
([macro.h](uboot:arch/arm/include/asm/macro.h#L70-L76)):

```
.macro	switch_el, xreg, el3_label, el2_label, el1_label
	mrs	\xreg, CurrentEL
	cmp	\xreg, #0x8
	b.gt	\el3_label
	b.eq	\el2_label
	b.lt	\el1_label
.endm
```

Stopped just after the `mrs` in each of the three runs above, `x1` holds `0x4`, `0x8` and `0xc`.
C code calls [`current_el()`](uboot:arch/arm/include/asm/system.h#L166-L172), the same `mrs` in
inline assembly.

The code needs to know because control registers come per level: to set one up, it has to write
the copy that belongs to the level it is at. The first `switch_el` in `start.S`
([lines 120-138](uboot:arch/arm/cpu/armv8/start.S#L120-L138)) sets the vector table address and
enables floating point either in the EL3, the EL2 or the EL1 registers. The level matters again at
the very end. Before jumping to a 64-bit Linux kernel, `boot_jump_linux()` calls
`armv8_switch_to_el2()` ([bootm.c](uboot:arch/arm/lib/bootm.c#L257-L296)), which drops from EL3 to
EL2 with `eret` and otherwise branches straight to the kernel
([transition.S](uboot:arch/arm/cpu/armv8/transition.S#L19-L40)). In the lab the kernel would start
at EL1. Part 7 comes back to this.

## System registers

Everything that controls the CPU itself, such as the MMU, the caches, where the exception handlers
are and which features are enabled, lives in system registers. They are not general-purpose
registers: no arithmetic, no loads or stores. The only access is `mrs xN, <reg>` to read one into
a general-purpose register and `msr <reg>, xN` to write one. The suffix of the name is the lowest
level that can access the register: `VBAR_EL2` exists for EL2 and is out of reach from EL1. A few
registers describe the current state and have no suffix, such as `CurrentEL` and `DAIF`.

The ones in the start-up code:

| Register | What it holds | Used in |
|---|---|---|
| `CurrentEL` | The current exception level, in bits [3:2] | [`switch_el`](uboot:arch/arm/include/asm/macro.h#L70-L76) |
| `MIDR_EL1` | Main ID Register: which CPU this is, maker, part number, revision | [`apply_core_errata`](uboot:arch/arm/cpu/armv8/start.S#L212-L224) |
| `MPIDR_EL1` | Multiprocessor Affinity Register: which core this is, in a multi-core CPU | [`branch_if_master`](uboot:arch/arm/include/asm/macro.h#L131-L144) |
| `VBAR_EL1/2/3` | Vector Base Address Register: address of the exception vector table | [start.S](uboot:arch/arm/cpu/armv8/start.S#L120-L138), [`c_runtime_cpu_setup`](uboot:arch/arm/cpu/armv8/start.S#L371-L385) |
| `SCR_EL3` | Secure Configuration Register, EL3's controls: whether the lower levels are secure, where interrupts go | [start.S](uboot:arch/arm/cpu/armv8/start.S#L122-L124) |
| `HCR_EL2` | Hypervisor Configuration Register, EL2's controls over EL1 and EL0 | [start.S](uboot:arch/arm/cpu/armv8/start.S#L127-L130) |
| `CPTR_EL3`, `CPTR_EL2`, `CPACR_EL1` | Architectural Feature Trap and Access Control Registers: whether floating point and SIMD (single instruction, multiple data) instructions trap | [start.S](uboot:arch/arm/cpu/armv8/start.S#L125-L137) |
| `CNTFRQ_EL0` | Counter-timer Frequency register: frequency of the system timer | [start.S](uboot:arch/arm/cpu/armv8/start.S#L141-L145) |
| `DAIF` | Interrupt masks: the D, A, I and F bits mask debug exceptions, SError (system error), IRQ (interrupt request) and FIQ (fast interrupt request) | [start.S](uboot:arch/arm/cpu/armv8/start.S#L139) |
| `SCTLR_EL1/2/3` | System Control Register: MMU, data cache and instruction cache on or off | [relocate_64.S](uboot:arch/arm/lib/relocate_64.S#L80-L88) |

A register that is specific to one CPU model and that the assembler has no name for is written by
its encoding, with the name in a comment: `S3_1_c15_c2_1 /* cpuectlr_el1 */`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L154-L162)).

QEMU lets GDB read many system registers by name. In a new session, stopped at
`apply_core_errata` again, after everything above it in `start.S` has run:

```
+break apply_core_errata
Breakpoint 1 at 0xf8: file ../arch/arm/cpu/armv8/start.S, line 214.
+continue

Breakpoint 1, apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+info registers x1 x9 VBAR_EL1 CPACR_EL1
x1             0x4                 4
x9             0x0                 0
VBAR_EL1       0x2800              10240
CPACR_EL1      0x300000            3145728
```

`x1` still holds `CurrentEL` from `switch_el`: EL1. `x9` is the run-versus-link offset from
`pie_fixup`: 0. Because the CPU is at EL1, `start.S` took the `1:` branch, which wrote `VBAR_EL1`
and `CPACR_EL1`. `0x300000` is `3 << 20`, the value that stops floating point instructions from
trapping. `0x2800` is the address of `vectors`, U-Boot's exception vector table.

`MIDR_EL1` is not in QEMU's list, so read it the way the code does, one instruction at a time:

```
+stepi 2
0x0000000000000100	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$1 = 0x411fd070
+stepi
0x0000000000000104	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$2 = 0x411fd07
+stepi
0x0000000000000108	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$3 = 0xd07
```

`0x411fd070` is the whole register: `0x41` in the top byte is Arm, and bits [15:4] are the part
number. `lsr` by 4 and `and` with `0xfff` cut out those bits, `0xd07`, which
[`macro.h`](uboot:arch/arm/include/asm/macro.h#L96-L105) names "Cortex-A57 MPCore processor".
These are the two instructions post 1.3 found at `0x100`. The compare with `0xd03` (Cortex-A53)
fails, the one with `0xd07` matches, and the branch goes to `apply_a57_core_errata`, which on this
build is a single branch back, because no `CONFIG_ARM_ERRATA_*` option is set.

Three of these registers come back in Part 3.

**`VBAR`** holds the address of the exception vector table. When the CPU takes an exception, it
jumps to an entry in that table: there is one entry for each kind of exception (synchronous, such
as a fault or an undefined instruction, IRQ, FIQ, SError) and for where it came from
([exceptions.S](uboot:arch/arm/cpu/armv8/exceptions.S#L13-L37)). U-Boot's handlers print the
registers and then panic, which on this build resets the board. That is the "Synchronous Abort"
report you get when U-Boot crashes ([`do_sync()`](uboot:arch/arm/lib/interrupts_64.c#L195-L206)),
and post 1.5 reads one. After relocation the table has moved, and `c_runtime_cpu_setup` points
`VBAR` at the copy. Stopped at `main_loop()`, `VBAR_EL1` is `0x7f491800`: `0x2800` plus the
`reloc off` of `0x7f48f000` from post 1.2.

**`DAIF`** holds four mask bits: debug exceptions, SError (a kind of asynchronous error), IRQ and
FIQ. All four are set at reset, which is the `F I A D` in GDB's `cpsr` line. `msr daifclr, #0x4`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L139)) clears the SError mask, and at `main_loop()` the
line reads `[ SP EL=1 F I D BTYPE=0 C Z ]`: `A` is gone, while IRQ and FIQ are still masked.

**`SCTLR`** switches the MMU (bit 0), the data cache (bit 2) and the instruction cache (bit 12).
The comment in `start.S` says the CPU starts with all three off
([start.S](uboot:arch/arm/cpu/armv8/start.S#L116-L119)), and `relocate_code` tests bits 2 and 12
before it flushes caches ([relocate_64.S](uboot:arch/arm/lib/relocate_64.S#L87-L88)). In GDB,
`p/x $SCTLR_EL1 & 0x1005` is `0x0` at `_start` and still `0x0` at `relocate_code`. At `main_loop`
it is `0x1005`. Somewhere after relocation U-Boot turns on the MMU and both caches, and
post 3.9 shows where and how.

The `isb` that follows several `msr` writes in `start.S` is there because a write to a system
register does not necessarily affect the instructions right after it, which the CPU may already
have fetched. `isb` makes it fetch them again, after the write has taken effect.

## What this post leaves out

The MMU and caches are post 3.9. Floating point and SIMD registers play no part: U-Boot's C code is
compiled with `-mgeneral-regs-only` ([arch/arm/config.mk](uboot:arch/arm/config.mk#L28-L30)), so
the compiler never uses them. Exception handling beyond the vector table, and 32-bit Arm, come up
where they are needed. For the architecture itself, the reference is the
[Arm Architecture Reference Manual](https://developer.arm.com/documentation/ddi0487/latest), which
runs to thousands of pages. Arm's shorter "Learn the architecture" guides on the
[A64 instruction set](https://developer.arm.com/documentation/102374/latest) and the
[exception model](https://developer.arm.com/documentation/102412/latest) are a better start.

Post 1.5 adds the rest of the debugging toolkit for code like this, which runs before there is a
console: stepping through assembly in GDB, QEMU's own logs, and the debug UART.
