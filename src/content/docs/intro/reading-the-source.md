---
title: Finding your way around the source
description: How the U-Boot tree is laid out, which parts one board's build uses, and how to find the code behind a log line, a command or a device.
post: "1.4"
uboot_version: v2026.10
sidebar:
  order: 4
---

[Section 1.3](/understanding-uboot/intro/first-boot/) read the boot log and linked to the code behind some of its lines. This section shows
how the source tree is laid out, which parts of it one board's build uses, and how to find the code
behind a log line, a command or a device on your own. You need the `u-boot/` directory and the
builds from [Section 1.2](/understanding-uboot/intro/lab-setup/), and every command here runs from
`u-boot/`.

## The top level

[Figure 1.4-1](#fig-top) groups the directories at the top of `u-boot/` by which boards use them.

<figure class="figure" id="fig-top" data-fig="top"><svg viewBox="0 0 770 418" role="img" aria-label="The top level of the source tree"><defs><marker id="ah-top" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="10" width="240" height="190" rx="4" class="mem"/><text x="20" y="28" class="ts">one of each is picked for a board</text><rect x="22" y="40" width="216" height="44" rx="4" class="ub"/><text x="130" y="60" text-anchor="middle" class="t mono">arch/</text><text x="130" y="76" text-anchor="middle" class="ts">12 CPU architectures</text><rect x="22" y="92" width="216" height="44" rx="4" class="ub"/><text x="130" y="112" text-anchor="middle" class="t mono">board/</text><text x="130" y="128" text-anchor="middle" class="ts">code for a board or family</text><rect x="22" y="144" width="216" height="44" rx="4" class="ub"/><text x="130" y="164" text-anchor="middle" class="t mono">configs/</text><text x="130" y="180" text-anchor="middle" class="ts">1534 defconfigs</text><rect x="265" y="10" width="495" height="294" rx="4" class="mem"/><text x="275" y="28" class="ts">shared by every board</text><rect x="277" y="40" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="60" text-anchor="middle" class="t mono">common/</text><text x="391.5" y="76" text-anchor="middle" class="ts">start-up, console, autoboot</text><rect x="277" y="92" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="112" text-anchor="middle" class="t mono">boot/</text><text x="391.5" y="128" text-anchor="middle" class="ts">booting an OS</text><rect x="277" y="144" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="164" text-anchor="middle" class="t mono">cmd/</text><text x="391.5" y="180" text-anchor="middle" class="ts">the commands</text><rect x="277" y="196" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="216" text-anchor="middle" class="t mono">env/</text><text x="391.5" y="232" text-anchor="middle" class="ts">the environment</text><rect x="277" y="248" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="268" text-anchor="middle" class="t mono">drivers/</text><text x="391.5" y="284" text-anchor="middle" class="ts">device drivers</text><rect x="518" y="40" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="60" text-anchor="middle" class="t mono">fs/, disk/</text><text x="632.5" y="76" text-anchor="middle" class="ts">filesystems, partitions</text><rect x="518" y="92" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="112" text-anchor="middle" class="t mono">net/</text><text x="632.5" y="128" text-anchor="middle" class="ts">the network stack</text><rect x="518" y="144" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="164" text-anchor="middle" class="t mono">lib/</text><text x="632.5" y="180" text-anchor="middle" class="ts">library code</text><rect x="518" y="196" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="216" text-anchor="middle" class="t mono">include/</text><text x="632.5" y="232" text-anchor="middle" class="ts">header files</text><rect x="518" y="248" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="268" text-anchor="middle" class="t mono">dts/</text><text x="632.5" y="284" text-anchor="middle" class="ts">device tree build, dts/upstream/</text><rect x="10" y="320" width="750" height="86" rx="4" class="note"/><text x="20" y="338" class="ts">not part of u-boot.bin</text><rect x="22" y="350" width="172" height="44" rx="4" class="mem"/><text x="108" y="370" text-anchor="middle" class="t mono">doc/</text><text x="108" y="386" text-anchor="middle" class="ts">documentation</text><rect x="206" y="350" width="172" height="44" rx="4" class="mem"/><text x="292" y="370" text-anchor="middle" class="t mono">test/</text><text x="292" y="386" text-anchor="middle" class="ts">tests</text><rect x="390" y="350" width="172" height="44" rx="4" class="mem"/><text x="476" y="370" text-anchor="middle" class="t mono">tools/</text><text x="476" y="386" text-anchor="middle" class="ts">host programs</text><rect x="574" y="350" width="172" height="44" rx="4" class="mem"/><text x="660" y="370" text-anchor="middle" class="t mono">scripts/</text><text x="660" y="386" text-anchor="middle" class="ts">build scripts</text></svg><figcaption><span class="fig-num">Figure 1.4-1.</span> The top level of the source tree.</figcaption></figure>

Most of the tree is shared by every board. The code behind almost everything in
the boot log and at the prompt lives there. The start-up steps and the
countdown are in `common/`, `bootflow` and the rest of standard boot are in `boot/`, `md` and
`printenv` are in `cmd/`, and the environment is in `env/`. `drivers/` has one subdirectory for
each kind of device, such as `drivers/serial/` and `drivers/usb/`.

The three directories on the left hold many alternatives, and a build takes one from each: one
CPU architecture from `arch/`, one directory from `board/` and one defconfig from `configs/`. The
last group never ends up in `u-boot.bin`. `tools/` holds programs that run on your PC, such as
`mkimage`, which packs files into images that U-Boot can boot. `test/` holds the tests, many of
which run on sandbox. The tree has its own one-line description of each directory in
[`doc/develop/directories.rst`](uboot:doc/develop/directories.rst#L4-L76).

## What one board uses

[Figure 1.4-2](#fig-board) follows the two Arm builds from their defconfig to the directories they
take code from.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 486" role="img" aria-label="What the two Arm builds take from the tree"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="195" y="18" text-anchor="middle" class="tb">qemu_arm</text><rect x="35" y="28" width="320" height="46" rx="4" class="mem"/><text x="195" y="49" text-anchor="middle" class="ts mono">configs/qemu_arm_defconfig</text><text x="195" y="65" text-anchor="middle" class="ts">72 lines</text><path d="M195.0,74 L195.0,108" class="ln" marker-end="url(#ah-board)"/><text x="203" y="95" class="ts">Kconfig fills in the rest</text><rect x="35" y="110" width="320" height="46" rx="4" class="mem"/><text x="195" y="131" text-anchor="middle" class="ts mono">build-qemu_arm/.config</text><text x="195" y="147" text-anchor="middle" class="ts">529 settings</text><path d="M195.0,156 L195.0,190" class="ln" marker-end="url(#ah-board)"/><text x="203" y="177" class="ts">names the directories</text><rect x="10" y="192" width="370" height="204" rx="4" class="mem"/><text x="20" y="210" class="ts">directories for this board</text><rect x="22" y="222" width="346" height="28" rx="4" class="ub"/><text x="195" y="240" text-anchor="middle" class="ts mono">arch/arm/</text><rect x="22" y="256" width="346" height="28" rx="4" class="ub"/><text x="195" y="274" text-anchor="middle" class="ts mono">arch/arm/cpu/armv7/</text><rect x="22" y="290" width="346" height="28" rx="4" class="note"/><text x="195" y="308" text-anchor="middle" class="ts">no SoC directory</text><rect x="22" y="324" width="346" height="28" rx="4" class="ub"/><text x="195" y="342" text-anchor="middle" class="ts mono">board/emulation/qemu-arm/</text><rect x="22" y="358" width="346" height="28" rx="4" class="ub"/><text x="195" y="376" text-anchor="middle" class="ts mono">arch/arm/dts/qemu-arm.dts (empty)</text><path d="M195.0,396 L195.0,426" class="ln" marker-end="url(#ah-board)"/><text x="575" y="18" text-anchor="middle" class="tb">orangepi_pc</text><rect x="415" y="28" width="320" height="46" rx="4" class="mem"/><text x="575" y="49" text-anchor="middle" class="ts mono">configs/orangepi_pc_defconfig</text><text x="575" y="65" text-anchor="middle" class="ts">16 lines</text><path d="M575.0,74 L575.0,108" class="ln" marker-end="url(#ah-board)"/><text x="583" y="95" class="ts">Kconfig fills in the rest</text><rect x="415" y="110" width="320" height="46" rx="4" class="mem"/><text x="575" y="131" text-anchor="middle" class="ts mono">build-orangepi_pc/.config</text><text x="575" y="147" text-anchor="middle" class="ts">563 settings</text><path d="M575.0,156 L575.0,190" class="ln" marker-end="url(#ah-board)"/><text x="583" y="177" class="ts">names the directories</text><rect x="390" y="192" width="370" height="204" rx="4" class="mem"/><text x="400" y="210" class="ts">directories for this board</text><rect x="402" y="222" width="346" height="28" rx="4" class="ub"/><text x="575" y="240" text-anchor="middle" class="ts mono">arch/arm/</text><rect x="402" y="256" width="346" height="28" rx="4" class="ub"/><text x="575" y="274" text-anchor="middle" class="ts mono">arch/arm/cpu/armv7/</text><rect x="402" y="290" width="346" height="28" rx="4" class="ub"/><text x="575" y="308" text-anchor="middle" class="ts mono">arch/arm/mach-sunxi/</text><rect x="402" y="324" width="346" height="28" rx="4" class="ub"/><text x="575" y="342" text-anchor="middle" class="ts mono">board/sunxi/</text><rect x="402" y="358" width="346" height="28" rx="4" class="ub"/><text x="575" y="376" text-anchor="middle" class="ts mono">arch/arm/dts/sun8i-h3-orangepi-pc.dts</text><path d="M575.0,396 L575.0,426" class="ln" marker-end="url(#ah-board)"/><rect x="10" y="428" width="750" height="50" rx="4" class="ub"/><text x="385" y="449" text-anchor="middle" class="t">shared code, the same directories for both</text><text x="385" y="468" text-anchor="middle" class="ts mono">common/  boot/  cmd/  env/  drivers/  lib/  ...</text></svg><figcaption><span class="fig-num">Figure 1.4-2.</span> What the two Arm builds take from the tree.</figcaption></figure>

A defconfig lists only the settings that differ from the defaults, so it is short. Here is the
start of the Orange Pi PC's:

```
$ cat configs/orangepi_pc_defconfig
CONFIG_ARM=y
CONFIG_ARCH_SUNXI=y
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
CONFIG_DRAM_CLK=624
CONFIG_SPL=y
CONFIG_MACH_SUN8I_H3=y
...
```

`make orangepi_pc_defconfig` hands these lines to Kconfig, U-Boot's configuration system. Kconfig
fills in every setting the defconfig leaves out, from defaults written in files named `Kconfig`
all over the tree, and writes the result to `.config`. The 16 lines of the defconfig become 563
settings. A few of them name the directories the build uses:

```
$ grep -E '^CONFIG_(SYS_ARCH|SYS_CPU|SYS_SOC|SYS_VENDOR|SYS_BOARD|DEFAULT_DEVICE_TREE)=' \
      build-orangepi_pc/.config
CONFIG_SYS_ARCH="arm"
CONFIG_SYS_CPU="armv7"
CONFIG_SYS_SOC="sunxi"
CONFIG_SYS_BOARD="sunxi"
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
```

- `SYS_ARCH` and `SYS_CPU` select `arch/arm/` and `arch/arm/cpu/armv7/`, the code for every Armv7
  CPU. The first instructions U-Boot runs are in `arch/arm/cpu/armv7/start.S`, which Section 3.2
  reads.
- `SYS_SOC` is `sunxi`, the name U-Boot uses for Allwinner chips, and with it comes
  `arch/arm/mach-sunxi/`, the code shared by all Allwinner SoCs, such as their clocks and DRAM
  controllers ([`arch/arm/Makefile`](uboot:arch/arm/Makefile#L89)).
- `SYS_VENDOR` and `SYS_BOARD` give the board directory, `board/<vendor>/<board>/`, or
  `board/<board>/` when there is no vendor.
- `DEFAULT_DEVICE_TREE` names the device tree source, `arch/arm/dts/<name>.dts`.

[`config.mk`](uboot:config.mk#L22-L59) turns these values into paths, and the top-level
[`Makefile`](uboot:Makefile#L1124) adds the board directory to the build. Run the same `grep` on
`build-qemu_arm/.config` and you get `armv7` again, the vendor `emulation`, the board `qemu-arm`,
and no `SYS_SOC`. QEMU's `virt` machine has no SoC with clocks or a DRAM controller to set up.

The Orange Pi PC has no vendor, and `board/sunxi/` is not its own directory. `ARCH_SUNXI` makes
`sunxi` the default board name
([`mach-sunxi/Kconfig`](uboot:arch/arm/mach-sunxi/Kconfig#L887-L891)), so all 178 Allwinner
defconfigs in the tree share `board/sunxi/`. What sets the Orange Pi PC apart from the other 177
is its defconfig and its device tree. Many boards are ported like this: a defconfig, a device
tree, and board code only for what those two cannot say. [Section 2.1](/understanding-uboot/build-system/kconfig/) explains Kconfig and
Section 9.1 what a board port is made of.

`sun8i-h3-orangepi-pc.dts` is a copy of the device tree Linux uses for this board. Newer boards
take theirs from `dts/upstream/` instead, a copy of all of Linux's device trees that U-Boot keeps
in step with Linux ([`control.rst`](uboot:doc/develop/devicetree/control.rst#L71-L80)).
`qemu_arm` names a device tree too, but [`qemu-arm.dts`](uboot:arch/arm/dts/qemu-arm.dts) is
empty. The real one comes from QEMU when U-Boot runs, which is what `devicetree: board` in its boot
log meant. Chapter 4 reads device tree files.

## Finding the code behind what you see

[Figure 1.4-3](#fig-find) shows a way in from each of the three things you meet at the prompt: a line
of the log, a command and a device.

<figure class="figure" id="fig-find" data-fig="find"><svg viewBox="0 0 770 262" role="img" aria-label="From what you see to the code behind it"><defs><marker id="ah-find" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="105" y="16" text-anchor="middle" class="ts">what you see</text><text x="365" y="16" text-anchor="middle" class="ts">what you search for</text><text x="645" y="16" text-anchor="middle" class="ts">where it is</text><rect x="0" y="28" width="210" height="56" rx="4" class="mem"/><text x="105" y="52" text-anchor="middle" class="ts mono">*** Warning - bad CRC,</text><text x="105" y="69" text-anchor="middle" class="ts">a line of the boot log</text><rect x="250" y="28" width="230" height="56" rx="4" class="mem"/><text x="365" y="52" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="69" text-anchor="middle" class="ts mono">"using default environment"</text><path d="M210,56 L248,56" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="28" width="250" height="56" rx="4" class="ub"/><text x="645" y="52" text-anchor="middle" class="ts mono">env/common.c:393</text><text x="645" y="69" text-anchor="middle" class="ts mono">env_set_default()</text><path d="M480,56 L518,56" class="ln" marker-end="url(#ah-find)"/><rect x="0" y="106" width="210" height="56" rx="4" class="mem"/><text x="105" y="130" text-anchor="middle" class="ts mono">md - memory display</text><text x="105" y="147" text-anchor="middle" class="ts">the output of help md</text><rect x="250" y="106" width="230" height="56" rx="4" class="mem"/><text x="365" y="130" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="147" text-anchor="middle" class="ts mono">'"memory display"'</text><path d="M210,134 L248,134" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="106" width="250" height="56" rx="4" class="ub"/><text x="645" y="130" text-anchor="middle" class="ts mono">cmd/mem.c:1317</text><text x="645" y="147" text-anchor="middle" class="ts mono">U_BOOT_CMD(md, ...)</text><path d="M480,134 L518,134" class="ln" marker-end="url(#ah-find)"/><rect x="0" y="184" width="210" height="56" rx="4" class="mem"/><text x="105" y="208" text-anchor="middle" class="ts mono">serial_pl01x</text><text x="105" y="225" text-anchor="middle" class="ts">the Driver column of dm tree</text><rect x="250" y="184" width="230" height="56" rx="4" class="mem"/><text x="365" y="208" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="225" text-anchor="middle" class="ts mono">"U_BOOT_DRIVER(serial_pl01x)"</text><path d="M210,212 L248,212" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="184" width="250" height="56" rx="4" class="ub"/><text x="645" y="208" text-anchor="middle" class="ts mono">drivers/serial/serial_pl01x.c:416</text><text x="645" y="225" text-anchor="middle" class="ts mono">U_BOOT_DRIVER(serial_pl01x)</text><path d="M480,212 L518,212" class="ln" marker-end="url(#ah-find)"/></svg><figcaption><span class="fig-num">Figure 1.4-3.</span> From what you see to the code behind it.</figcaption></figure>

All three use `git grep`, which searches only the files that git tracks. It skips the build
directories and is much faster than `grep -r`. `-n` adds line numbers, and `-- '*.c'` at the end
limits the search to C files.

### A line of the log

Take the warning about the environment from the `qemu_arm` log. The whole line is in no C file:

```
$ git grep -n "Warning - bad CRC" -- '*.c'
$ git grep -n "using default environment" -- '*.c'
env/common.c:393:				"using default environment\n\n", s);
tools/env/fw_env.c:1442:				"Warning: Bad CRC, using default environment\n");
tools/env/fw_env.c:1515:				"Warning: Bad CRC, using default environment\n");
```

The second search, with only the end of the line, finds it. `tools/env/` is a program for Linux
that reads U-Boot's environment, so it is not in `u-boot.bin`, and that leaves
[`env/common.c`](uboot:env/common.c#L388-L393):

```c
void env_set_default(const char *s, int flags)
{
	if (s) {
		if ((flags & H_INTERACTIVE) == 0) {
			printf("*** Warning - %s, "
				"using default environment\n\n", s);
```

`printf()` builds the line from a format string. `%s` is replaced by the text in `s`, which the
caller passes in, here `"bad CRC"`. The string is also split in two, so the full line appears
nowhere in the source. When a search finds nothing, leave out anything that could come from `%s`,
`%d` or `%x` (names, numbers, addresses) and search for a shorter fixed piece. Without `-- '*.c'`,
the same search would also list board READMEs and documentation pages that quote the log.

### A command

`help md` printed `md - memory display`. That short help text is a string in the source, so search
for it with its quotes:

```
$ git grep -n '"memory display"'
cmd/mem.c:1317:	"memory display",
```

It sits inside the declaration of the command ([`cmd/mem.c`](uboot:cmd/mem.c#L1315-L1319)):

```c
U_BOOT_CMD(
	md,	3,	1,	do_mem_md,
	"memory display",
	"[.b, .w, .l" HELP_Q "] address [# of objects]"
);
```

`U_BOOT_CMD` declares one command ([`commands.rst`](uboot:doc/develop/commands.rst#L12-L35)). Its
arguments, in order:

- `md`: the name of the command, the word you type at the prompt.
- `3`: the most words the command line may have, the command itself included. `md.l 0x40000000 4` is
  three words.
- `1`: an empty line, only Enter, repeats the command. With `0` it does not.
- `do_mem_md`: the C function that runs the command.
- `"memory display"`: the short help text you just searched for.
- `"[.b, .w, .l" HELP_Q "] address [# of objects]"`: how to use the command, printed by `help md`
  under `Usage:`. `HELP_Q` adds `.q` when U-Boot is built for a 64-bit CPU, and nothing on `qemu_arm`.

Here is `md` repeating. The second prompt got an empty line, and `md` carries on from where it
stopped:

```
=> md.l 0x40000000 4
40000000: edfe0dd0 00001000 40000000 841b0000  ...........@....
=>
40000010: 30000000 11000000 10000000 00000000  ...0............
```

Every command in `cmd/` is declared this way. Section 5.2 shows how U-Boot finds the command you
typed, and Section 6.1 adds a new one.

### A device

`dm tree` lists the serial port as one row:

```
 Class     Seq    Probed  Driver                Name
 serial        0  [ + ]   serial_pl01x          |-- pl011@9000000
```

The Driver column is the name a driver is declared with, inside `U_BOOT_DRIVER()`:

```
$ git grep -n "U_BOOT_DRIVER(serial_pl01x)"
drivers/serial/serial_pl01x.c:416:U_BOOT_DRIVER(serial_pl01x) = {
```

The first lines of the declaration ([`serial_pl01x.c`](uboot:drivers/serial/serial_pl01x.c#L416-L420))
say where the driver belongs and which hardware it handles:

```c
U_BOOT_DRIVER(serial_pl01x) = {
	.name	= "serial_pl01x",
	.id	= UCLASS_SERIAL,
	...
	.of_match = of_match_ptr(pl01x_serial_id),
```

`.id` puts the driver in the serial uclass, the `serial` in the Class column. `.of_match` points to
a list of the chips this driver runs ([`serial_pl01x.c`](uboot:drivers/serial/serial_pl01x.c#L371-L375)):

```c
static const struct udevice_id pl01x_serial_id[] ={
	{.compatible = "arm,pl011", .data = TYPE_PL011},
	{.compatible = "arm,pl010", .data = TYPE_PL010},
	{}
};
```

The device tree that QEMU hands to U-Boot describes a UART at `0x9000000` and gives its type as
`arm,pl011`. When the driver model reads that entry, it looks for a driver whose list holds the
same string and finds `serial_pl01x`. Chapter 4 covers device trees and this matching.

## Which copy is yours

Each search above found one place in the code. Many names are found far more often. The size in the line `DRAM:  1 GiB`
of the boot log comes from the board code that reads the RAM size, a function called `dram_init()`.
Many boards define one:

```
$ git grep "^int dram_init(void)" -- '*.c' | wc -l
330
```

246 of these are under `board/` and 83 under `arch/`. Each board brings its own, and only one
of them ends up in your `u-boot.bin`. Drivers are the same: `drivers/serial/` has 55 C files.
[Figure 1.4-4](#fig-which) shows which of them the two Arm builds compile.

<figure class="figure" id="fig-which" data-fig="which"><svg viewBox="0 0 770 318" role="img" aria-label="Which serial drivers each build compiles"><defs><marker id="ah-which" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="10" width="250" height="298" rx="4" class="mem"/><text x="20" y="28" class="ts">u-boot/drivers/serial/</text><rect x="22" y="40" width="226" height="32" rx="4" class="ub"/><text x="135" y="61" text-anchor="middle" class="ts mono">serial_pl01x.c</text><rect x="22" y="125" width="226" height="32" rx="4" class="ub"/><text x="135" y="146" text-anchor="middle" class="ts mono">serial-uclass.c</text><rect x="22" y="210" width="226" height="32" rx="4" class="ub"/><text x="135" y="231" text-anchor="middle" class="ts mono">ns16550.c</text><rect x="22" y="254" width="226" height="44" rx="4" class="note"/><text x="135" y="273" text-anchor="middle" class="ts">52 more .c files</text><text x="135" y="289" text-anchor="middle" class="ts">built by neither board</text><rect x="470" y="10" width="290" height="110" rx="4" class="mem"/><text x="480" y="28" class="ts">build-qemu_arm/drivers/serial/</text><rect x="470" y="140" width="290" height="110" rx="4" class="mem"/><text x="480" y="158" class="ts">build-orangepi_pc/drivers/serial/</text><rect x="482" y="40" width="266" height="32" rx="4" class="ub"/><text x="615" y="61" text-anchor="middle" class="ts mono">serial_pl01x.o</text><rect x="482" y="80" width="266" height="32" rx="4" class="ub"/><text x="615" y="101" text-anchor="middle" class="ts mono">serial-uclass.o</text><rect x="482" y="170" width="266" height="32" rx="4" class="ub"/><text x="615" y="191" text-anchor="middle" class="ts mono">serial-uclass.o</text><rect x="482" y="210" width="266" height="32" rx="4" class="ub"/><text x="615" y="231" text-anchor="middle" class="ts mono">ns16550.o</text><path d="M248,56 L480,56" class="ln" marker-end="url(#ah-which)"/><path d="M248,141 L480,96" class="ln" marker-end="url(#ah-which)"/><path d="M248,141 L480,186" class="ln" marker-end="url(#ah-which)"/><path d="M248,226 L480,226" class="ln" marker-end="url(#ah-which)"/><text x="364" y="30" text-anchor="middle" class="ts">compiled to</text></svg><figcaption><span class="fig-num">Figure 1.4-4.</span> Which serial drivers each build compiles.</figcaption></figure>

A build directory has the same layout as the source tree, and a `.o` file appears in it only for a
source file that was compiled:

```
$ ls build-qemu_arm/drivers/serial/
built-in.a  serial-uclass.o  serial-uclass.su  serial_pl01x.o  serial_pl01x.su
$ ls build-orangepi_pc/drivers/serial/
built-in.a  ns16550.o  ns16550.su  serial-uclass.o  serial-uclass.su
```

`serial-uclass.c` is the code every serial driver shares, and each board adds the driver for its
own UART. The `.su` files are stack usage reports that GCC writes next to each object
([`Makefile`](uboot:Makefile#L1004-L1009)), and you can ignore them.

For a function, the link map tells you which object file it came from. The linker writes
`u-boot.map` into each build directory, with an entry for every function:

```
$ grep -A1 '\.text\.dram_init$' build-qemu_arm/u-boot.map
 .text.dram_init
                0x00002ad8       0x20 board/emulation/qemu-arm/qemu-arm.o
$ grep -A1 '\.text\.dram_init$' build-orangepi_pc/u-boot.map
 .text.dram_init
                0x4a002818       0x36 board/sunxi/board.o
```

One name, two boards, two files. The first number is the function's address in the image as it
was linked and the second its size in bytes. The Orange Pi PC's addresses start at `0x4a000000`
in DRAM, where SPL loads U-Boot, and `qemu_arm`'s start at 0, in flash.
[Section 2.2](/understanding-uboot/build-system/kbuild-outputs/#linking-u-boot) explains the
map file, and Section 5.1 how the shared start-up code ends up calling your board's `dram_init()`.

## Reading the code in an editor

This part is for readers who use an editor such as VS Code. If `git grep` is enough for you, skip it.

Many editors have a "Go to Definition" command: click the name of a function and the editor jumps to
where it is defined. The tree has 330 definitions of `dram_init()`, and the editor does not know which
board you build for. You can tell it with a file that lists the files your build compiled. U-Boot has
a script that makes one
([`gen_compile_commands.rst`](uboot:doc/build/gen_compile_commands.rst#L6-L34)). Build `qemu_arm`
first, then run:

```sh
python3 scripts/gen_compile_commands.py -d build-qemu_arm
```

The result is `u-boot/compile_commands.json`. For `qemu_arm` it lists 520 files, and only one of them
defines `dram_init()`. It is `board/emulation/qemu-arm/qemu-arm.c`, the file that `u-boot.map` named
above. [The script's documentation](uboot:doc/build/gen_compile_commands.rst#L44-L73) says how to make
VS Code, CLion, Vim and a few other editors use it. When you switch to another board, run the script
again with that board's build directory.

## The documentation in the tree

`doc/` is the source of the official documentation at
[docs.u-boot-project.org](https://docs.u-boot-project.org/en/latest/). The copy in your tree
matches the code you build, which makes it the first place to look:

- `doc/usage/` is for users: the command line, the environment, and one page per command under
  `doc/usage/cmd/` (`md.rst`, `dm.rst`, `bootflow.rst` and 118 more).
- `doc/develop/` is for developers: the driver model, device trees, commands, testing.
- `doc/board/<vendor>/` has notes for single boards, such as
  [`doc/board/emulation/qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst) and
  [`doc/board/allwinner/sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst).
- `doc/build/` covers building, including the list of packages to install.

When the documentation and the code disagree, the code is right. A few pages say they are out of
date, such as [`doc/develop/memory.rst`](uboot:doc/develop/memory.rst#L6-L8). The links in this
book point to the code and documentation of v2026.10.

:::tip[Key points]
- Most of the tree is shared by every board. A build adds one architecture from `arch/`, one
  directory from `board/` and one defconfig from `configs/`.
- The `CONFIG_SYS_*` settings in `.config` name the directories a build uses, and
  `CONFIG_DEFAULT_DEVICE_TREE` its device tree.
- `git grep` finds the code behind a log line (search a fixed piece of the text), a command (its
  help text) or a device (`U_BOOT_DRIVER` with the name from `dm tree`).
- When a name has many definitions, the `.o` files in the build directory and `u-boot.map` tell you
  which one your build uses.
:::
