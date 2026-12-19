---
title: "Debug toolkit: GDB, QEMU and the debug UART"
description: Reading a crash report, finding the line of code and the callers behind it, and what to do when U-Boot crashes without printing anything.
post: "1.5"
uboot_version: v2026.10
sidebar:
  order: 5
---

[Section 1.4](/understanding-uboot/intro/reading-the-source/) found the code behind what U-Boot
prints. This section makes U-Boot crash and finds the code behind the crash. It does so twice: once at
the prompt, where U-Boot prints a report, and once so early in the boot that no report appears. You
need the `qemu_arm` build and the GDB commands from
[Section 1.2](/understanding-uboot/intro/lab-setup/#attaching-gdb), and every command runs from
`u-boot/`.

## A crash at the prompt

With `-m 1G`, the RAM of `qemu_arm` ends at `0x7fffffff`, and there is nothing at the next address,
`0x80000000`. Start `qemu_arm`, stop at the prompt and read from there:

```
=> md.l 0x80000000 1
data abort
pc : [<7f75b8b4>]	   lr : [<7f75b830>]
reloc pc : [<000958b4>]	   lr : [<00095830>]
sp : 7e564d88  ip : 00000030	 fp : 7e564d90
r10: 00000000  r9 : 7e685e80	 r8 : 80000000
r7 : 00000001  r6 : 00000004	 r5 : 7e564e11  r4 : 00000004
r3 : 7e564e08  r2 : 00000008	 r1 : fffffffe  r0 : 00000009
Flags: nZCv  IRQs off  FIQs off  Mode SVC_32
Code: e59d0000 e28dd050 e8bd8df0 e3560004 (05983000)
Resetting CPU ...

resetting ...


U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)
```

The CPU could not read the address. It dropped what it was doing and jumped to a function in U-Boot
that handles this error, [`do_data_abort()`](uboot:arch/arm/lib/interrupts.c#L198-L206). That function
printed the report and reset the board. In a real bug, the bad address usually comes from a wrong
pointer.

Start with these parts of the report:

- `data abort` is the kind of error: the CPU could not read or write an address. `prefetch abort`
  means it could not fetch the next instruction, for example after a call through a bad function
  pointer.
- `pc` (program counter) is the address of the instruction that failed.
- `lr` (link register) is the return address of the last function call the code made.
- `reloc pc`, and the `lr` on the same line, are those two addresses minus `reloc off`, the distance
  between U-Boot in flash and its copy in RAM. `bdinfo` printed it in Section 1.2.
- `r0` to `r10` are the numbers the CPU was working with. The bad address is often one of them. Here
  it is in `r8`.

## From an address to a line

[Figure 1.5-1](#fig-lookup) goes from the address in the report to the line of code that failed.

<figure class="figure" id="fig-lookup" data-fig="lookup"><svg viewBox="0 0 770 76" role="img" aria-label="From the address in the report to a line of code"><defs><marker id="ah-lookup" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="12" width="190" height="52" rx="4" class="mem"/><text x="95" y="34" text-anchor="middle" class="ts mono">0x7f75b8b4</text><text x="95" y="52" text-anchor="middle" class="ts">pc, in the copy in RAM</text><rect x="290" y="12" width="190" height="52" rx="4" class="mem"/><text x="385" y="34" text-anchor="middle" class="ts mono">0x000958b4</text><text x="385" y="52" text-anchor="middle" class="ts">reloc pc, in the ELF file</text><rect x="570" y="12" width="200" height="52" rx="4" class="ub"/><text x="670" y="34" text-anchor="middle" class="ts mono">display_options.c:187</text><text x="670" y="52" text-anchor="middle" class="ts mono">hexdump_line()</text><path d="M190,38 L288,38" class="ln" marker-end="url(#ah-lookup)"/><path d="M480,38 L568,38" class="ln" marker-end="url(#ah-lookup)"/><text x="239" y="30" text-anchor="middle" class="ts">minus</text><text x="239" y="55" text-anchor="middle" class="ts">reloc off</text><text x="524" y="30" text-anchor="middle" class="ts">addr2line</text></svg><figcaption><span class="fig-num">Figure 1.5-1.</span> From the address in the report to a line of code.</figcaption></figure>

The ELF file `build-qemu_arm/u-boot` knows which source line every address in U-Boot comes from. Its
addresses start at `TEXT_BASE`, which is 0 here, and `reloc pc` is one of them. Look it up with
`addr2line`, which was installed along with the cross compiler:

```
$ arm-linux-gnueabihf-addr2line -f -e build-qemu_arm/u-boot 0x958b4
hexdump_line
.../u-boot/build-qemu_arm/../lib/display_options.c:187
```

`-f` adds the name of the function. This is the code at that line
([`display_options.c`](uboot:lib/display_options.c#L184-L187)):

```c showLineNumbers startLineNumber=184
	/* Copy from memory into linebuf and print hex values */
	for (i = 0; i < thislinelen; i++) {
		if (width == 4)
			x = lb.ui[i] = *(volatile uint32_t *)data;
```

`md.l` prints 32-bit numbers, four bytes each. Line 187 reads one of them through the pointer `data`,
and that read failed.

Use the ELF file from the same build as the `u-boot.bin` that crashed. Any change to the code moves
the addresses after it, and `addr2line` then prints a wrong line without a warning.

## GDB after relocation

`hexdump_line()` only prints what it is given, so the next question is who called it. GDB can tell,
once it knows where U-Boot runs. In Section 1.2 it did not, and a breakpoint on `board_init_r()` never
hit. [Figure 1.5-2](#fig-symbols) shows why, and how to fix it.

<figure class="figure" id="fig-symbols" data-fig="symbols"><svg viewBox="0 0 770 260" role="img" aria-label="GDB's address for board_init_r() before and after the reload"><defs><marker id="ah-symbols" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="4" width="375" height="250" rx="4" class="note"/><text x="187.5" y="24" text-anchor="middle" class="tb">addresses from the ELF file</text><rect x="12" y="100" width="130" height="74" rx="4" class="mem"/><text x="77" y="120" text-anchor="middle" class="tb">GDB</text><text x="77" y="140" text-anchor="middle" class="ts">breakpoint at</text><text x="77" y="158" text-anchor="middle" class="ts mono">0x2b150</text><rect x="200" y="38" width="163" height="100" rx="4" class="mem"/><text x="210" y="56" class="ts">RAM, U-Boot's copy</text><rect x="210" y="62" width="143" height="66" rx="4" class="run"/><text x="281.5" y="80" text-anchor="middle" class="ts mono">board_init_r()</text><text x="281.5" y="98" text-anchor="middle" class="ts mono">0x7f6f1150</text><text x="281.5" y="117" text-anchor="middle" class="ta">running</text><rect x="200" y="152" width="163" height="90" rx="4" class="mem"/><text x="210" y="170" class="ts">flash, u-boot.bin</text><rect x="210" y="176" width="143" height="56" rx="4" class="ub"/><text x="281.5" y="198" text-anchor="middle" class="ts mono">board_init_r()</text><text x="281.5" y="217" text-anchor="middle" class="ts mono">0x2b150</text><path d="M142,150 L172,150 L172,204 L208,204" class="ln" marker-end="url(#ah-symbols)"/><text x="77" y="196" text-anchor="middle" class="tb">never hits</text><rect x="395" y="4" width="375" height="250" rx="4" class="note"/><text x="582.5" y="24" text-anchor="middle" class="tb">addresses plus reloc off</text><rect x="407" y="100" width="130" height="74" rx="4" class="mem"/><text x="472" y="120" text-anchor="middle" class="tb">GDB</text><text x="472" y="140" text-anchor="middle" class="ts">breakpoint at</text><text x="472" y="158" text-anchor="middle" class="ts mono">0x7f6f1150</text><rect x="595" y="38" width="163" height="100" rx="4" class="mem"/><text x="605" y="56" class="ts">RAM, U-Boot's copy</text><rect x="605" y="62" width="143" height="66" rx="4" class="run"/><text x="676.5" y="80" text-anchor="middle" class="ts mono">board_init_r()</text><text x="676.5" y="98" text-anchor="middle" class="ts mono">0x7f6f1150</text><text x="676.5" y="117" text-anchor="middle" class="ta">running</text><rect x="595" y="152" width="163" height="90" rx="4" class="mem"/><text x="605" y="170" class="ts">flash, u-boot.bin</text><rect x="605" y="176" width="143" height="56" rx="4" class="ub"/><text x="676.5" y="198" text-anchor="middle" class="ts mono">board_init_r()</text><text x="676.5" y="217" text-anchor="middle" class="ts mono">0x2b150</text><path d="M537,124 L567,124 L567,95 L603,95" class="ln" marker-end="url(#ah-symbols)"/><text x="472" y="196" text-anchor="middle" class="tb">hits</text></svg><figcaption><span class="fig-num">Figure 1.5-2.</span> GDB's address for board_init_r() before and after the reload.</figcaption></figure>

GDB takes its addresses from the ELF file, and those are the addresses in flash. After relocation the
CPU runs the copy in RAM. So make GDB forget the flash addresses, then load the ELF file again with
`reloc off` added to each one. Start QEMU with `-s -S` and GDB as in Section 1.2, then type:

```
(gdb) target remote :1234
...
(gdb) symbol-file
Discard symbol table from `.../build-qemu_arm/u-boot'? (y or n) y
No symbol file now.
(gdb) add-symbol-file build-qemu_arm/u-boot -o 0x7f6c6000
add symbol table from file "build-qemu_arm/u-boot" with all sections offset by 0x7f6c6000
(y or n) y
...
(gdb) break board_init_r
Breakpoint 1 at 0x7f6f1150: file ../common/board_r.c, line 100.
(gdb) continue

Breakpoint 1, board_init_r (...) at ../common/board_r.c:100
100		gd->flags |= GD_FLG_RELOC | GD_FLG_FULL_MALLOC_INIT;
```

- `symbol-file` without a file name drops the addresses GDB has.
- `add-symbol-file` loads the ELF file, and `-o` (offset) gives the number to add to every address.
  The breakpoint is now at `0x2b150 + 0x7f6c6000 = 0x7f6f1150`, and U-Boot stops there.

Take the offset from the `reloc off` line of `bdinfo`. It depends on the size of the RAM and the size
of U-Boot, so read it again after you change `-m` or rebuild. GDB disables the breakpoints you set
before the reload, so set them after it.

## Who called the function

The `lr` in the report does not name the caller. `0x95830` is inside `hexdump_line()` too, because the
last call that function made was to `sprintf()`, a few lines before the crash. The callers are on the
stack, and GDB can read the stack if it stops U-Boot before the reset.

Start QEMU with `-s` but without `-S`, so that U-Boot boots to the prompt. Start GDB, connect, and load
the symbols as above. Then set a breakpoint on
[`bad_mode()`](uboot:arch/arm/lib/interrupts.c#L53-L57), which runs after the report is printed and
resets the board:

```
(gdb) break bad_mode
Breakpoint 1 at 0x7f6c8418: file ../arch/arm/lib/interrupts.c, line 55.
(gdb) continue
```

Type `md.l 0x80000000 1` in the QEMU terminal again. The report appears and GDB stops. The CPU is now
in the code that handles the error, so set `pc`, `lr` and `sp` (the stack pointer) back to the values
in the report, from its `pc :` and `sp :` lines. Then `bt` starts from the code that crashed (the
arguments are cut here):

```
(gdb) set $pc = 0x7f75b8b4
(gdb) set $sp = 0x7e564d88
(gdb) set $lr = 0x7f75b830
(gdb) bt
#0  0x7f75b8b4 in hexdump_line (...) at ../lib/display_options.c:187
#1  0x7f75b9f0 in print_buffer (...) at ../lib/display_options.c:228
#2  0x7f6e2058 in do_mem_md (...) at ../cmd/mem.c:107
#3  0x7f6fa5a4 in cmd_call (...) at ../common/command.c:586
...
#11 0x7f6ed770 in main_loop () at ../common/main.c:86
...
#14 board_init_r (...) at ../common/board_r.c:806
#15 0x7f6c7d84 in _main () at ../arch/arm/lib/crt0.S:179
```

Read it from the bottom up. `board_init_r()` started `main_loop()`, the command line, which ran
`do_mem_md()`, the function behind `md` that Section 1.4 found. `do_mem_md()` called `print_buffer()`,
and `print_buffer()` called `hexdump_line()`, where U-Boot crashed.

It crashed because the pointer `data` on line 187 held `0x80000000`, where there is no RAM. What is left
to find is where that number came from. `hexdump_line()` and `print_buffer()` only got the pointer from
their callers, so look at `do_mem_md()`, line `#2` of the list. `frame 2` takes GDB to that function, and
`print` shows the values of its variables:

```
(gdb) frame 2
#2  0x7f6e2058 in do_mem_md (...) at ../cmd/mem.c:107
107		print_buffer(addr, buf, size, length, DISP_LINE_LEN / size);
(gdb) print buf
$1 = (const void *) 0x80000000
(gdb) print argv[1]
$2 = 0x7e6b9c38 "0x80000000"
```

- `buf` is the pointer `do_mem_md()` passed to `print_buffer()`. It was already `0x80000000`, so
  `print_buffer()` and `hexdump_line()` did not spoil it.
- `argv` holds the words of the command you typed at the prompt. `argv[0]` is `md.l`, and `argv[1]` is
  the address to read. `do_mem_md()` turns `argv[1]` into a number, and that number becomes `buf`
  ([`cmd/mem.c`](uboot:cmd/mem.c#L93-L107)).

So `0x80000000` came from the `md.l 0x80000000 1` you typed, and U-Boot's code has no bug here. You trace
a real bug the same way: go up from the function that crashed, one caller at a time, and print the
pointer, until you see where the wrong value started.

Quit QEMU when you are done and start it again. U-Boot cannot carry on after you changed `pc`, `sp` and
`lr`.

Starting QEMU with `-s` alone also helps when U-Boot hangs. Connect GDB, load the symbols and type
`bt` to see where U-Boot is stuck. If you try it at the prompt, the list shows `fgetc()`, waiting for a
key.

## Printing from the code

A `printf()` is often quicker than a debugger, and it works on a board where you cannot connect one.

### Messages already in the code

U-Boot's code is full of `debug()` calls, which print nothing in a normal build. The line
`#define LOG_DEBUG` at the very top of a file, above its `#include` lines, turns on the ones in that
file ([`logging.rst`](uboot:doc/develop/logging.rst#L59-L70)). Add it as line 1 of `common/board_f.c`,
the file with `board_init_f()`, and build into a new directory so that `build-qemu_arm/` stays as it
is:

```sh
make O=build-debug CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-debug CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
qemu-system-arm -machine virt -m 1G -nographic -bios build-debug/u-boot.bin
```

```
U-Boot 2026.10-dirty (Dec 19 2026 - 13:33:48 +0700)

U-Boot code: 00000000 -> 0011B688  BSS: -> 0012A30C
DRAM:  Monitor len: 0012a30c
Ram top: 80000000
...
Reserving 1192k for U-Boot at: 7f6c5000
Reserving 16640k for malloc() at: 7e685000
...
Relocation Offset is: 7f6c5000
...
```

`-dirty` in the version means the source has changes that are not committed. The new lines show U-Boot
planning where its copy and its heap go in RAM. `Relocation Offset` is the number `add-symbol-file`
needs, and here you get it even if U-Boot crashes before you can type `bdinfo`. It differs from the
`0x7f6c6000` above because the messages make U-Boot bigger.

### Your own messages

Take the line out again with `git checkout common/board_f.c`. Then add a `printf()` at the start of
`board_init_f()`, in the same file:

```diff
 	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
 	gd->boardf = &boardf;
 
+	printf("board_init_f: before the console\n");
+
 	initcall_run_f();
```

Build `build-debug` and run it again:

```
board_init_f: before the console


U-Boot 2026.10-dirty (Dec 19 2026 - 13:33:09 +0700)
```

The line comes out above the banner, before the serial driver has started. Here is how `puts()` prints
at that point ([`console.c`](uboot:common/console.c#L774-L777)):

```c
	if (IS_ENABLED(CONFIG_DEBUG_UART) && !(gd->flags & GD_FLG_SERIAL_READY)) {
		printascii(s);
		return;
	}
```

Until the serial driver is ready, the text goes to the debug UART. This is a handful of small functions
that write characters straight to the UART's registers, without the driver model or a device tree. The
address of the registers is a setting:

```
$ grep -E '^CONFIG_DEBUG_UART(_BASE|_PL011)?=' build-debug/.config
CONFIG_DEBUG_UART_BASE=0x9000000
CONFIG_DEBUG_UART=y
CONFIG_DEBUG_UART_PL011=y
```

`0x9000000` is the address in `pl011@9000000`, the serial port that `dm tree` listed in Section 1.3.
The Orange Pi PC's build leaves the debug UART off. There, early text waits in a buffer in RAM
(`CONFIG_PRE_CONSOLE_BUFFER`) until the serial driver starts, and it is lost if U-Boot crashes first.
The comment at the top of [`debug_uart.h`](uboot:include/debug_uart.h#L11-L33) lists the settings that
turn the debug UART on for a board.

## When no report appears

Now crash U-Boot before the banner. Add a read from the empty address right after the `printf()`, and
build again:

```diff showLineNumbers startLineNumber=1081
+	printf("board_init_f: before the console\n");
+	*(volatile u32 *)0x80000000;
+
 	initcall_run_f();
```

This time the `printf()` line is all you see. There is no report and no reset. QEMU can log what
happened: with `-d int` it records every exception, the CPU's word for an event that interrupts the
running code, such as a data abort. `-D` names the log file:

```sh
qemu-system-arm -machine virt -m 1G -nographic -bios build-debug/u-boot.bin \
    -d int -D qemu.log
```

Quit QEMU after a second with Ctrl-A, then X, because the log grows by tens of megabytes a second. It
starts like this:

```
$ head -8 qemu.log
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x9600003f
...with DFSR 0x8 DFAR 0x80000000
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x9600007f
...with DFSR 0x801 DFAR 0xbadc0de
```

`DFAR` (Data Fault Address Register) is the address the CPU could not access. The first data abort is
the read you added. The second one, with `0xbadc0de`, repeats until you quit. It comes from the code
that handles the first one. Before that code prints the report, it saves two registers in memory. The
function [`interrupt_init()`](uboot:arch/arm/lib/interrupts.c#L32-L42) fills in the address to save them
at, late in the boot. Until then U-Boot has only the placeholder
[`0x0badc0de`](uboot:arch/arm/lib/vectors.S#L171-L178) there, so the save fails and causes the next
data abort.

GDB finds the line. U-Boot has not relocated yet, so the addresses in the ELF file are right, and
nothing needs reloading. Start QEMU with `build-debug/u-boot.bin` and `-s -S`, and stop at
`data_abort`, where the handling of a data abort begins:

```
$ gdb-multiarch build-debug/u-boot
...
(gdb) target remote :1234
...
(gdb) break data_abort
Breakpoint 1 at 0x180: file ../arch/arm/lib/vectors.S, line 312.
(gdb) continue

Breakpoint 1, data_abort () at ../arch/arm/lib/vectors.S:312
312		get_bad_stack
(gdb) info line *($lr - 8)
Line 1082 of "../common/board_f.c" starts at address 0x2ab54 <board_init_f+40> and ends at 0x2ab58 <board_init_f+44>.
```

On a data abort, the CPU puts the address of the failed instruction plus 8 into `lr`, so `$lr - 8` is
the instruction itself. Line 1082 of `common/board_f.c` is the read you added. Remove it with
`git checkout common/board_f.c`.

## Which tool when

[Figure 1.5-3](#fig-when) puts the tools on the boot of `qemu_arm`, from reset to the prompt.

<figure class="figure" id="fig-when" data-fig="when"><svg viewBox="0 0 770 300" role="img" aria-label="What works at which point of the boot"><defs><marker id="ah-when" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="118" y="31" class="ts">reset</text><path d="M118,44 L118,290" class="ln dash"/><text x="212" y="16" text-anchor="middle" class="ts">debug UART</text><text x="212" y="31" text-anchor="middle" class="ts">starts</text><path d="M212,44 L212,290" class="ln dash"/><text x="322" y="16" text-anchor="middle" class="ts">serial driver</text><text x="322" y="31" text-anchor="middle" class="ts">starts</text><path d="M322,44 L322,290" class="ln dash"/><text x="440" y="31" text-anchor="middle" class="ts">relocation</text><path d="M440,44 L440,290" class="ln dash"/><text x="590" y="31" text-anchor="middle" class="ts">interrupt_init()</text><path d="M590,44 L590,290" class="ln dash"/><text x="716" y="31" text-anchor="middle" class="ts">prompt</text><path d="M716,44 L716,290" class="ln dash"/><path d="M118,44 L768,44" class="ln" marker-end="url(#ah-when)"/><circle cx="118" cy="44" r="4" class="step"/><circle cx="212" cy="44" r="4" class="step"/><circle cx="322" cy="44" r="4" class="step"/><circle cx="440" cy="44" r="4" class="step"/><circle cx="590" cy="44" r="4" class="step"/><circle cx="716" cy="44" r="4" class="step"/><text x="0" y="82" class="t">boot log</text><text x="0" y="129" class="t">printf()</text><text x="0" y="176" class="t">crash report</text><text x="0" y="223" class="t">GDB</text><text x="0" y="270" class="t">QEMU -d int</text><rect x="322" y="60" width="118" height="34" rx="4" class="cover"/><rect x="322" y="60" width="118" height="34" rx="4" class="mem"/><text x="381" y="81" text-anchor="middle" class="ts">banner, DRAM:</text><rect x="440" y="60" width="150" height="34" rx="4" class="cover"/><rect x="440" y="60" width="150" height="34" rx="4" class="mem"/><text x="515" y="81" text-anchor="middle" class="ts">using memory ... Err:</text><rect x="590" y="60" width="126" height="34" rx="4" class="cover"/><rect x="590" y="60" width="126" height="34" rx="4" class="mem"/><text x="653" y="81" text-anchor="middle" class="ts">No USB, Net:</text><rect x="716" y="60" width="52" height="34" rx="4" class="cover"/><rect x="716" y="60" width="52" height="34" rx="4" class="mem"/><text x="742" y="81" text-anchor="middle" class="ts">=&gt;</text><rect x="212" y="107" width="110" height="34" rx="4" class="cover"/><rect x="212" y="107" width="110" height="34" rx="4" class="ub"/><text x="267" y="128" text-anchor="middle" class="ts">debug UART</text><rect x="322" y="107" width="446" height="34" rx="4" class="cover"/><rect x="322" y="107" width="446" height="34" rx="4" class="ub"/><text x="545" y="128" text-anchor="middle" class="ts">serial driver</text><rect x="118" y="154" width="472" height="34" rx="4" class="cover"/><rect x="118" y="154" width="472" height="34" rx="4" class="note"/><text x="354" y="175" text-anchor="middle" class="ts">no report, U-Boot goes silent</text><rect x="590" y="154" width="178" height="34" rx="4" class="cover"/><rect x="590" y="154" width="178" height="34" rx="4" class="ub"/><text x="679" y="175" text-anchor="middle" class="ts">report on the screen</text><rect x="118" y="201" width="322" height="34" rx="4" class="cover"/><rect x="118" y="201" width="322" height="34" rx="4" class="ub"/><text x="279" y="222" text-anchor="middle" class="ts">addresses from the ELF file</text><rect x="440" y="201" width="328" height="34" rx="4" class="cover"/><rect x="440" y="201" width="328" height="34" rx="4" class="ub"/><text x="604" y="222" text-anchor="middle" class="ts">addresses plus reloc off</text><rect x="118" y="248" width="650" height="34" rx="4" class="cover"/><rect x="118" y="248" width="650" height="34" rx="4" class="ub"/><text x="443" y="269" text-anchor="middle" class="ts">every exception</text></svg><figcaption><span class="fig-num">Figure 1.5-3.</span> What works at which point of the boot.</figcaption></figure>

Find the last line U-Boot printed in the row `boot log`, and look down from there. If it crashed before
`interrupt_init()`, there is no report, so use `-d int` and a breakpoint on `data_abort`. Before
relocation GDB needs the ELF file as it is, and after relocation it needs `reloc off` added.

Sandbox needs none of this. It is a Linux program, and
`gdb-multiarch --args ./build-sandbox/u-boot -D` debugs it like any other.

:::note[On a real board]
A JTAG probe takes QEMU's place. JTAG (Joint Test Action Group) is the debug port of the chip, and a
program on your PC such as OpenOCD (Open On-Chip Debugger) connects it to GDB. The GDB commands stay the
same ([`gdb.rst`](uboot:doc/develop/gdb.rst#L24-L29)). There is no `-d int`, so you depend more on the
debug UART.
:::

:::tip[Key points]
- Look up the `reloc pc` of a crash report with `addr2line`, in the ELF file of the same build.
- After relocation, load the symbols again with `symbol-file` and
  `add-symbol-file <ELF file> -o <reloc off>`.
- To get the callers, stop in `bad_mode()`, set `pc`, `sp` and `lr` to the values in the report, and
  type `bt`.
- `#define LOG_DEBUG` at the top of a file turns on its debug messages. With the debug UART,
  `printf()` works from the start of `board_init_f()`.
- Before `interrupt_init()` there is no crash report. Use QEMU's `-d int` and
  `info line *($lr - 8)` at a breakpoint on `data_abort`.
:::
