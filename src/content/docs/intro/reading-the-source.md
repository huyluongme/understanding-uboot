---
draft: true
title: Finding your way around the source
description: How the U-Boot tree is laid out, which parts one board build uses, and how to find the code behind a log line, a command or a device.
post: "1.4"
uboot_version: v2026.10
sidebar:
  order: 4
---

[Post 1.3](/understanding-uboot/intro/first-boot/) linked about twenty files while reading one boot
log: `common/board_r.c`, `board/emulation/qemu-arm/qemu-arm.c`, `drivers/usb/host/usb-uclass.c`,
`env/common.c`, `cmd/mem.c` and more. This post explains why they live where they do, which part
of the tree a given board actually uses, and how to get from something you see at the prompt to
the code behind it. All commands run from the `u-boot/` directory set up in
[post 1.2](/understanding-uboot/intro/lab-setup/).

## The top level

The tree has its own description of each top-level directory
([`doc/develop/directories.rst`](uboot:doc/develop/directories.rst#L1-L76)). Grouped by what they
are for:

| Directory | What is in it | From post 1.3 |
|---|---|---|
| `arch/` | Code for one CPU architecture: start-up assembly, caches, MMU (memory management unit), linker scripts | |
| `board/` | Code for one board or a family of boards | `qemu-arm.c`, `qemu-arm.env` |
| `configs/` | One `*_defconfig` per board: the configuration it is built with | `qemu_arm64_defconfig` |
| `common/` | Generic code: the init sequences, console, autoboot, `malloc` | `board_r.c`, `autoboot.c`, `dlmalloc.c` |
| `boot/` | Booting an OS: image formats, standard boot | `BOOTCOMMAND` in `boot/Kconfig` |
| `cmd/` | The commands you type at the prompt | `mem.c` (`md`, `mw`) |
| `drivers/` | Device drivers, one subdirectory per kind of device | `usb-uclass.c`, `cfi_flash.c` |
| `env/` | The environment and where it is stored | `common.c` |
| `fs/`, `disk/`, `net/` | Filesystems, partition tables, the network stack | |
| `lib/` | Library code: strings, compression, hashing, device tree helpers | |
| `include/` | Header files | |
| `dts/` | Device tree build rules, and Linux's device trees under `dts/upstream/` | |
| `doc/` | Documentation in reStructuredText | `doc/usage/`, `doc/develop/` |
| `test/`, `tools/`, `scripts/` | Tests, host tools such as `mkimage` and `binman`, build scripts | |

Most of the tree is generic: `common/`, `boot/`, `cmd/`, `drivers/`, `env/`, `fs/` and the rest
are shared by every board. What makes one board different from another sits in a few places, and
the build picks one of each.

## What one board uses

A build combines the generic code with one architecture, one CPU family, sometimes one SoC family,
and one board directory. Which ones is decided by a handful of Kconfig options, and
[`config.mk`](uboot:config.mk#L22-L59) turns them into paths. Here are the two Arm boards from the
lab, with the values from their `.config` files:

| Option | `qemu_arm64` | `orangepi_pc` |
|---|---|---|
| `CONFIG_SYS_ARCH` | `arm` → `arch/arm/` | `arm` → `arch/arm/` |
| `CONFIG_SYS_CPU` | `armv8` → `arch/arm/cpu/armv8/` | `armv7` → `arch/arm/cpu/armv7/` |
| `CONFIG_SYS_SOC` | not set | `sunxi` → `arch/arm/mach-sunxi/` |
| `CONFIG_SYS_VENDOR`, `CONFIG_SYS_BOARD` | `emulation`, `qemu-arm` → `board/emulation/qemu-arm/` | (none), `sunxi` → `board/sunxi/` |
| `CONFIG_SYS_CONFIG_NAME` | `qemu-arm` → `include/configs/qemu-arm.h` | `sun8i` → `include/configs/sun8i.h` |
| `CONFIG_DEFAULT_DEVICE_TREE` | `qemu-arm64` → `arch/arm/dts/qemu-arm64.dts` | `sun8i-h3-orangepi-pc` → `arch/arm/dts/sun8i-h3-orangepi-pc.dts` |

The `mach-sunxi/` directory is added by the Arm makefile when `CONFIG_ARCH_SUNXI` is set
([arch/arm/Makefile](uboot:arch/arm/Makefile#L89)); it holds the code shared by all Allwinner
SoCs, such as clocks and the DRAM controller drivers. `arch/arm/mach-qemu/` exists too, but holds
only a `Kconfig` file: that is where `qemu_arm64` gets its vendor and board names
([mach-qemu/Kconfig](uboot:arch/arm/mach-qemu/Kconfig#L3-L37)).

None of these options is in the defconfig. The defconfig picks the platform and Kconfig fills in
the rest: [`orangepi_pc_defconfig`](uboot:configs/orangepi_pc_defconfig) is 16 lines, and its first
lines are

```
CONFIG_ARM=y
CONFIG_ARCH_SUNXI=y
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
CONFIG_DRAM_CLK=624
CONFIG_SPL=y
CONFIG_MACH_SUN8I_H3=y
```

`ARCH_SUNXI` makes `SYS_BOARD` and `SYS_SOC` default to `sunxi`
([mach-sunxi/Kconfig](uboot:arch/arm/mach-sunxi/Kconfig#L887-L891)). So `board/sunxi/` is not the
Orange Pi PC's own directory: it is shared by every Allwinner board, 178 defconfigs in this tree.
What separates the Orange Pi PC from the others is its defconfig and its device tree. That is
typical. A board port is mostly configuration and a device tree, with board code only for what
they cannot express. Part 2 explains how Kconfig and the build turn a defconfig into a binary, and
Part 9 is about porting.

## Device trees

Post 1.3 introduced the device tree: the description of the hardware that U-Boot (and Linux) read
at run time. Its source files live in two places
([`doc/develop/devicetree/control.rst`](uboot:doc/develop/devicetree/control.rst#L71-L80)).
`arch/<arch>/dts/` holds copies taken from Linux over the years, one `.dts` per board plus shared
`.dtsi` include files for each SoC. `dts/upstream/` is a copy of Linux's device trees kept in sync
automatically, and newer boards use it instead.

The two lab boards show both extremes. `qemu-arm64.dts` is a placeholder
([qemu-arm64.dts](uboot:arch/arm/dts/qemu-arm64.dts#L1-L15)): its comment says "Empty device tree
for qemu_arm64", and U-Boot uses the tree QEMU generates instead, as post 1.3 showed.
`sun8i-h3-orangepi-pc.dts` is a real board description. It includes the H3 SoC's
`sun8i-h3.dtsi`, names the board, and says which UART is the console
([sun8i-h3-orangepi-pc.dts](uboot:arch/arm/dts/sun8i-h3-orangepi-pc.dts#L44-L60)):

```
#include "sun8i-h3.dtsi"
...
	model = "Xunlong Orange Pi PC";
	compatible = "xunlong,orangepi-pc", "allwinner,sun8i-h3";
	aliases {
		serial0 = &uart0;
...
	chosen {
		stdout-path = "serial0:115200n8";
```

U-Boot sometimes needs properties that Linux's files do not have. It keeps them apart, in
`*-u-boot.dtsi` files that the build adds automatically. It looks for one per board first, then
per SoC, CPU and vendor ([control.rst](uboot:doc/develop/devicetree/control.rst#L205-L216)). The
Orange Pi PC has no file of its own, so it gets `sunxi-u-boot.dtsi`, the one for its SoC family.

## Finding the code behind what you see

Three things you meet at the prompt, and how to get from each one to its source.

**A log line.** Search for the fixed part of the message with `git grep`, which searches only the
files in the repository and is fast:

```
$ git grep -n "No USB controllers found"
drivers/usb/host/usb-uclass.c:467:		printf("No USB controllers found\n");
```

Leave out anything that looks like a number or a name, since those come from a format string such
as `%d` or `%s`.

**A command.** Commands are in `cmd/`, and each one is declared with the `U_BOOT_CMD` macro. Its
first argument is the name you type, so `md` is easy to find
([cmd/mem.c](uboot:cmd/mem.c#L1315-L1319)):

```
U_BOOT_CMD(
	md,	3,	1,	do_mem_md,
	"memory display",
	"[.b, .w, .l" HELP_Q "] address [# of objects]"
);
```

`do_mem_md` is the function that runs. The last two strings are the help text that `help md`
printed in post 1.3. Post 5.2 explains how `U_BOOT_CMD` makes the command appear without being
listed anywhere.

**A device.** The Driver column of `dm tree` names the driver; the driver is declared with
`U_BOOT_DRIVER`, followed by that name in parentheses. For the serial console:

```
$ git grep -n "U_BOOT_DRIVER(serial_pl01x)"
drivers/serial/serial_pl01x.c:416:U_BOOT_DRIVER(serial_pl01x) = {
```

How did U-Boot decide that this driver belongs to the device `pl011@9000000`? The node in QEMU's
device tree has a `compatible` property, and the driver lists the `compatible` strings it handles
([serial_pl01x.c](uboot:drivers/serial/serial_pl01x.c#L372)):

```
=> fdt print /pl011@9000000
pl011@9000000 {
	...
	reg = <0x00000000 0x09000000 0x00000000 0x00001000>;
	compatible = "arm,pl011", "arm,primecell";
};
```

```c
	{.compatible = "arm,pl011", .data = TYPE_PL011},
```

The strings match, so the driver is bound to the node. `reg` gives the address of the UART's
registers, `0x9000000`, which is also the `@9000000` in the node's name. Part 4 covers how this
matching works.

## Which copy is yours

The search above found one result each. Many names give far more. `int dram_init(void)`, the
function that reported `DRAM:  1 GiB`, is defined in 330 files: 242 under `board/`, 85 under
`arch/`. Each board provides its own, and only one of them is in your binary. The same goes for
drivers: `drivers/serial/` has 55 `.c` files, and the `qemu_arm64` build compiles two of them.

The build directory knows which code was used. The quickest check is the object files: a `.c` file
was built if its `.o` exists in the build directory.

```
$ ls build-qemu_arm64/drivers/serial/
built-in.a
serial-uclass.o
serial-uclass.su
serial_pl01x.o
serial_pl01x.su
```

(The `.su` files are stack usage reports; the build asks GCC for them when it supports it,
[Makefile](uboot:Makefile#L1003-L1010).)

For a function, the linker map says which object file it came from:

```
$ grep -A1 '\.text\.dram_init$' build-qemu_arm64/u-boot.map
 .text.dram_init
                0x0000000000003a38       0x20 board/emulation/qemu-arm/qemu-arm.o
$ grep -A1 '\.text\.dram_init$' build-orangepi_pc/u-boot.map
 .text.dram_init
                0x4a002818       0x36 board/sunxi/board.o
```

The same function name, two boards, two files. Part 2 explains the map file.

For everyday reading, let your editor do this. `make tags` and `make cscope` index whole
directories such as `drivers/`, so they also offer code your board never builds. A compilation
database lists only what was compiled. U-Boot generates one from a finished build with
[`scripts/gen_compile_commands.py`](uboot:doc/build/gen_compile_commands.rst#L25-L34), and any
editor that uses clangd can read it:

```sh
python3 scripts/gen_compile_commands.py -d build-qemu_arm64
```

For the `qemu_arm64` build it has 544 entries (529 C files and 15 assembly files) out of the 6851
C files in the tree. With it, "go to definition" on `dram_init` lands in `qemu-arm.c` and nowhere
else. Regenerate it when you switch to another board's build directory.

## The documentation in the tree

`doc/` is the source of the official documentation at
[docs.u-boot-project.org](https://docs.u-boot-project.org/en/latest/), and it is pinned to the same
version as the code, which makes it the first place to check:

- `doc/usage/` is for users: one page per command under `doc/usage/cmd/` (`md.rst`, `dm.rst`,
  `bootflow.rst`, ...), the environment, the command line.
- `doc/develop/` is for developers: the driver model, device trees, init sequence, testing.
- `doc/board/<vendor>/` has notes for specific boards, such as `doc/board/allwinner/sunxi.rst`.
- `doc/build/` covers building, including the host packages from post 1.2.

When the documentation and the code disagree, the code wins; `doc/develop/memory.rst`, for one,
starts with a note that it is outdated. This handbook links to both, and the links in each post
point to this release.
