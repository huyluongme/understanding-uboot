---
title: The linker script, sections and linker lists
description: What decides the address of every function and variable in U-Boot, and how U-Boot finds a command that no code calls by name.
post: "2.3"
uboot_version: v2026.10
draft: true
sidebar:
  order: 3
---

`md` remembers where it stopped. Type nothing at the next prompt, press Enter, and it shows the addresses that follow.
So it keeps an address in a variable, and it writes to this variable every time it runs. On `qemu_arm` this is odd,
because the image of U-Boot is in flash, variables included, and flash cannot be written like RAM. This section looks
for that variable. The search also shows how every function and variable gets its address, why some variables take
no room in `u-boot.bin`, and how U-Boot finds the function behind `md`, which no code in the build calls by name. You need the
`qemu_arm` and Orange Pi PC builds from [Section 1.2](/understanding-uboot/intro/lab-setup/), and every command runs
from `u-boot/`.

## Sections in an object file

The code of `md` is in `cmd/mem.c`, and so are its variables ([`mem.c`](uboot:cmd/mem.c#L49-L50)):

```c
static ulong	dp_last_addr, dp_last_size;
static ulong	dp_last_length = 0x40;
```

`dp_last_addr` is the address where the next `md` carries on. `dp_last_length` is how much it shows when you do not
say.

The compiler turns the file into `cmd/mem.o`. It does not know where in memory any of this will go, so it sorts what
it made into named pieces, the sections, and leaves the addresses open. `size -A` lists them. These are the ones
that belong to `md`:

```
$ arm-linux-gnueabihf-size -A build-qemu_arm/cmd/mem.o \
      | grep -E 'section|mem_md|dp_last|2_md'
section                          size   addr
.text.do_mem_md                   220      0
__u_boot_list_2_cmd_2_md           28      0
.data.dp_last_length                4      0
.bss.dp_last_size                   4      0
.bss.dp_last_addr                   4      0
```

The addresses are all 0, because nobody has chosen them yet. A name starts with the kind of section, and the function
or variable in it comes after that. Four kinds are in every C program:

| Kind | What is in it | From `md` |
|---|---|---|
| `.text` | code | `do_mem_md()`, the function that runs the command |
| `.rodata` | constants and strings | `"memory display"`, the help text |
| `.data` | variables that start with a value | `dp_last_length` |
| `.bss` | variables that start at zero | `dp_last_addr`, `dp_last_size` |

Why are there two kinds for variables? The `0x40` of `dp_last_length` has to be stored in the image, or U-Boot could
not know it. `dp_last_addr` has no value in the source, and C says that such a variable starts at zero. Storing
zeros would waste flash. The object file only notes that `.bss.dp_last_addr` needs four bytes, and the start-up code
fills the memory for `.bss` with zeros later.

`__u_boot_list_2_cmd_2_md` is of a kind that only U-Boot has. [Linker lists](#linker-lists) below explains it.

## The linker script

About 470 object files go into `qemu_arm`, each with its own set of pieces. The linker script says which pieces go
together and in what order. The one for 32-bit Arm is [`arch/arm/cpu/u-boot.lds`](uboot:arch/arm/cpu/u-boot.lds). It
has `#ifdef` lines in it like a C file, so `make` works those out first and writes the result to the build directory.
Here is the result for `qemu_arm`, without the parts that do not matter now:

```
$ cat build-qemu_arm/u-boot.lds
...
SECTIONS
{
 . = 0x00000000;
 ...
 .text :
 {
  *(.vectors)
  arch/arm/cpu/armv7/start.o (.text*)
 }
 ...
 .text_rest :
 {
  *(.text*)
 }
 ...
 .data : {
  *(.data*)
 }
 ...
 __u_boot_list : {
  KEEP(*(SORT(__u_boot_list*)));
 }
 ...
 __image_copy_end = .;
 ...
}
```

The linker goes through it from top to bottom and puts one section of the program after the other. You can read most
of it if you know three forms:

- `.text_rest : { *(.text*) }` makes the section `.text_rest` of the program. It collects all pieces whose names
  start with `.text`. The first `*` means that they can come from any object file.
- `.` is the address the linker has reached. It grows with every piece.
- `__image_copy_end = .;` gives the current address a name that the code can use.

[Figure 2.3-1](#fig-layout) follows the pieces of three object files into the program. The pieces of one kind end up
together, whichever file they come from.

<figure class="figure" id="fig-layout" data-fig="layout"><svg viewBox="0 0 770 392" role="img" aria-label="From three object files to one program"><defs><marker id="ah-layout" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="192" y="0" width="180" height="72" rx="4" class="mem"/><text x="204" y="18" class="tb">vectors.o</text><rect x="0" y="88" width="180" height="274" rx="4" class="mem"/><text x="12" y="108" class="tb">serial_pl01x.o</text><rect x="192" y="88" width="180" height="274" rx="4" class="mem"/><text x="204" y="108" class="tb">cmd/mem.o</text><path d="M360,46 L608,46" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="29" width="156" height="34" rx="4" class="ub"/><text x="282" y="50" text-anchor="middle" class="code">_start</text><text x="491" y="38" text-anchor="middle" class="code">*(.vectors)</text><path d="M168,135 L204,135" class="ln"/><path d="M360,135 L608,135" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="118" width="156" height="34" rx="4" class="ub"/><text x="90" y="139" text-anchor="middle" class="code">pl01x_putc()</text><rect x="204" y="118" width="156" height="34" rx="4" class="ub"/><text x="282" y="139" text-anchor="middle" class="code">do_mem_md()</text><text x="491" y="127" text-anchor="middle" class="code">*(.text*)</text><path d="M168,185 L204,185" class="ln"/><path d="M360,185 L608,185" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="168" width="156" height="34" rx="4" class="ub"/><text x="90" y="189" text-anchor="middle" class="code">pl01x_serial_id</text><rect x="204" y="168" width="156" height="34" rx="4" class="ub"/><text x="282" y="189" text-anchor="middle" class="code">"memory display"</text><text x="491" y="177" text-anchor="middle" class="code">*(.rodata*)</text><path d="M360,235 L608,235" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="218" width="156" height="34" rx="4" class="ub"/><text x="282" y="239" text-anchor="middle" class="code">dp_last_length</text><text x="491" y="227" text-anchor="middle" class="code">*(.data*)</text><path d="M168,285 L204,285" class="ln"/><path d="M360,285 L608,285" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="268" width="156" height="34" rx="4" class="ub"/><text x="90" y="289" text-anchor="middle" class="code">U_BOOT_DRIVER()</text><rect x="204" y="268" width="156" height="34" rx="4" class="ub"/><text x="282" y="289" text-anchor="middle" class="code">U_BOOT_CMD()</text><text x="491" y="277" text-anchor="middle" class="code">KEEP(*(SORT(__u_boot_list*)))</text><path d="M360,335 L608,335" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="318" width="156" height="34" rx="4" class="ub"/><text x="282" y="339" text-anchor="middle" class="code">dp_last_addr</text><text x="491" y="327" text-anchor="middle" class="code">*(.bss*)</text><text x="690" y="13" text-anchor="middle" class="tb">u-boot</text><rect x="610" y="20" width="160" height="70" rx="0" class="ub"/><text x="690" y="44" text-anchor="middle" class="code">.text</text><text x="690" y="61" text-anchor="middle" class="ts mono">0x0</text><rect x="610" y="90" width="160" height="70" rx="0" class="ub"/><text x="690" y="133" text-anchor="middle" class="code">.text_rest</text><text x="690" y="150" text-anchor="middle" class="ts mono">0x1780</text><rect x="610" y="160" width="160" height="50" rx="0" class="ub"/><text x="690" y="183" text-anchor="middle" class="code">.rodata</text><text x="690" y="200" text-anchor="middle" class="ts mono">0xcda30</text><rect x="610" y="210" width="160" height="50" rx="0" class="ub"/><text x="690" y="233" text-anchor="middle" class="code">.data</text><text x="690" y="250" text-anchor="middle" class="ts mono">0x111578</text><rect x="610" y="260" width="160" height="50" rx="0" class="ub"/><text x="690" y="283" text-anchor="middle" class="code">__u_boot_list</text><text x="690" y="300" text-anchor="middle" class="ts mono">0x117b60</text><rect x="610" y="310" width="160" height="50" rx="0" class="note"/><text x="690" y="333" text-anchor="middle" class="code">.bss</text><text x="690" y="350" text-anchor="middle" class="ts mono">0x11b240</text><text x="690" y="380" text-anchor="middle" class="ts">not in u-boot.bin</text></svg><figcaption><span class="fig-num">Figure 2.3-1.</span> From three object files to one program.</figcaption></figure>

Only the start of the program has a fixed order. When `qemu_arm` starts, the CPU runs the instruction at address 0,
the first byte of the image. So the script begins with `.vectors`, which holds `_start`, the first instruction of
U-Boot ([`vectors.S`](uboot:arch/arm/lib/vectors.S#L85-L89)). The start-up code in `start.o` comes right after it. The
linker takes each piece only once, so `*(.text*)` further down collects all the code that is left.

To find one function or variable you do not have to read the script. `u-boot.map` says where each piece went:

```
$ grep -A1 -E '^ .(text.do_mem_md|data.dp_last_length|bss.dp_last_addr)$' \
      build-qemu_arm/u-boot.map
 .text.do_mem_md
                0x0001bffc       0xdc cmd/mem.o
--
 .data.dp_last_length
                0x00111b6c        0x4 cmd/mem.o
--
 .bss.dp_last_addr
                0x0011b78c        0x4 cmd/mem.o
```

## Where the addresses start

The script in the Orange Pi PC's build says `. = 0x00000000;` too. But `do_mem_md()` is at `0x4a00eb90` there. The
start address comes from the link command:

```
$ grep -o -e '-Ttext [^ ]*' build-qemu_arm/.u-boot.cmd \
      build-orangepi_pc/.u-boot.cmd
build-qemu_arm/.u-boot.cmd:-Ttext 0x00000000
build-orangepi_pc/.u-boot.cmd:-Ttext 0x4a000000
```

`-Ttext` sets the address of `.text`, and everything after `.text` follows. The number is `CONFIG_TEXT_BASE` from
`.config` ([`Makefile`](uboot:Makefile#L1319)).

`CONFIG_TEXT_BASE` has to be the place where U-Boot is when it starts. `qemu_arm` starts in flash, at address 0. SPL
loads the Orange Pi PC's U-Boot to `0x4a000000`. Many places in the image hold the address of a function or a variable,
a table of functions for example. The linker writes these addresses, and all of them count from this number. If it is
wrong, the code reads and jumps to the wrong places. Build `qemu_arm` with `CONFIG_TEXT_BASE=0x10000`, and it does not
even print the banner.

The addresses are right only until U-Boot moves. After it has copied itself to the top of the RAM, the addresses
inside the copy still point to the old place. For this the linker adds one more section, `.rel.dyn`. It is a list of
all the places in the image that hold such an address, 17,961 of them on `qemu_arm`. The start-up code goes through the list
and adds `reloc off` to each address. Section 3.6 reads that code.

## The variables while U-Boot runs

Now the variable from the beginning. `md` can show its own variables. Start `qemu_arm` with `-m 1G` and begin with
`dp_last_length`, at the address from the map. If your map has other addresses, use those:

```
=> md.l 0x111b6c 1
00111b6c: 00000040                             @...
```

This address is in flash. It holds `0x40`, the value from the source. The same variable is also in U-Boot's copy in
RAM, `reloc off` further up, which is `0x7f6c6000` here:

```
=> md.l 0x7f7d7b6c 1
7f7d7b6c: 00000001                             ....
```

It is 1, because the last `md` showed one number. This is the variable that the running U-Boot uses. The one in flash
only gives it its first value.

Then `dp_last_addr` should be at `0x11b78c + 0x7f6c6000`, which is `0x7f7e178c`. Show some memory first, and then look
there:

```
=> md.l 0x40000000 4
40000000: edfe0dd0 00001000 40000000 841b0000  ...........@....
=> md.l 0x7f7e178c 1
7f7e178c: 40000010                             ...@
```

There it is. `0x40000010` is the first address after those 16 bytes, the one where the next `md` carries on. What is at
the address of this variable in flash?

```
=> md.l 0x11b78c 1
0011b78c: 00000017                             ....
```

It is neither zero nor an address that `md` has shown. A `.bss` variable is not in the image, so these bytes belong to
something else, to the list `.rel.dyn`. The two sections have the same address, `0x11b240`, and that is on purpose.
The part for `.bss` is near the end of the script:

```
$ grep -A5 OVERLAY build-qemu_arm/u-boot.lds
 .bss ADDR(.rel.dyn) (OVERLAY): {
  __bss_start = .;
  *(.bss*)
  . = ALIGN(4);
  __bss_end = .;
 }
```

`ADDR(.rel.dyn)` is the address of `.rel.dyn`, so `.bss` begins at the same place.
[Figure 2.3-2](#fig-run) shows why they do not get in each other's way.

<figure class="figure" id="fig-run" data-fig="run"><svg viewBox="0 0 770 330" role="img" aria-label="From the image in flash to the running U-Boot"><defs><marker id="ah-run" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="190" y="14" text-anchor="middle" class="tb">flash</text><text x="560" y="14" text-anchor="middle" class="tb">RAM</text><rect x="90" y="24" width="200" height="72" rx="0" class="ub"/><rect x="90" y="96" width="200" height="62" rx="0" class="ub"/><rect x="90" y="158" width="200" height="46" rx="0" class="ub"/><text x="190" y="57" text-anchor="middle" class="code">.text, .rodata</text><text x="190" y="74" text-anchor="middle" class="ts">code, constants</text><text x="190" y="122" text-anchor="middle" class="code">.data</text><text x="190" y="185" text-anchor="middle" class="code">__u_boot_list</text><text x="82" y="28" text-anchor="end" class="ts mono">0x0</text><text x="82" y="100" text-anchor="end" class="ts mono">0x111578</text><text x="82" y="162" text-anchor="end" class="ts mono">0x117b60</text><text x="82" y="208" text-anchor="end" class="ts mono">0x11b240</text><text x="82" y="304" text-anchor="end" class="ts mono">0x13e388</text><rect x="460" y="24" width="200" height="72" rx="0" class="ub"/><rect x="460" y="96" width="200" height="62" rx="0" class="ub"/><rect x="460" y="158" width="200" height="46" rx="0" class="ub"/><text x="560" y="57" text-anchor="middle" class="code">.text, .rodata</text><text x="560" y="74" text-anchor="middle" class="ts">code, constants</text><text x="560" y="122" text-anchor="middle" class="code">.data</text><text x="560" y="185" text-anchor="middle" class="code">__u_boot_list</text><text x="668" y="28" class="ts mono">0x7f6c6000</text><text x="668" y="100" class="ts mono">0x7f7d7578</text><text x="668" y="162" class="ts mono">0x7f7ddb60</text><text x="668" y="208" class="ts mono">0x7f7e1240</text><text x="668" y="266" class="ts mono">0x7f7eff0c</text><text x="190" y="142" text-anchor="middle" class="ts mono">dp_last_length = 0x40</text><text x="560" y="142" text-anchor="middle" class="ts mono">dp_last_length = 1</text><rect x="90" y="204" width="200" height="96" rx="0" class="mem"/><text x="190" y="256" text-anchor="middle" class="code">.rel.dyn</text><rect x="460" y="204" width="200" height="58" rx="0" class="mem"/><text x="560" y="228" text-anchor="middle" class="code">.bss</text><text x="560" y="248" text-anchor="middle" class="ts mono">dp_last_addr = 0x40000010</text><text x="560" y="280" text-anchor="middle" class="ts">zeros at first</text><path d="M290,90 L458,90" class="ln" marker-end="url(#ah-run)"/><circle cx="375" cy="90" r="9" class="step"/><text x="375" y="94" text-anchor="middle" class="stept">1</text><path d="M290,252 L335.0,252 L335.0,172 L458,172" class="ln" marker-end="url(#ah-run)"/><circle cx="395" cy="172" r="9" class="step"/><text x="395" y="176" text-anchor="middle" class="stept">2</text><circle cx="478" cy="224" r="9" class="step"/><text x="478" y="228" text-anchor="middle" class="stept">3</text></svg><figcaption><span class="fig-num">Figure 2.3-2.</span> From the image in flash to the running U-Boot.<ol><li>Copy everything in front of .rel.dyn to RAM.</li><li>Correct the addresses in the copy, with the list in .rel.dyn.</li><li>Clear .bss, which comes right after the copy.</li></ol></figcaption></figure>

U-Boot needs `.rel.dyn` only once, to correct the copy, and the list itself stays behind in flash. So in RAM the place
after the copy is free, and `.bss` can have it. The start-up code clears it just before it calls `board_init_r()`
([`crt0.S`](uboot:arch/arm/lib/crt0.S#L178-L199)).

Code that runs before that, such as `dram_init()`, has to do without these variables. If it reads a `.bss` variable, it gets
a piece of `.rel.dyn`. If it writes to one, it can damage the list. A `.data` variable has its value from the start, but
on a board that runs from flash the code cannot change it. The documentation of
[`board_init_f()`](uboot:doc/develop/init.rst#L40-L48), the function that runs everything before relocation, has a rule
for this: use only local variables and `gd`, a structure that Section 3.4 explains.

## Names for addresses

How does the start-up code know where `.bss` begins and ends? From the names in the linker script. This line computes
how much RAM U-Boot needs for itself, from its first byte to the end of `.bss`
([`board_f.c`](uboot:common/board_f.c#L265-L270)):

```c
	gd->mon_len = (ulong)__bss_end - (ulong)_start;
```

You will not find `__bss_end` in any C file. It comes from the line `__bss_end = .;` in the script above. It is only an
address, `0x129f0c` on `qemu_arm`, and there is no variable at that address. For this reason U-Boot declares it as an
array, `extern char __bss_end[];` ([`sections.h`](uboot:include/asm-generic/sections.h#L90-L98)). In C the name of an
array stands for its address. If it were declared as `extern ulong __bss_end;`, the same line would read four bytes at
`0x129f0c` and use whatever is there.

## Linker lists

One question is left: how does U-Boot get from the word `md` to `do_mem_md()`? It has a table of all its commands, 115
on `qemu_arm`, and compares your word with each name in it ([`find_cmd()`](uboot:common/command.c#L94-L134)). You could
write such a table by hand, in one file, with an `#ifdef` around each command that can be turned off. Everyone who adds
a command would then have to change that file as well. U-Boot has no such file. The linker builds the table.

`U_BOOT_CMD()` makes one entry of it. This is what the macro turns into for `md`, slightly shortened. To see the
original, let `make` build `cmd/mem.i`, which is `mem.c` as the compiler gets it:

```c
struct cmd_tbl _u_boot_list_2_cmd_2_md
	__attribute__((__aligned__(4)))
	__attribute__((__section__("__u_boot_list_2_cmd_2_md"))) = {
	"md", 3, cmd_always_repeatable, do_mem_md, "memory display", ...
};
```

It is a normal variable, a structure with the name of the command, the function to call and the help text. Only the
last line before the `{` is special. It takes the variable out of `.data` and puts it into a section of its own, named
after the list, `cmd`, and the command, `md`.

The script has one line for all these sections, `KEEP(*(SORT(__u_boot_list*)))`. `SORT` puts them in the order of their
names. The names of all commands begin in the same way, so their entries end up one after the other, each
28 bytes long. Structures of the same size with nothing between them are an array.
[Figure 2.3-3](#fig-list) shows how it comes together.

<figure class="figure" id="fig-list" data-fig="list"><svg viewBox="0 0 770 372" role="img" aria-label="How the linker builds the table of commands"><defs><marker id="ah-list" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="415" y="14" text-anchor="middle" class="code">__u_boot_list_2_...</text><rect x="330" y="26" width="170" height="28" rx="0" class="note"/><text x="415" y="44" text-anchor="middle" class="code">cmd_1</text><text x="510" y="44" class="ts mono">0x117bc0</text><text x="318" y="44" text-anchor="end" class="ts">empty, the start</text><rect x="330" y="54" width="170" height="28" rx="0" class="ub"/><text x="415" y="72" text-anchor="middle" class="code">cmd_2_base</text><text x="510" y="72" class="ts mono">0x117bc0</text><rect x="330" y="82" width="170" height="28" rx="0" class="ub"/><text x="415" y="100" text-anchor="middle" class="code">cmd_2_bdinfo</text><text x="510" y="100" class="ts mono">0x117bdc</text><rect x="330" y="110" width="170" height="28" rx="0" class="mem"/><text x="415" y="129" text-anchor="middle" class="ts">⋮</text><rect x="330" y="138" width="170" height="28" rx="0" class="ub"/><text x="415" y="156" text-anchor="middle" class="code">cmd_2_md</text><text x="510" y="156" class="ts mono">0x1182dc</text><rect x="330" y="166" width="170" height="28" rx="0" class="mem"/><text x="415" y="185" text-anchor="middle" class="ts">⋮</text><rect x="330" y="194" width="170" height="28" rx="0" class="ub"/><text x="415" y="212" text-anchor="middle" class="code">cmd_2_mw</text><text x="510" y="212" class="ts mono">0x1183a0</text><rect x="330" y="222" width="170" height="28" rx="0" class="mem"/><text x="415" y="241" text-anchor="middle" class="ts">⋮</text><rect x="330" y="250" width="170" height="28" rx="0" class="ub"/><text x="415" y="268" text-anchor="middle" class="code">cmd_2_version</text><text x="510" y="268" class="ts mono">0x1187e4</text><rect x="330" y="278" width="170" height="28" rx="0" class="mem"/><text x="415" y="297" text-anchor="middle" class="ts">⋮</text><rect x="330" y="306" width="170" height="28" rx="0" class="ub"/><text x="415" y="324" text-anchor="middle" class="code">cmd_2_wget</text><text x="510" y="324" class="ts mono">0x118838</text><rect x="330" y="334" width="170" height="28" rx="0" class="note"/><text x="415" y="352" text-anchor="middle" class="code">cmd_3</text><text x="510" y="352" class="ts mono">0x118854</text><text x="318" y="352" text-anchor="end" class="ts">empty, the end</text><rect x="0" y="64" width="214" height="46" rx="4" class="mem"/><text x="12" y="81" class="tb">cmd/bdinfo.c</text><text x="12" y="100" class="code">U_BOOT_CMD(bdinfo, ...)</text><path d="M214,96.0 L328,96.0" class="ln" marker-end="url(#ah-list)"/><rect x="0" y="120" width="214" height="102" rx="4" class="mem"/><text x="12" y="137" class="tb">cmd/mem.c</text><text x="12" y="156" class="code">U_BOOT_CMD(md, ...)</text><path d="M214,152.0 L328,152.0" class="ln" marker-end="url(#ah-list)"/><text x="12" y="212" class="code">U_BOOT_CMD(mw, ...)</text><path d="M214,208.0 L328,208.0" class="ln" marker-end="url(#ah-list)"/><rect x="0" y="232" width="214" height="46" rx="4" class="mem"/><text x="12" y="249" class="tb">cmd/version.c</text><text x="12" y="268" class="code">U_BOOT_CMD(version, ...)</text><path d="M214,264.0 L328,264.0" class="ln" marker-end="url(#ah-list)"/><path d="M600,68.0 L600,152.0" class="ln"/><path d="M600,140.0 L600,152.0" class="ln" marker-end="url(#ah-list)"/><text x="614" y="72" class="code">find_cmd()</text><text x="614" y="92" class="ts">compares</text><text x="614" y="109" class="ts">name after</text><text x="614" y="126" class="ts">name</text></svg><figcaption><span class="fig-num">Figure 2.3-3.</span> How the linker builds the table of commands.</figcaption></figure>

The figure also explains the `_2_` in the names. `cmd_1` and `cmd_3` are two empty sections. They sort before the first
entry and after the last one, so their addresses are the two ends of the array. C code gets them from
`ll_entry_start()` and `ll_entry_end()` ([`linker_lists.h`](uboot:include/linker_lists.h#L123-L172)).

`KEEP` is about `--gc-sections`, which drops everything that nothing uses. No code mentions `_u_boot_list_2_cmd_2_md`,
so without `KEEP` the linker would drop the entry, and `do_mem_md()` with it.

You can look at the entry of `md` too, in flash and in RAM:

```
=> md.l 0x1182dc 7
001182dc: 0010e54c 00000003 00034448 0001bffc  L.......HD......
001182ec: 000eb5f7 000eb606 00000000           ............
=> md.l 0x7f7de2dc 7
7f7de2dc: 7f7d454c 00000003 7f6fa448 7f6e1ffc  LE}.....H.o...n.
7f7de2ec: 7f7b15f7 7f7b1606 00000000           ..{...{.....
```

The fourth number is the function. In flash it is `0x1bffc`, the address of `do_mem_md()` in the map. In RAM it is
`0x7f6e1ffc`, the same function in the copy. The `3` is the most words that `md` takes. It is not an address, so it is not
in `.rel.dyn` and has stayed the same.

Drivers are found in the same way. `U_BOOT_DRIVER()` puts an entry into the list `driver`, which has 52 of them on
`qemu_arm`. This is why a new command or a new driver needs only its own file and a line in a Makefile.

:::note[On a real board]
SPL has a linker script of its own. On the Orange Pi PC it is
[`u-boot-spl.lds`](uboot:arch/arm/cpu/armv7/sunxi/u-boot-spl.lds#L16-L19), and it also says how much memory there is:
24,480 bytes of SRAM for code and data (`CONFIG_SPL_MAX_SIZE`), and a piece of DRAM for `.bss`. Your SPL takes 18,920
bytes. Let it read FAT file systems (`CONFIG_SPL_FS_FAT`) and optimize the code for speed
(`CONFIG_CC_OPTIMIZE_FOR_SPEED`), and it no longer fits:

```
...-ld.bfd: u-boot-spl section `.rodata' will not fit in region `.sram'
...-ld.bfd: region `.sram' overflowed by 2552 bytes
```

The build stops here, and that is what the size in the script is for. Without it you would find out from a board that
stays silent.
:::

:::tip[Key points]
- The compiler sorts code, constants and variables into sections. The linker script puts the sections of one kind
  together, in the order it lists them, and `u-boot.map` shows where each one went.
- `CONFIG_TEXT_BASE` is the address of the first byte of U-Boot. It has to be the place where U-Boot is when it starts.
- Variables that start at zero are in `.bss`. They take no room in `u-boot.bin` and exist only after relocation. Code
  that runs before relocation must not use them.
- `U_BOOT_CMD()` and `U_BOOT_DRIVER()` put one entry each into a section of its own. The linker sorts these sections by
  name, and the entries of a list become an array.
:::
