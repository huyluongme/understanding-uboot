---
title: Kbuild, its outputs and binman
description: How make finds the files to compile, links them into U-Boot, and turns the result into the files that go onto a board.
post: "2.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

This section follows the second `make` command, the one that compiles. It answers three questions: how a line
such as `obj-$(CONFIG_PL01X_SERIAL) += serial_pl01x.o` ends up as code in `u-boot.bin`, what the files at the top of a
build directory are and which one goes onto the board, and how the Orange Pi PC's two programs become one file
for the SD card. You need the `qemu_arm` and Orange Pi PC builds from
[Section 1.2](/understanding-uboot/intro/lab-setup/) and the `obj-y` lines from
[Section 2.1](/understanding-uboot/build-system/kconfig/#from-config-to-the-code). Every command runs from `u-boot/`.

## What make prints

Change one file and build again. `touch` gives the file a new date, so `make` takes it as changed:

```sh
touch drivers/serial/serial_pl01x.c
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
```

```
  CC      common/version.o
  CC      drivers/serial/serial_pl01x.o
  AR      common/built-in.a
  AR      drivers/serial/built-in.a
  AR      drivers/built-in.a
  ...
  LD      u-boot
  OBJCOPY u-boot.srec
  OBJCOPY u-boot-nodtb.bin
  SYM     u-boot.sym
  COPY    u-boot.bin
  ...
```

Each line is one command. The tag on the left says what kind of command it is, and the name after it is the file
the command writes:

| Tag | What the command does |
|---|---|
| `CC`, `AS` | compiles a C file or assembles an assembly file into an object file (`.o`) |
| `AR` | collects object files into an archive, `built-in.a` |
| `LD` | links object files into one program |
| `OBJCOPY` | copies a program into another format |
| `COPY`, `CAT` | copies a file, or joins files one after the other |
| `SYM` | writes the symbols of a program to a text file |
| `MKIMAGE` | puts a header in front of a file |
| `BINMAN` | puts several files together into one image |

`make` compiled the driver you touched and nothing else from `drivers/`. Then it made the two archives above the
driver again, and everything after them. `common/version.o` is compiled on every build, because it holds the date
and time that the banner prints ([`version.c`](uboot:common/version.c#L7-L10)). So `u-boot` is linked again
each time you run `make`, even when you changed nothing. The `...` above `LD` stands for a few test programs in
`lib/efi_selftest/`, which are also made again every time.

The short lines hide the real commands. `V=1` shows them, and naming an object file builds only that file:

```
$ make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- V=1 \
      drivers/serial/serial_pl01x.o
...
arm-linux-gnueabihf-gcc -Wp,-MMD,drivers/serial/.serial_pl01x.o.d
    -nostdinc ... -Os ... -ffunction-sections -fdata-sections ...
    -c -o drivers/serial/serial_pl01x.o ../drivers/serial/serial_pl01x.c
```

The whole line is 1,555 characters long. When a compiler flag does not seem to work, this is where to look.

## Kbuild and the obj-y lists

The Makefiles of U-Boot follow Kbuild, the build system of the Linux kernel. Kbuild has a `Makefile` in each
directory, and each of them lists only the files of its own directory.
[Figure 2.2-1](#fig-descend) follows the PL011 serial driver of `qemu_arm` from the top of the tree down to its source
file, and the object file back up to `u-boot`.

<figure class="figure" id="fig-descend" data-fig="descend"><svg viewBox="0 0 770 352" role="img" aria-label="From the top-level Makefile to one file, and back up to u-boot"><defs><marker id="ah-descend" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="0" width="430" height="56" rx="4" class="mem"/><text x="14" y="22" class="tb">Makefile</text><text x="14" y="44" class="code">libs-y += drivers/</text><rect x="0" y="96" width="430" height="56" rx="4" class="mem"/><text x="14" y="118" class="tb">drivers/Makefile</text><text x="14" y="140" class="code">obj-$(CONFIG_$(PHASE_)SERIAL) += serial/</text><rect x="0" y="192" width="430" height="56" rx="4" class="mem"/><text x="14" y="214" class="tb">drivers/serial/Makefile</text><text x="14" y="236" class="code">obj-$(CONFIG_PL01X_SERIAL) += serial_pl01x.o</text><path d="M60,56 L60,94" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="80" class="ts">goes into drivers/</text><path d="M60,152 L60,190" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="176" class="ts">goes into serial/</text><path d="M60,248 L60,294" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="276" class="ts">names the file</text><rect x="0" y="296" width="430" height="50" rx="4" class="mem"/><text x="215" y="319" text-anchor="middle" class="t">drivers/serial/serial_pl01x.c</text><text x="215" y="335" text-anchor="middle" class="ts">the source file</text><path d="M430,321 L518,321" class="ln" marker-end="url(#ah-descend)"/><text x="475" y="314" text-anchor="middle" class="tb">CC</text><rect x="520" y="296" width="250" height="50" rx="4" class="ub"/><text x="645" y="326" text-anchor="middle" class="t">drivers/serial/serial_pl01x.o</text><rect x="520" y="192" width="250" height="56" rx="4" class="ub"/><text x="645" y="225" text-anchor="middle" class="t">drivers/serial/built-in.a</text><rect x="520" y="96" width="250" height="56" rx="4" class="ub"/><text x="645" y="129" text-anchor="middle" class="t">drivers/built-in.a</text><rect x="520" y="0" width="250" height="56" rx="4" class="ub"/><text x="645" y="26" text-anchor="middle" class="t">u-boot</text><text x="645" y="42" text-anchor="middle" class="ts">with the other archives</text><path d="M645.0,296 L645.0,250" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="277" class="tb">AR</text><path d="M645.0,192 L645.0,154" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="177" class="tb">AR</text><path d="M645.0,96 L645.0,58" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="81" class="tb">LD</text></svg><figcaption><span class="fig-num">Figure 2.2-1.</span> From the top-level Makefile to one file, and back up to u-boot.</figcaption></figure>

The top-level `Makefile` starts with a list of directories, `libs-y`
([`Makefile`](uboot:Makefile#L1090-L1124)). For each one, `make` runs
[`scripts/Makefile.build`](uboot:Makefile#L2212-L2214), which reads the `Makefile` of that directory and goes
through its `obj-y` list. An entry that ends in `.o` is a file to compile. An entry that ends in `/` is a
subdirectory, and `make` goes into it and does the same there
([`Makefile.lib`](uboot:scripts/Makefile.lib#L24-L25)).

So the setting has to be on at every level. `CONFIG_SERIAL` lets `make` into `drivers/serial/`
([`drivers/Makefile`](uboot:drivers/Makefile#L37)), and `CONFIG_PL01X_SERIAL` picks the one file there
([`drivers/serial/Makefile`](uboot:drivers/serial/Makefile#L12)). To add a file of your own to the build, add one
line to the `Makefile` of its directory, next to the others, with the setting that should turn it on. A new
directory needs one line in the `Makefile` of the directory above it, ending in `/`.

On the way back up, each directory collects its object files into one archive, `built-in.a`
([`Makefile.build`](uboot:scripts/Makefile.build#L382-L388)):

```
$ ar t build-qemu_arm/cmd/built-in.a | head -3
build-qemu_arm/cmd/boot.o
build-qemu_arm/cmd/bootm.o
build-qemu_arm/cmd/help.o
$ ar t build-qemu_arm/cmd/built-in.a | wc -l
61
```

All 61 object files that `qemu_arm` builds in `cmd/` are in this list. The archive itself is only 9,668 bytes, because
it holds the names of the object files and not their contents. `drivers/built-in.a` names the object files of all its
subdirectories, so the linker gets one archive for each directory in `libs-y`.

## Linking u-boot

The `LD u-boot` line runs the linker with the archives of all the top directories. Its full command is saved in
`build-qemu_arm/.u-boot.cmd`. Shortened, it reads:

```
arm-linux-gnueabihf-ld ... --gc-sections ... -o u-boot -T u-boot.lds
    arch/arm/cpu/armv7/start.o --whole-archive arch/arm/cpu/built-in.a ...
    cmd/built-in.a common/built-in.a drivers/built-in.a ...
    --no-whole-archive ... -Map u-boot.map
```

`start.o`, the start-up code of Armv7 CPUs, is named on its own before the archives
([`arch/arm/Makefile`](uboot:arch/arm/Makefile#L110)), because the linker script places its code near the start of
the image. `-T u-boot.lds` names that script, which decides where each part of the program goes in memory.
Section 2.3 explains it, and Section 3.3 the start-up code.

The flags `--whole-archive` and `--gc-sections` decide what gets into U-Boot. [Figure 2.2-2](#fig-gc) shows what they do with
`cmd/bdinfo.o`, the object file of the `bdinfo` command.

<figure class="figure" id="fig-gc" data-fig="gc"><svg viewBox="0 0 770 278" role="img" aria-label="What the linker does with cmd/bdinfo.o"><defs><marker id="ah-gc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="14" class="tb">cmd/built-in.a</text><rect x="0" y="26" width="140" height="202" rx="4" class="mem"/><rect x="8" y="36" width="124" height="28" rx="4" class="mem"/><text x="70" y="54" text-anchor="middle" class="code">boot.o</text><text x="70" y="90" text-anchor="middle" class="ts">⋮</text><rect x="8" y="113" width="124" height="28" rx="4" class="ub"/><text x="70" y="131" text-anchor="middle" class="code">bdinfo.o</text><text x="70" y="167" text-anchor="middle" class="ts">⋮</text><text x="70" y="212" text-anchor="middle" class="ts">61 object files</text><path d="M140,127 L262,127" class="ln" marker-end="url(#ah-gc)"/><text x="198" y="117" text-anchor="middle" class="code">--whole-archive</text><text x="198" y="145" text-anchor="middle" class="ts">takes every file</text><text x="264" y="14" class="tb">cmd/bdinfo.o</text><rect x="264" y="26" width="190" height="202" rx="4" class="mem"/><rect x="272" y="33" width="174" height="28" rx="4" class="ub"/><text x="359" y="51" text-anchor="middle" class="code">do_bdinfo()</text><rect x="272" y="63" width="174" height="28" rx="4" class="ub"/><text x="359" y="81" text-anchor="middle" class="code">bdinfo_print_num_l()</text><rect x="272" y="93" width="174" height="28" rx="4" class="ub"/><text x="359" y="111" text-anchor="middle" class="code">bdinfo_print_num_ll()</text><rect x="272" y="133" width="174" height="28" rx="4" class="note"/><text x="359" y="151" text-anchor="middle" class="code">bdinfo_print_size()</text><rect x="272" y="163" width="174" height="28" rx="4" class="note"/><text x="359" y="181" text-anchor="middle" class="code">bdinfo_print_str()</text><rect x="272" y="193" width="174" height="28" rx="4" class="note"/><text x="359" y="211" text-anchor="middle" class="code">bdinfo_print_mhz()</text><text x="580" y="14" class="tb">u-boot</text><rect x="580" y="26" width="190" height="102" rx="4" class="mem"/><rect x="588" y="33" width="174" height="28" rx="4" class="ub"/><text x="675" y="51" text-anchor="middle" class="code">do_bdinfo()</text><rect x="588" y="63" width="174" height="28" rx="4" class="ub"/><text x="675" y="81" text-anchor="middle" class="code">bdinfo_print_num_l()</text><rect x="588" y="93" width="174" height="28" rx="4" class="ub"/><text x="675" y="111" text-anchor="middle" class="code">bdinfo_print_num_ll()</text><text x="580" y="164" class="tb">thrown out</text><rect x="580" y="174" width="190" height="102" rx="4" class="note"/><rect x="588" y="181" width="174" height="28" rx="4" class="note"/><text x="675" y="199" text-anchor="middle" class="code">bdinfo_print_size()</text><rect x="588" y="211" width="174" height="28" rx="4" class="note"/><text x="675" y="229" text-anchor="middle" class="code">bdinfo_print_str()</text><rect x="588" y="241" width="174" height="28" rx="4" class="note"/><text x="675" y="259" text-anchor="middle" class="code">bdinfo_print_mhz()</text><path d="M454,77 L578,77" class="ln" marker-end="url(#ah-gc)"/><text x="513" y="67" text-anchor="middle" class="code">--gc-sections</text><text x="513" y="95" text-anchor="middle" class="ts">used</text><path d="M454,177 L517.0,177 L517.0,225 L578,225" class="ln dash" marker-end="url(#ah-gc)"/><text x="513" y="169" text-anchor="middle" class="ts">not used</text></svg><figcaption><span class="fig-num">Figure 2.2-2.</span> What the linker does with cmd/bdinfo.o.</figcaption></figure>

A linker does not normally take every object file from an archive. It takes only the files with a function or a variable
that the code it already has needs. U-Boot would lose most of its commands that way. It looks up a command in a list, and no
code in the `qemu_arm` build calls `do_bdinfo()`, the function that runs `bdinfo`, by name. The linker would see no need for
`cmd/bdinfo.o` and leave it in the archive. Linked like this, `qemu_arm` has only 13 of its 115 commands. `--whole-archive`
tells the linker to take every object file in the archives, even those that nothing seems to need.

Now there is too much. `cmd/bdinfo.o` has six functions, and `qemu_arm` uses only three. `--gc-sections` throws out the other
three. It can throw out single functions because the flag `-ffunction-sections` in the compile line puts each function into a
piece of its own in the object file, named `.text.` plus the name of the function
([`arch/arm/config.mk`](uboot:arch/arm/config.mk#L16-L21)). So a function can be compiled and still be missing from
`u-boot.bin`.

Why is `do_bdinfo()` not thrown out, if no code calls it by name? The linker script says that the list of commands has to be
kept, and the list points to `do_bdinfo()`. Section 2.3 explains how it works.

To find out whether a function is in U-Boot, look for it in `u-boot.map`, the map that the linker writes along with `u-boot`.
The file has 33,870 lines, and you need to know two of its parts:

- The part that begins with `Discarded input sections` lists what the linker threw out.
- The part that begins with `Linker script and memory map` lists what it kept, in the order of the addresses.

This command looks for those two lines and for two functions of `cmd/bdinfo.c`. `-n` prints the line numbers, and `-A1` one
more line after each match:

```
$ grep -A1 -nE '^Discarded|^Linker|^ .text.(bdinfo_print_size|do_bdinfo)$' \
      build-qemu_arm/u-boot.map
573:Discarded input sections
574-
--
1160: .text.bdinfo_print_size
1161-                0x00000000       0x34 cmd/bdinfo.o
--
3956:Linker script and memory map
3957-
--
5435: .text.do_bdinfo
5436-                0x00014c38      0x390 cmd/bdinfo.o
```

`bdinfo_print_size()` is on line 1160, in the first part, so it was thrown out. The linker did not put it anywhere and writes
0 as its address. Only code for the MicroBlaze CPU calls it. `do_bdinfo()` is on line 5435, in the second part, so it is in
U-Boot. It is at the address `0x14c38` and `0x390` bytes long.

## The files in the build directory

The link leaves `u-boot`, an ELF (Executable and Linkable Format) file. A board cannot run this file as it is. `qemu_arm`
starts with the instruction in the first bytes of its flash, but an ELF file begins with a header:

```
$ xxd -l 16 build-qemu_arm/u-boot
00000000: 7f45 4c46 0101 0100 0000 0000 0000 0000  .ELF............
```

The CPU does not know what a header is and would run these bytes like any other instructions. You can try it: start QEMU with
`-bios build-qemu_arm/u-boot`. Nothing appears on the screen.

The code and the data of U-Boot come after the header. [Figure 2.2-3](#fig-elf) shows what is in the ELF file and which part
`OBJCOPY` takes.

<figure class="figure" id="fig-elf" data-fig="elf"><svg viewBox="0 0 770 212" role="img" aria-label="The ELF file of qemu_arm, and the part that OBJCOPY takes"><defs><marker id="ah-elf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="60" y="14" class="tb">u-boot, 8,582,640 bytes</text><rect x="60" y="26" width="66" height="56" rx="4" class="mem"/><text x="93" y="52" text-anchor="middle" class="t">header</text><text x="93" y="68" text-anchor="middle" class="ts">.ELF</text><rect x="126" y="26" width="150" height="56" rx="4" class="ub"/><text x="201" y="52" text-anchor="middle" class="t">code and data</text><text x="201" y="68" text-anchor="middle" class="ts">1,303,432 bytes</text><rect x="276" y="26" width="384" height="56" rx="4" class="mem"/><text x="468" y="52" text-anchor="middle" class="t">debug information</text><text x="468" y="68" text-anchor="middle" class="ts">6,840,900 bytes</text><rect x="660" y="26" width="110" height="56" rx="4" class="mem"/><text x="715" y="52" text-anchor="middle" class="t">symbols</text><text x="715" y="68" text-anchor="middle" class="ts">310,804 bytes</text><text x="523" y="102" text-anchor="middle" class="ts">only for tools on your PC</text><path d="M201.0,82 L201.0,148" class="ln" marker-end="url(#ah-elf)"/><text x="211" y="121" class="tb">OBJCOPY</text><rect x="126" y="150" width="150" height="56" rx="4" class="ub"/><text x="201" y="176" text-anchor="middle" class="t">code and data</text><text x="201" y="192" text-anchor="middle" class="ts">1,303,432 bytes</text><text x="290" y="174" class="tb">u-boot-nodtb.bin</text><text x="290" y="192" class="ts">begins with the first instruction of U-Boot</text><text x="0" y="59" class="tb">CPU</text><path d="M32,54.0 L58,54.0" class="ln dash" marker-end="url(#ah-elf)"/><text x="66" y="183" class="tb">CPU</text><path d="M98,178.0 L124,178.0" class="ln" marker-end="url(#ah-elf)"/></svg><figcaption><span class="fig-num">Figure 2.2-3.</span> The ELF file of qemu_arm, and the part that OBJCOPY takes.</figcaption></figure>

`OBJCOPY` copies only the code and the data to `u-boot-nodtb.bin` ([`Makefile`](uboot:Makefile#L1645-L1647)). The new file
begins with the first instruction of U-Boot, so the board can run it, and it is only 15% of the size of the ELF file. Most of
the ELF file is debug information, which GDB needs to know which line of code belongs to an address. The board never uses it.

The next step depends on where U-Boot finds its device tree. [Figure 2.2-4](#fig-outputs) shows it for both builds.

<figure class="figure" id="fig-outputs" data-fig="outputs"><svg viewBox="0 0 770 300" role="img" aria-label="From the ELF file to u-boot.bin"><defs><marker id="ah-outputs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="18" class="tb">qemu_arm</text><rect x="0" y="26" width="196" height="50" rx="4" class="mem"/><text x="98" y="49" text-anchor="middle" class="t">u-boot</text><text x="98" y="65" text-anchor="middle" class="ts">ELF, 8,582,640 bytes</text><rect x="287" y="26" width="196" height="50" rx="4" class="ub"/><text x="385" y="49" text-anchor="middle" class="t">u-boot-nodtb.bin</text><text x="385" y="65" text-anchor="middle" class="ts">1,303,432 bytes</text><path d="M196,51.0 L285,51.0" class="ln" marker-end="url(#ah-outputs)"/><text x="241.5" y="43" text-anchor="middle" class="ts">OBJCOPY</text><rect x="574" y="26" width="196" height="50" rx="4" class="ub"/><text x="672" y="49" text-anchor="middle" class="t">u-boot.bin</text><text x="672" y="65" text-anchor="middle" class="ts">1,303,432 bytes</text><path d="M483,51.0 L572,51.0" class="ln" marker-end="url(#ah-outputs)"/><text x="528.5" y="43" text-anchor="middle" class="ts">COPY</text><text x="672" y="98" text-anchor="middle" class="ts">QEMU gives the device tree</text><text x="0" y="142" class="tb">Orange Pi PC</text><rect x="0" y="150" width="196" height="50" rx="4" class="mem"/><text x="98" y="173" text-anchor="middle" class="t">u-boot</text><text x="98" y="189" text-anchor="middle" class="ts">ELF, 5,701,956 bytes</text><rect x="287" y="150" width="196" height="50" rx="4" class="ub"/><text x="385" y="173" text-anchor="middle" class="t">u-boot-nodtb.bin</text><text x="385" y="189" text-anchor="middle" class="ts">509,360 bytes</text><path d="M196,175.0 L285,175.0" class="ln" marker-end="url(#ah-outputs)"/><text x="241.5" y="167" text-anchor="middle" class="ts">OBJCOPY</text><rect x="574" y="150" width="196" height="50" rx="4" class="ub"/><text x="672" y="173" text-anchor="middle" class="t">u-boot.bin</text><text x="672" y="189" text-anchor="middle" class="ts">539,664 bytes</text><path d="M483,175.0 L572,175.0" class="ln" marker-end="url(#ah-outputs)"/><text x="528.5" y="167" text-anchor="middle" class="ts">CAT, COPY</text><rect x="327" y="230" width="196" height="44" rx="4" class="ub"/><text x="425" y="250" text-anchor="middle" class="t">u-boot.dtb</text><text x="425" y="266" text-anchor="middle" class="ts">30,304 bytes</text><path d="M523,252 L528.5,252" class="ln"/><path d="M528.5,252 L528.5,179.0" class="ln" marker-end="url(#ah-outputs)"/><text x="425" y="292" text-anchor="middle" class="ts">the board's device tree</text></svg><figcaption><span class="fig-num">Figure 2.2-4.</span> From the ELF file to u-boot.bin.</figcaption></figure>

QEMU gives `qemu_arm` a device tree in RAM, so `u-boot.bin` is a plain copy of `u-boot-nodtb.bin`. The Orange Pi PC
brings its own. `CAT` appends `u-boot.dtb` to the code, and `u-boot.bin` is the result
([`Makefile`](uboot:Makefile#L1505-L1521)):

```
$ wc -c build-orangepi_pc/u-boot-nodtb.bin build-orangepi_pc/u-boot.dtb \
      build-orangepi_pc/u-boot.bin
 509360 build-orangepi_pc/u-boot-nodtb.bin
  30304 build-orangepi_pc/u-boot.dtb
 539664 build-orangepi_pc/u-boot.bin
...
```

The first two sizes add up to the third. Chapter 4 explains how U-Boot finds the device tree after its code.

The other files at the top of the build directory are for people and tools:

| File | What it is |
|---|---|
| `u-boot` | the ELF file. GDB, `addr2line` and `objdump` read it |
| `u-boot.map` | the link map: where every function and variable went, and what was dropped |
| `System.map` | the symbols of `u-boot` sorted by address, one per line |
| `u-boot.sym` | the symbol table of `u-boot` as `objdump -t` prints it |
| `u-boot.srec` | the code of `u-boot` as text (Motorola S-records), for loaders that ask for this format |
| `u-boot.cfg` | every setting of the build as a `#define CONFIG_...` line, in one file |
| `u-boot.lds` | the linker script the link used |

## The SPL pass

The Orange Pi PC needs a second program, SPL. Its pass starts from one rule in the top-level `Makefile`, which
runs [`make obj=spl -f scripts/Makefile.xpl`](uboot:Makefile#L2447-L2448). `Makefile.xpl` sets `PHASE_` to `SPL_`
([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L63-L64)), so that every `$(PHASE_)` in the Makefiles picks the SPL
settings, and it has its own, shorter list of top directories
([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L114-L135)). The Makefiles in the directories are the same ones. Every
file of this pass goes into `spl/`:

```
  CC      spl/drivers/serial/serial_ns16550.o
  ...
  AR      spl/drivers/serial/built-in.a
  ...
  LD      spl/u-boot-spl
  OBJCOPY spl/u-boot-spl-nodtb.bin
  SYM     spl/u-boot-spl.sym
  COPY    spl/u-boot-spl.bin
  MKIMAGE spl/sunxi-spl.bin
```

`spl/u-boot-spl.bin` is 18,920 bytes, against 539,664 for U-Boot proper. The steps are the ones you
saw for `qemu_arm`, with one more at the end, `MKIMAGE`.

## Headers for the BootROM and for SPL

`MKIMAGE` runs `tools/mkimage`, a program built for your PC, which puts a header in front of a file. The Orange Pi
PC's build uses it for both programs, because the code that loads each of them reads a header first.

The BootROM of the Allwinner H3 loads SPL only if SPL starts with a header that it knows. Look at the first bytes of
`sunxi-spl.bin`:

```
$ xxd -l 48 build-orangepi_pc/spl/sunxi-spl.bin
00000000: 1600 00ea 6547 4f4e 2e42 5430 441c f503  ....eGON.BT0D...
00000010: 0060 0000 5350 4c02 0000 0000 0000 0000  .`..SPL.........
00000020: 2c00 0000 0000 0000 0000 0000 7375 6e38  ,...........sun8
```

`eGON.BT0` is the mark the BootROM looks for, and the header also holds a checksum and the length of SPL. `mkimage`
writes this header and pads the file to a multiple of 8 KiB, so 18,920 bytes become 24,576
([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L444-L457)).

U-Boot proper gets a header too, for SPL to read. `mkimage -l` prints it:

```
$ build-orangepi_pc/tools/mkimage -l build-orangepi_pc/u-boot.img
Image Name:   U-Boot 2026.10 for sunxi board
Created:      Mon Dec 21 20:32:04 2026
Image Type:   ARM U-Boot Firmware (uncompressed)
Data Size:    539664 Bytes = 527.02 KiB = 0.51 MiB
Load Address: 4a000000
Entry Point:  4a000000
```

The header is 64 bytes long, and the size of `u-boot.img` is 539,728, which is `u-boot.bin` plus these 64 bytes. SPL
reads `Load Address` to know where in DRAM to copy U-Boot proper, `Data Size` to know how much, and `Entry Point` to
know where to jump ([`spl_legacy.c`](uboot:common/spl/spl_legacy.c#L35-L63)). The address is `CONFIG_TEXT_BASE`,
the address U-Boot proper was linked for.

## binman

Near the end of the Orange Pi PC's build there is the line `BINMAN .binman_stamp`. Binman is a tool of U-Boot, written in Python,
that puts the files of a build together into the image you write to the board. It makes
`u-boot-sunxi-with-spl.bin`, the file that [Section 1.2](/understanding-uboot/intro/lab-setup/#orange-pi-pc-on-qemu)
writes into `sd.img`. [Figure 2.2-5](#fig-pipeline) shows the whole Orange Pi PC build, from the two passes to this
file.

<figure class="figure" id="fig-pipeline" data-fig="pipeline"><svg viewBox="0 0 770 392" role="img" aria-label="The Orange Pi PC build, from two passes to one image"><defs><marker id="ah-pipeline" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="40" y="0" width="320" height="48" rx="4" class="mem"/><text x="200" y="22" text-anchor="middle" class="t">SPL pass</text><text x="200" y="38" text-anchor="middle" class="ts">files in spl/</text><path d="M200.0,48 L200.0,86" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="72" class="ts">LD, OBJCOPY</text><rect x="40" y="88" width="320" height="48" rx="4" class="ub"/><text x="200" y="110" text-anchor="middle" class="t">spl/u-boot-spl.bin</text><text x="200" y="126" text-anchor="middle" class="ts">18,920 bytes</text><path d="M200.0,136 L200.0,186" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="156" class="ts">mkimage: eGON header,</text><text x="210" y="172" class="ts">read by the BootROM</text><rect x="40" y="188" width="320" height="48" rx="4" class="ub"/><text x="200" y="210" text-anchor="middle" class="t">spl/sunxi-spl.bin</text><text x="200" y="226" text-anchor="middle" class="ts">24,576 bytes</text><rect x="410" y="0" width="320" height="48" rx="4" class="mem"/><text x="570" y="22" text-anchor="middle" class="t">U-Boot proper pass</text><text x="570" y="38" text-anchor="middle" class="ts">files at the top</text><path d="M570.0,48 L570.0,86" class="ln" marker-end="url(#ah-pipeline)"/><text x="580" y="72" class="ts">LD, OBJCOPY, CAT</text><rect x="410" y="88" width="320" height="48" rx="4" class="ub"/><text x="570" y="110" text-anchor="middle" class="t">u-boot.bin</text><text x="570" y="126" text-anchor="middle" class="ts">539,664 bytes</text><path d="M570.0,136 L570.0,186" class="ln" marker-end="url(#ah-pipeline)"/><text x="580" y="156" class="ts">mkimage: 64-byte header,</text><text x="580" y="172" class="ts">read by SPL</text><rect x="410" y="188" width="320" height="48" rx="4" class="ub"/><text x="570" y="210" text-anchor="middle" class="t">u-boot.img</text><text x="570" y="226" text-anchor="middle" class="ts">539,728 bytes</text><rect x="40" y="300" width="210" height="40" rx="4" class="ub"/><text x="145" y="325" text-anchor="middle" class="t">sunxi-spl.bin</text><rect x="250" y="300" width="80" height="40" rx="4" class="note"/><text x="290" y="325" text-anchor="middle" class="t">0xff</text><rect x="330" y="300" width="400" height="40" rx="4" class="ub"/><text x="530" y="325" text-anchor="middle" class="t">u-boot.img</text><text x="40" y="356" text-anchor="middle" class="ts mono">0</text><text x="250" y="356" text-anchor="middle" class="ts mono">0x6000</text><text x="330" y="356" text-anchor="middle" class="ts mono">0x8000</text><text x="730" y="356" text-anchor="middle" class="ts mono">0x8bc50</text><text x="385" y="382" text-anchor="middle" class="tb">u-boot-sunxi-with-spl.bin, 572,496 bytes</text><path d="M200.0,236 L200.0,298" class="ln" marker-end="url(#ah-pipeline)"/><path d="M570.0,236 L570.0,266 L530.0,266" class="ln"/><path d="M530.0,266 L530.0,298" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="272" class="tb">binman</text></svg><figcaption><span class="fig-num">Figure 2.2-5.</span> The Orange Pi PC build, from two passes to one image.</figcaption></figure>

Binman does not take its instructions from a Makefile. It reads them from the board's device tree, which holds a
description of the image. For all Allwinner boards the description is in
[`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L29-L41), and on a 32-bit board it says: make a file
called `u-boot-sunxi-with-spl.bin`, fill any gaps with `0xff`, put `spl/sunxi-spl.bin` first and give it at least
`0x8000` bytes, then put `u-boot.img` after it. Binman writes a map of each image it makes:

```
$ cat build-orangepi_pc/u-boot-sunxi-with-spl.map
ImagePos    Offset      Size  Name
00000000  00000000  0008bc50  u-boot-sunxi-with-spl
00000000   00000000  00008000  blob
00008000   00008000  00083c50  u-boot-img
```

SPL takes the first 32 KiB, padding included, and `u-boot.img` starts at `0x8000`. The number is not binman's
choice. SPL looks for U-Boot proper at a sector that `.config` gives:

```
$ grep -E 'RAW_MODE_U_BOOT_(SECTOR|DATA_PART_OFFSET)=' \
      build-orangepi_pc/.config
CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_SECTOR=0x40
CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_DATA_PART_OFFSET=0x10
```

SPL adds the two ([`spl_mmc.c`](uboot:common/spl/spl_mmc.c#L424-L429)): sector `0x50` of 512 bytes, which is
40 KiB into the card. SPL itself starts 8 KiB in, so U-Boot proper has to be 32 KiB after it. If you change the
setting, change the description too: it has the number written into it as `0x8000`.

Without binman, each board needs its own Makefile rules or its own written steps to put its image together.
Binman keeps building and packing apart, and it describes every board's image in the same way
([`binman.rst`](uboot:tools/binman/binman.rst#L54-L74)). Some images need files that U-Boot does not build, such as
firmware from another project, and binman takes those in the same way as the files of the build.

:::note[When binman is missing a file]
64-bit Allwinner chips need TF-A (Trusted Firmware-A), which you build on its own and pass to `make` with
`BL31=<path>/bl31.bin`. Build `orangepi_pc2_defconfig` with `CROSS_COMPILE=aarch64-linux-gnu-` and leave `BL31`
out, and binman says:

```
Image '...' is missing external blobs and is non-functional: atf-bl31
...
Some images are invalid
make[1]: *** [.../Makefile:1410: .binman_stamp] Error 103
```

`make` fails, but `u-boot-sunxi-with-spl.bin` is still written, with a fake `bl31.bin` in it
([`Makefile`](uboot:Makefile#L1682-L1690)). That image does not boot. If a build script only checks that the file
exists, it will not notice.
:::

:::tip[Key points]
- Kbuild goes down the directories through the `obj-y` lists: `.o` entries are files to compile, `/` entries are
  directories to go into. Each directory collects its object files into `built-in.a`.
- The linker takes every object file and then throws out the functions that nothing uses. In `u-boot.map` those are in the
  part `Discarded input sections`. What was kept is in the part `Linker script and memory map`, with its address.
- `u-boot` is the ELF file for GDB. `u-boot.bin` is what goes onto the board, with the device tree appended when
  the board brings its own.
- The SPL pass builds the same tree into `spl/`. `mkimage` adds the header that the BootROM or SPL reads, and binman
  puts the pieces together into one image, as the device tree describes it.
:::
