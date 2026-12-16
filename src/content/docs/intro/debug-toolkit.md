---
draft: true
title: "Debug toolkit: GDB, QEMU and the debug UART"
description: Reading a crash report, finding the callers in GDB, stepping through start-up assembly, printing before the console, and QEMU's exception log.
post: "1.5"
uboot_version: v2026.10
sidebar:
  order: 5
---

Boot `qemu_arm64` as in [post 1.2](/understanding-uboot/intro/lab-setup/), stop at the prompt, and
read four bytes from an address where nothing is mapped:

```
=> md.l 0x5000000000 1
"Synchronous Abort" handler, esr 0x96000005, far 0x5000000000
elr: 00000000000a5618 lr : 00000000000a5568 (reloc)
elr: 000000007f534618 lr : 000000007f534568
x0 : 000000000000000b x1 : 0000000000000000
x2 : 00000000fffffffc x3 : 0000000000000020
...
x24: 0000000000000000 x25: 000000007e32dc18
x26: 0000005000000000 x27: 000000007e32dc7b
x28: 0000000000000008 x29: 000000007e32dbb0

Code: 17ffffc9 710012bf 93407f04 54000181 (b9400343) 
Resetting CPU ...

resetting ...


U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)
```

Then U-Boot boots again from the start. A bad pointer anywhere in U-Boot on arm64 ends the same
way. This post reads the report, finds the line and the callers behind it, and then goes to the harder case
that [post 3.2](/understanding-uboot/boot-flow/armv7-primer/) pointed at: code that runs before there is a
console, where U-Boot may not be able to print a report at all.

## Reading the report

The load failed, so the CPU took a synchronous exception: one caused by the instruction itself,
as opposed to an interrupt. It jumped to the entry for that kind of exception in the vector table
that `VBAR_EL1` points at (post 3.2). The entry
([exceptions.S](uboot:arch/arm/cpu/armv8/exceptions.S#L143-L147)) pushes `x0`–`x30` and three
system registers onto the stack, in the layout of a `struct pt_regs`
([`_exception_entry`](uboot:arch/arm/cpu/armv8/exceptions.S#L48-L63) and
[`_save_el_regs`](uboot:arch/arm/cpu/armv8/exceptions.S#L75-L93)), and calls
[`do_sync()`](uboot:arch/arm/lib/interrupts_64.c#L195-L207) with a pointer to it. `do_sync()`
prints the first line, [`show_regs()`](uboot:arch/arm/lib/interrupts_64.c#L84-L99) the rest, and
`panic()` ends it. `qemu_arm64` does not set `CONFIG_PANIC_HANG`, so `panic()` resets the board
instead of hanging ([panic.c](uboot:lib/panic.c#L21-L30)).

**`esr 0x96000005`** is `ESR_EL1`, the Exception Syndrome Register, where the CPU records why it
took the exception. Bits [31:26] are the exception class: `0x96000005 >> 26` is `0x25`, which
[esr.h](uboot:arch/arm/include/asm/esr.h#L43-L48) names `ESR_ELx_EC_DABT_CUR`, a data abort (a load
or store failed) taken at the level the code was already running at. For a data abort the low six
bits are the fault status code. `0x05` is `ESR_ELx_FSC_FAULT` (`0x04`, a translation fault) with
the level, 1, in the low two bits ([esr.h](uboot:arch/arm/include/asm/esr.h#L106-L115)): the MMU's
translation tables have no entry for the address. Bit 6, the "write, not read" bit, is 0, so the
access was a read. Other codes you will meet are `0x0c`–`0x0f` (permission fault), `0x10` (external
abort) and `0x21` (alignment fault); two of them come up later in this post.

**`far 0x5000000000`** is `FAR_EL1`, the address the access tried to reach.
[`dump_far()`](uboot:arch/arm/lib/interrupts_64.c#L39-L71) prints it only for the exception classes
where it means something, and only at EL1 or EL2.

**`elr`** is `ELR_EL1`, the address of the instruction that faulted, and **`lr`** is `x30`. The
second line has the addresses as they were at run time. The first, marked `(reloc)`, has
`gd->reloc_off` subtracted, and `show_regs()` prints it only once U-Boot has relocated
(`GD_FLG_RELOC`). `0x7f534618 - 0x7f48f000` is `0xa5618`, the link address: the one the ELF file
and `System.map` use, so that is the one to look up. A crash before relocation prints only one
line, and on `qemu_arm64` its addresses are already link addresses, because U-Boot is linked at 0
and runs at 0.

**`x0`–`x29`** are the general-purpose registers at the moment of the fault. `x30` is the `lr`
above, and `sp` is not printed. `x26` holds `0x5000000000`, the address `md` was reading.

**`Code:`** is five instruction words, from `elr - 16` up to the one that faulted, which is in
parentheses ([`dump_instr()`](uboot:arch/arm/lib/interrupts_64.c#L73-L82)). It lets you check that
the ELF you are about to look things up in is the build that crashed: the same address in the
disassembly has to show the same words.

## From an address to a line

The ELF in the build directory has the symbols and the line table. GDB can read them without a
target:

```
$ gdb-multiarch -q -batch -ex 'info line *0xa5618' -ex 'list *0xa5618' build-qemu_arm64/u-boot
Line 187 of "../lib/display_options.c" starts at address 0xa5618 <hexdump_line+288> and ends at 0xa5624 <hexdump_line+300>.
0xa5618 is in hexdump_line (../lib/display_options.c:187).
182			thislinelen = count;
183	
184		/* Copy from memory into linebuf and print hex values */
185		for (i = 0; i < thislinelen; i++) {
186			if (width == 4)
187				x = lb.ui[i] = *(volatile uint32_t *)data;
188			else if (MEM_SUPPORT_64BIT_DATA && width == 8)
189				x = lb.uq[i] = *(volatile ulong *)data;
190			else if (width == 2)
191				x = lb.us[i] = *(volatile uint16_t *)data;
```

`aarch64-linux-gnu-addr2line -f -e build-qemu_arm64/u-boot 0xa5618` prints the same function and
line; with `-i` it also lists the functions that the code at the address was inlined into, which
at `-Os` is often more than one. `objdump` shows the instruction:

```
$ aarch64-linux-gnu-objdump -d --start-address=0xa560c --stop-address=0xa561c build-qemu_arm64/u-boot
...
   a560c:	710012bf 	cmp	w21, #0x4
   a5610:	93407f04 	sxtw	x4, w24
   a5614:	54000181 	b.ne	a5644 <hexdump_line+0x14c>  // b.any
   a5618:	b9400343 	ldr	w3, [x26]
```

The four words match the end of the `Code:` line, so this is the right ELF. `ldr w3, [x26]` loads
32 bits from the address in `x26`, which the report showed to be `0x5000000000`. `md.l` prints
32-bit words, and [`hexdump_line()`](uboot:lib/display_options.c#L185-L187) reads them one at a
time, with `width == 4`.

## Who called it

`lr` does not answer that. `0xa5568` is also in `hexdump_line()`, right after its call to
`sprintf()` on line 178. `x30` holds the return address of the most recent `bl`, and by the time
of the fault `hexdump_line()` had already called other functions. The address it will return to
is on the stack.

Where on the stack is a matter of convention. A function compiled by GCC that calls other
functions starts with `stp x29, x30, [sp, #-N]!` and `mov x29, sp`, as post 3.2 showed for
`board_init_f()`. After that, `x29` points at a 16-byte frame record: the caller's `x29`, then the
function's own return address. Each record points to the one before it, so the records form a
linked list through the stack, and the report gives its head: `x29` is `0x7e32dbb0`.

By the time you read the report the board has reset and the stack is gone, so walk the list in
GDB, stopped in `do_sync()` before it prints anything. Start QEMU with `-s` but without `-S`, let
U-Boot boot to the prompt, then attach GDB and load the symbols at the relocation offset, as in
[post 1.2](/understanding-uboot/intro/lab-setup/#gdb-on-qemu). Attaching stops the CPU; `continue` lets
it run again:

```
(gdb) target remote :1234
(gdb) symbol-file
(gdb) add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
(gdb) break do_sync
(gdb) continue
```

Type the `md.l` command in QEMU's window, and GDB stops:

```
Breakpoint 1, do_sync (pt_regs=0x7e32daa0) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
(gdb) bt
#0  do_sync (pt_regs=0x7e32daa0) at ../arch/arm/lib/interrupts_64.c:200
#1  0x000000007f491a0c in _restore_regs () at ../arch/arm/cpu/armv8/exceptions.S:146
Backtrace stopped: previous frame identical to this frame (corrupt stack?)
```

GDB stops at the vector entry. The entry is assembly without unwind information, and the
registers of the code that was interrupted are in `pt_regs`, where GDB does not look. (The entry
has no symbol of its own, so GDB names it after the nearest label before it, `_restore_regs`; the
line, 146, is right: it is the `bl do_sync`.) The frame records are still in memory, though. A
short loop in GDB's command language follows them from the saved `x29`:

```
(gdb) set $f = pt_regs->regs[29]
(gdb) set $n = 0
(gdb) while $f != 0 && $n < 20
 >printf "%#lx: ", *(long *)($f + 8)
 >info symbol *(long *)($f + 8)
 >set $f = *(long *)$f
 >set $n = $n + 1
 >end
0x7f534778: print_buffer + 184 in section .text_rest
0x7f4af2e4: do_mem_md + 100 in section .text_rest
0x7f4ca498: cmd_process + 320 in section .text_rest
0x7f4bf7a4: run_list_real + 1776 in section .text_rest
0x7f4bf92c: parse_stream_outer + 328 in section .text_rest
0x7f4bfe70: parse_file_outer + 52 in section .text_rest
0x7f4c9914: cli_loop + 32 in section .text_rest
0x7f4bcb9c: main_loop + 92 in section .text_rest
0x7f4c0ae4: board_init_r + 892 in section .text_rest
0x7f492320: _main + 104 in section .text_rest
0xd5380000aa1e03fd: No symbol matches *(long *)($f + 8).
Cannot access memory at address 0x94000c71d50041c7
```

(`$f` and not `$fp`, because GDB already uses `$fp` for the frame pointer of the selected frame.)
Read from the bottom up, this is the whole path: `board_init_r()` called `main_loop()`, the command
line parsed `md.l`, [`do_mem_md()`](uboot:cmd/mem.c#L107) called `print_buffer()`, which called
`hexdump_line()`. Subtract `0x7f48f000` from any of these addresses to look it up as in the
previous section.

The last two lines show why early backtraces cannot be trusted. `_main + 104` is the stale return
address from post 1.2: `_main` reaches `board_init_r()` with `b`, so the record holds what `x30`
had from the last `bl`. The record after it is at `0xf0`, and what the loop read there is not a
return address but two instructions from flash, `aa1e03fd` (`mov x29, x30`) and `d5380000`
(`mrs x0, midr_el1`), the start of `apply_core_errata` at `0xf8`. `0xf0` is the value
`lowlevel_init` left in `x29`, which post 3.2 found when GDB stopped at `board_init_f()`.
[`_main`](uboot:arch/arm/lib/crt0_64.S#L67-L178) never writes `x29`, so the first C functions save
that leftover as their caller's frame. The list has no end marker; anything that walks it has to
stop on its own, as the counter in the loop does.

## Stepping through start-up assembly

Before `_main` there is no stack, and in `start.S` GDB has less to work with. `stepi` (`si`) runs
one instruction, `stepi 5` five, and `display/i $pc` prints the next instruction at every stop.
From the reset vector, in a new session:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+display/i $pc
+stepi
57		b	save_boot_params
1: x/i $pc
=> 0x28 <reset>:	b	0x174 <save_boot_params>
+stepi
save_boot_params () at ../arch/arm/cpu/armv8/start.S:390
390		adrp	x9, saved_args
1: x/i $pc
=> 0x174 <save_boot_params>:	adrp	x9, 0x137000 <_u_boot_list_2_ut_lib_2_lib_test_alist_get+8>
```

The name after `0x137000` means nothing. `adrp` yields the address of a 4 KiB page (post 3.2), and
GDB names any address after the nearest symbol below it. `x/6i $pc` disassembles ahead without
running anything, and `layout asm` (or `layout split`, with the source above) shows the code in a
window that follows `pc`.

Three things work differently here than in C code.

`bt` gives up at once. Stopped at `lowlevel_init`:

```
+bt
#0  lowlevel_init () at ../arch/arm/cpu/armv8/start.S:302
Backtrace stopped: not enough registers or memory available to unwind further
```

`start.o` has no unwind information (`readelf -S` shows no `.eh_frame` in it, while `board_f.o`
has one), and these functions keep their return address in `x29` rather than on a stack.

`nexti` (`ni`) does not step over a call. It is meant to run a `bl` and stop at the instruction
after it. GDB recognizes a call by comparing frames, and here it cannot work out frames, so it
steps into the function:

```
Breakpoint 1, pie_fixup_done () at ../arch/arm/cpu/armv8/start.S:165
165		bl	apply_core_errata
+nexti
apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+p/x $x30
$2 = 0xec
+advance *0xec
pie_fixup_done () at ../arch/arm/cpu/armv8/start.S:175
175		bl	lowlevel_init
```

`advance *ADDR` runs until `ADDR` and stops there, and `x30` holds the address to give it.

`x/i` decodes data as if it were code. `_TEXT_BASE` is a 64-bit word in `start.S` that holds
`CONFIG_TEXT_BASE`, which is 0 here:

```
+x/2i &_TEXT_BASE
   0x8 <_TEXT_BASE>:	udf	#0
   0xc <_TEXT_BASE+4>:	udf	#0
+x/gx &_TEXT_BASE
0x8 <_TEXT_BASE>:	0x0000000000000000
```

`objdump` prints the same bytes as `.word 0x00000000`, because the ELF has mapping symbols that
mark where data starts and code resumes (`readelf -s` lists `$d` at `0x8` and `$x` at `0x28`).
GDB's `x/i` ignores them. A `udf` in the middle of a function in GDB is most likely a literal pool
or a data word, like the ones post 3.2 showed after `_main`.

Once in C, GDB has unwind information and `bt` works, including through functions that `-Os`
inlined. A breakpoint on `initf_dm` in the default build:

```
#0  initf_dm () at ../common/board_f.c:861
#1  initcall_run_f () at ../common/board_f.c:945
#2  board_init_f (boot_flags=<optimized out>) at ../common/board_f.c:1081
#3  0x00000000000032e0 in _main () at ../arch/arm/lib/crt0_64.S:98
```

`pc` is `0x31288`, which is inside `board_init_f()`: `initf_dm()` and `initcall_run_f()` were
inlined into it, so the three top frames are the same code, and GDB rebuilds the inlined calls
from the debug information.

## Printing before the console: the debug UART

The serial driver is a device in U-Boot's driver model (post 1.3's `dm tree`), probed by
`serial_init()`, one of the init calls in `board_init_f()`. `console_init_f()` and
`display_options()`, which prints the banner, come right after it
([board_f.c](uboot:common/board_f.c#L961-L963)). Before that, `printf()` has no driver to print
through.

What it does instead is in `putc()` and `puts()`
([console.c](uboot:common/console.c#L733-L737)):

```c
	/* if we don't have a console yet, use the debug UART */
	if (IS_ENABLED(CONFIG_DEBUG_UART) && !(gd->flags & GD_FLG_SERIAL_READY)) {
		printch(c);
		return;
	}
```

`serial_init()` sets `GD_FLG_SERIAL_READY` once it has found the console device
([serial-uclass.c](uboot:drivers/serial/serial-uclass.c#L203-L205)). Until then, output goes to the
debug UART: a handful of functions declared in
[`include/debug_uart.h`](uboot:include/debug_uart.h#L51-L112) (`debug_uart_init()`, `printch()`,
`printascii()`, `printhex2()` to `printhex8()`, `printdec()`) that write straight to the UART's
registers, at an address fixed in Kconfig. No driver model, no device tree, no `malloc()`. A serial
driver that supports it defines two functions, `_debug_uart_init()` and `_debug_uart_putc()`, and
the `DEBUG_UART_FUNCS` macro builds the rest on top of them. For the PL011 that is about thirty
lines ([serial_pl01x.c](uboot:drivers/serial/serial_pl01x.c#L434-L463)).

`qemu_arm64_defconfig` turns it on, pointed at the PL011 that post 1.4 found in the device tree at
`0x9000000` ([defconfig](uboot:configs/qemu_arm64_defconfig#L11-L16) and
[lines 66-67](uboot:configs/qemu_arm64_defconfig#L66-L67)). (The board's document,
[`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L274-L282), lists `PL010`; the defconfig
uses `PL011`.) `_main` calls `debug_uart_init()` as soon as `gd` exists, before `board_init_f()`
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L93-L95)), so on this board a plain `printf()` works
from the first line of `board_init_f()`.

To see it, make a second build directory with one more option, `CONFIG_DEBUG_UART_ANNOUNCE`, which
prints a marker when the debug UART starts ([debug_uart.h](uboot:include/debug_uart.h#L114-L118)).
`scripts/config` edits a `.config` from the command line; Kconfig itself is post 2.1. From
`u-boot/`:

```sh
make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- qemu_arm64_defconfig
scripts/config --file build-dbg/.config -e DEBUG_UART_ANNOUNCE
make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
```

Then add one line to `board_init_f()` in `common/board_f.c`:

```diff
 	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
 	gd->boardf = &boardf;
 
+	printf("board_init_f: gd at %p\n", gd);
+
 	initcall_run_f();
```

Build with `make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc)` and start QEMU with
`-bios build-dbg/u-boot.bin`:

```

<debug_uart>
board_init_f: gd at 00000000401fddf0


U-Boot 2026.10-dirty (Dec 06 2026 - 22:21:49 +0700)

DRAM:  1 GiB
```

Both lines come out before the banner. (`-dirty` means the source tree has changes that are not
committed.)

Now turn the debug UART off (`scripts/config --file build-dbg/.config -d DEBUG_UART`, then
`olddefconfig` and build again). The `printf()` line still shows up, in the same place. That is a
second mechanism: `qemu_arm64` also has a pre-console buffer, because `ARCH_QEMU` implies
`PRE_CONSOLE_BUFFER` ([arch/arm/Kconfig](uboot:arch/arm/Kconfig#L1114)). Without a debug UART,
`putc()` stores characters in RAM at `CONFIG_PRE_CON_BUF_ADDR`, `0x40100000` on this board
([Kconfig](uboot:board/emulation/qemu-arm/Kconfig#L17-L19)), and `console_init_f()` prints them
once the serial driver is up ([console.c](uboot:common/console.c#L1034-L1043)).

The difference shows when U-Boot does not get that far. Add a read from the unmapped address right
after the `printf()`:

```diff
 	printf("board_init_f: gd at %p\n", gd);
+	(void)*(volatile u32 *)0x5000000000UL;
```

With the debug UART, the output is the `<debug_uart>` marker and the `printf()` line, and then
nothing. Without it, there is no output at all: the line is still in the buffer when U-Boot stops.

In both cases, the "Synchronous Abort" report is missing. The exception handler is the same code
as at the prompt, and `printf()` works this early, as the line before shows. Something else is
going on, and U-Boot cannot say what.

## When nothing prints: QEMU's view

QEMU sees every exception it delivers to the CPU, and `-d int` logs them. Add `-D` to send the log
to a file instead of the terminal:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin -d int -D qemu.log
```

For the crash at the prompt, the log has the same story as U-Boot's report, in QEMU's words:

```
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000005
...with FAR 0x5000000000
...with SPSR 0x600002c5
...with ELR 0x7f534618
...to EL1 PC 0x7f491a00 PSTATE 0x3c5
Taking exception 11 [Hypervisor Call] on CPU 0
...from EL1 to EL2
...with ESR 0x16/0x5a000000
...handled as PSCI call
```

The class (`0x25`), `ESR`, `FAR` and `ELR` are the values in the report. `PC 0x7f491a00` is where
the CPU went: the relocated vector table at `0x7f491800` plus `0x200`, the entry for a synchronous
exception at the current level. The `hvc` calls after it are U-Boot resetting the machine on its
way out of `panic()`: they go to PSCI, the firmware interface for power and reset, which QEMU
handles itself on this machine.

Run the early-crash build with `-d int`. The log grows by more than a million lines a second, and
this is how it starts:

```
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000010
...with FAR 0x5000000000
...with SPSR 0x2c5
...with ELR 0x311b8
...to EL1 PC 0x2a00 PSTATE 0x3c5
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000021
...with FAR 0x443
...with SPSR 0x200003c5
...with ELR 0x37594
...to EL1 PC 0x2a00 PSTATE 0x3c5
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
```

The first exception is ours. `ELR 0x311b8` is the new line in `board_init_f()`, and the fault
status is `0x10`, an external abort (`ESR_ELx_FSC_EXTABT`), not a translation fault: before
relocation the MMU is off (post 3.2's `SCTLR_EL1`), so nothing translates the address, the read
goes out to the bus, and nothing there answers. The CPU goes to the vector table in flash,
`0x2800 + 0x200`.

The second exception, and every one after it, is the handler failing. Fault status `0x21` is an
alignment fault, at the address `0x443`, from `ELR 0x37594`. GDB with `build-dbg/u-boot` shows
where that is and why:

```
+break do_sync
Breakpoint 1 at 0x375c: file ../arch/arm/lib/interrupts_64.c, line 200.
+continue

Breakpoint 1, do_sync (pt_regs=0x401fdc90) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
+p/x pt_regs->esr
$1 = 0x96000010
+info line *pt_regs->elr
Line 1082 of "../common/board_f.c" starts at address 0x311b8 <board_init_f+56> and ends at 0x311bc <board_init_f+60>.
+p efi_gd
$2 = (gd_t *) 0x403 <fdt_next_region+1027>
+p/x $x18
$3 = 0x401fddf0
+next
201		printf("\"Synchronous Abort\" handler, esr 0x%08lx", pt_regs->esr);
+p/x $x18
$4 = 0x403
+continue

Breakpoint 1, do_sync (pt_regs=0x401fd650) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
+p/x pt_regs->esr
$5 = 0x96000021
+info line *pt_regs->elr
Line 110 of "../common/console.c" starts at address 0x37594 <puts+20> and ends at 0x3759c <puts+28>.
+x/i pt_regs->elr
   0x37594 <puts+20>:	ldr	x1, [x18, #64]
```

The first thing `do_sync()` does is
[`efi_restore_gd()`](uboot:lib/efi_loader/efi_boottime.c#L159-L167). U-Boot's UEFI support
keeps a copy of the `gd` pointer in a static variable, `efi_gd`, because a UEFI program that U-Boot
runs may use `x18` for itself; if `efi_gd` is not NULL, the function puts it back into `x18`. Here
it holds `0x403`, so `gd` becomes `0x403`. The `printf()` on the next line reaches `puts()`, which
reads `gd->flags` at `x18 + 64` (the offset from post 3.2), that is from `0x443`. That is an 8-byte
load from an address that is not a multiple of 8. With the MMU off, the CPU treats every data
access as an access to device memory, and an unaligned access to device memory always faults. The
fault enters `do_sync()` again, which sets `x18` to `0x403` again, and so on, each time a little
further down the stack: the second `pt_regs` is `0x640` bytes below the first.

`efi_gd` should be NULL this early. [`efi_save_gd()`](uboot:lib/efi_loader/efi_boottime.c#L136-L150)
sets it only after relocation, and its comment says so. But before relocation the BSS, where
zero-initialised statics such as `efi_gd` live, has not been cleared yet (`_main` clears it just
before `board_init_r()`, the loop post 3.2 read). On this build the BSS addresses also overlap
`.rela.dyn`, the table of fixups that relocation applies to the image (posts 2.3 and 3.6): in
`build-dbg/System.map`, `__bss_start` and `__rel_dyn_start` are both `0x140680`, and `efi_gd` is at
`0x14b4e8`. The eight bytes at that address in `u-boot.bin` are part of a fixup entry, and their
value is `0x403`, which is 1027, the type number of `R_AARCH64_RELATIVE` fixups, the same number
`start.S` compares against ([start.S](uboot:arch/arm/cpu/armv8/start.S#L95)). On this build, U-Boot's
exception handler cannot report a fault that happens before relocation.

QEMU's monitor gives a third view, without GDB. With `-nographic`, Ctrl-A C switches the terminal
between the serial console and the monitor. `info registers` during the loop shows `PC` at `0x2a00`,
`X18` at `0x403`, and `SP` at `0x40000000`: the nested exceptions have pushed the stack almost
2 MiB down from where it started, to the bottom of RAM. `info mtree -f` lists what is at each
address, which answers the question behind the first exception:

```
  0000000000000000-0000000003ffffff (prio 0, romd): virt.flash0
  0000000004000000-0000000007ffffff (prio 0, romd): virt.flash1
...
  0000000009000000-0000000009000fff (prio 0, i/o): pl011
...
  0000000040000000-000000007fffffff (prio 0, ram): mach-virt.ram
  0000004010000000-000000401fffffff (prio 0, i/o): pcie-mmcfg-mmio
  0000008000000000-000000ffffffffff (prio 0, i/o): gpex_mmio_window @0000008000000000
```

Nothing is at `0x5000000000`.

`-d` takes other items too; `qemu-system-aarch64 -d help` lists them. `in_asm` logs each block of
guest code the first time QEMU translates it, `exec` and `cpu` trace every block as it runs (add
`nochain` for a complete trace, and `-dfilter` to limit it to an address range, since the logs get
very large), `guest_errors` reports things the guest does that the hardware would not accept, such as
accessing a register that does not exist, and `unimp` reports features QEMU does not implement.

Remove the two lines from `board_f.c` before going on (`git checkout common/board_f.c`). The
`printf()` in `board_init_f()` is worth keeping in mind, though: on a board where nothing appears
on the serial line, the debug UART is usually the first thing to get working.

For more on GDB with U-Boot, including a JTAG (the chip's hardware debug port, named after the Joint Test
Action Group) debugger on real hardware through OpenOCD (Open On-Chip Debugger), see
[`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst). Post 1.6 has two exercises that use this post
and the ones before it; Part 2 then starts on the build system, beginning with Kconfig and the
options used here.
