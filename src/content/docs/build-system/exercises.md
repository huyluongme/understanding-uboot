---
title: Exercises
description: Five exercises on the Chapter 2 lab, with answers.
post: "2.4"
uboot_version: v2026.10
draft: true
sidebar:
  order: 4
---

These exercises need the builds from [Section 1.2](/understanding-uboot/intro/lab-setup/), and every command runs from
`u-boot/`. Four of them change the source. They build in a directory of their own, so that `build-qemu_arm` stays as it
is. Make it once:

```sh
make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
```

"Build `build-ex`" below means the second command. Undo the changes at the end of each exercise, before you start the
next one. Write down your own answer before you open the one on the page.

## A setting of your own

You want `qemu_arm` to print a greeting when it starts, and you want to be able to turn it off. That takes an entry in a
Kconfig file, a C file, a line in a Makefile and a call. All of them go into `board/emulation/qemu-arm/`.

In `Kconfig`, above `config PRE_CON_BUF_ADDR`:

```
config BOARD_HELLO
	bool "Print a greeting at start-up"
```

A new file, `hello.c`:

```c
#include <stdio.h>

void board_hello(void)
{
	printf("Hello from hello.c\n");
}
```

At the end of `Makefile`:

```
obj-$(CONFIG_BOARD_HELLO) += hello.o
```

In `qemu-arm.c`, the call at the start of [`board_late_init()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L105):

```c
void board_hello(void);

int board_late_init(void)
{
	if (IS_ENABLED(CONFIG_BOARD_HELLO))
		board_hello();
```

1. Build `build-ex`. `make` stops and asks you something. What does it want to know, and what do you get if you only
   press Enter?
2. Is `hello.c` compiled in this build? `qemu-arm.c` calls `board_hello()`, so why does the link not fail?
3. Turn the setting on without the menu, build and start U-Boot. Which files does `make` compile again in this directory?
   Does the greeting come from flash or from RAM?

<details>
<summary>Answer</summary>

**1.** It wants a value for the new setting, because `.config` has none yet:

```
Print a greeting at start-up (BOARD_HELLO) [N/y/?] (NEW)
```

The capital `N` is what you get with Enter. The entry has no `default`, so the setting is off, and `.config` now has the
line `# CONFIG_BOARD_HELLO is not set`.

**2.** No, there is no `CC` line for `hello.o`. The link does not fail because the call is not there either.
`IS_ENABLED(CONFIG_BOARD_HELLO)` is 0, and the compiler leaves the call out of `qemu-arm.o`. Without the `if`, you get
this:

```
...-ld.bfd: .../qemu-arm.o: in function `board_late_init':
.../qemu-arm.c:109:(...): undefined reference to `board_hello'
```

`undefined reference` means that some code calls a function that is not in the build. Look for the file with the
function, then for its line in the Makefile and the setting in that line.

**3.** Both files:

```
$ scripts/config --file build-ex/.config -e BOARD_HELLO
$ make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
...
  CC      board/emulation/qemu-arm/qemu-arm.o
  CC      board/emulation/qemu-arm/hello.o
...
```

You did not touch `qemu-arm.c` this time. But it asks for `CONFIG_BOARD_HELLO`, and `make` keeps track of the settings
that each file uses. So after a change in `.config` you do not need `make clean`.

The greeting comes from RAM, as everything does after the `DRAM:` line:

```
Err:   serial,vidconsole
Hello from hello.c
No USB controllers found
```

To undo the changes, run `git checkout board/emulation/qemu-arm` and delete `hello.c`.

</details>

## The SD card image by hand

`make` runs binman to put `u-boot-sunxi-with-spl.bin` together. Can you make the same file with `cp`, `cat` and a few
other tools of your PC? If you can, you know exactly what is on the card.

1. Which two files of `build-orangepi_pc/` are in the image, and at which offset does each of them start?
2. How many bytes are between them, and what is in these bytes?
3. Make the file. Is it the same as the one from binman?
4. What does the board do if you leave out the bytes between the two files?

`cmp` compares two files. For the last question, write your image into `sd.img` with the `dd` command from
[Section 1.2](/understanding-uboot/intro/lab-setup/#orange-pi-pc-on-qemu), and write the good one back afterwards.

<details>
<summary>Answer</summary>

**1.** `spl/sunxi-spl.bin` starts at 0, and `u-boot.img` starts at `0x8000`. Binman's map of the image,
`u-boot-sunxi-with-spl.map`, has both offsets.

**2.** 8,192 bytes, all `0xff`. `sunxi-spl.bin` is 24,576 bytes long, and `0x8000` is 32,768.

**3.** Yes. `/dev/zero` gives zeros, and `tr` turns them into `0xff`, which is 377 in octal:

```
$ cp build-orangepi_pc/spl/sunxi-spl.bin my.bin
$ head -c 8192 /dev/zero | tr '\0' '\377' >> my.bin
$ cat build-orangepi_pc/u-boot.img >> my.bin
$ cmp my.bin build-orangepi_pc/u-boot-sunxi-with-spl.bin
$
```

`cmp` prints nothing, so the two files are the same.

**4.** SPL starts, but U-Boot proper does not:

```
U-Boot SPL 2026.10 (Dec 13 2026 - 21:38:50 +0700)
DRAM: 1024 MiB
Failed to set core voltage! Can't set CPU frequency
Trying to boot from MMC1
```

The BootROM finds SPL, because SPL is still in its place. SPL then looks for `u-boot.img` 40 KiB into the card. The file
now starts 8 KiB earlier, so SPL gets a piece from the middle of it. When a board stops after this line, compare the
offset in the image with the sector in `.config`.

</details>

## 64 KiB of zeros

Does a big array make U-Boot bigger? Add one to `cmd/version.c`, above `do_version()`:

```c
static char scratch[64 * 1024];
```

And print its address in `do_version()`, after the first `printf()`. If nothing used the array, the compiler would
leave it out:

```c
	printf("scratch at %p\n", scratch);
```

1. Build `build-ex` and compare its `u-boot.bin` with the one in `build-qemu_arm`. How much bigger is it?
2. Give the array a first value, `static char scratch[64 * 1024] = { 1 };`, and build again. How much bigger is it now,
   and why?
3. Which of the two needs more RAM?

U-Boot moves to the top of RAM, so `relocaddr` in `bdinfo` tells you how much RAM it takes.

<details>
<summary>Answer</summary>

**1.** 48 bytes bigger, 1,303,480 against 1,303,432. They are for the `printf()`. The array has no start value, so it is
in `.bss`. The map gives it `0x10000` bytes, but `.bss` is not in the image:

```
$ grep '\.bss\.scratch' build-ex/u-boot.map
 .bss.scratch   0x0011b324    0x10000 cmd/version.o
```

**2.** 65,584 bytes bigger, the 65,536 bytes of the array and the same 48. One element is not zero now, so the array is in
`.data`, and `.data` is stored whole, with all its zeros:

```
$ grep '\.data\.scratch' build-ex/u-boot.map
 .data.scratch  0x001117d8    0x10000 cmd/version.o
```

**3.** Neither. `relocaddr` is `0x7f6b6000` in both cases, 64 KiB lower than the `0x7f6c6000` of the normal build. In RAM
the array takes its 64 KiB in either section. The difference is in flash. If U-Boot no longer fits into the flash of a
board, look for big arrays in `.data`.

To undo the change, run `git checkout cmd/version.c`.

</details>

## A counter that starts at 33

How many times does U-Boot call `dram_init()`? You count it with a `static` variable, at the start of the function in
[`qemu-arm.c`](uboot:board/emulation/qemu-arm/qemu-arm.c#L120):

```c
	static int calls;

	calls++;
	printf("dram_init: call %d\n", calls);
```

Build `build-ex` and start it. The log has one line from this `printf()`, so the function is called once. But the
number is wrong:

```
DRAM:  dram_init: call 33
```

1. Which section is `calls` in, and why does it not start at zero here?
2. Where does the 33 come from?
3. Would `static int calls = 0;` help?
4. On the Orange Pi PC, the same lines in `dram_init()` of `board/sunxi/board.c` print `call 24`. This board runs from
   DRAM, so here `calls++` does change the memory. What did it change? The board still starts and gives you a prompt.
   Is everything all right?

For the second question, find the address of `calls` in `build-ex/u-boot.map`. Then
`xxd -s <address> -l 8 -e build-ex/u-boot.bin` shows the eight bytes that the image has there.

<details>
<summary>Answer</summary>

**1.** It is in `.bss`. `dram_init()` runs before relocation, and until then nobody has cleared `.bss`. The address of
`calls` is in flash, and `.rel.dyn` is there.

**2.** From the first entry of `.rel.dyn`:

```
$ grep '\.bss\.calls' build-ex/u-boot.map
 .bss.calls.0   0x0011b270        0x4 board/emulation/qemu-arm/qemu-arm.o
$ xxd -s 0x11b270 -l 8 -e build-ex/u-boot.bin
0011b270: 00000020 00000017                     .......
```

An entry has two numbers, a place in the image and a type. `calls` lies on the first one, `0x20`, which is 32. `calls++`
makes it 33. If you use another compiler, `calls` may lie on another entry, and you see another number.

**3.** No. The compiler also puts variables that you set to zero in `.bss`, because they start at zero too. The number is
33 again.

**4.** It changed `.rel.dyn`. On this board `calls` lies on the type of the first entry. `0x17` says that the place holds
an address to correct. After `calls++` it is `0x18`, which is 24. The start-up code skips an entry of another type
([`relocate.S`](uboot:arch/arm/lib/relocate.S#L111-L133)), as [Figure 2.4-1](#fig-relhit) shows.

<figure class="figure" id="fig-relhit" data-fig="relhit"><svg viewBox="0 0 770 196" role="img" aria-label="One entry of .rel.dyn with a wrong type"><defs><marker id="ah-relhit" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="40" y="30" class="tb">.rel.dyn</text><text x="480" y="30" class="tb">the copy in RAM</text><text x="235" y="14" text-anchor="middle" class="code">calls++</text><path d="M235.0,20 L235.0,42" class="ln" marker-end="url(#ah-relhit)"/><rect x="40" y="44" width="130" height="34" rx="0" class="mem"/><rect x="170" y="44" width="130" height="34" rx="0" class="run"/><text x="105" y="65" text-anchor="middle" class="code">0x4a000020</text><text x="235" y="65" text-anchor="middle" class="code">0x17 + 1</text><rect x="480" y="44" width="150" height="34" rx="0" class="note"/><text x="555" y="65" text-anchor="middle" class="code">0x4a000060</text><text x="640" y="65" class="ts mono">0x7df88020</text><path d="M304,61.0 L478,61.0" class="ln dash" marker-end="url(#ah-relhit)"/><text x="390" y="55" text-anchor="middle" class="ts">skipped</text><rect x="40" y="78" width="130" height="34" rx="0" class="mem"/><rect x="170" y="78" width="130" height="34" rx="0" class="mem"/><text x="105" y="99" text-anchor="middle" class="code">0x4a000024</text><text x="235" y="99" text-anchor="middle" class="code">0x17</text><rect x="480" y="78" width="150" height="34" rx="0" class="ub"/><text x="555" y="99" text-anchor="middle" class="code">0x7df880c0</text><text x="640" y="99" class="ts mono">0x7df88024</text><path d="M304,95.0 L478,95.0" class="ln" marker-end="url(#ah-relhit)"/><text x="390" y="89" text-anchor="middle" class="ts">+ reloc off</text><rect x="40" y="112" width="130" height="34" rx="0" class="mem"/><rect x="170" y="112" width="130" height="34" rx="0" class="mem"/><text x="105" y="133" text-anchor="middle" class="code">0x4a000028</text><text x="235" y="133" text-anchor="middle" class="code">0x17</text><rect x="480" y="112" width="150" height="34" rx="0" class="ub"/><text x="555" y="133" text-anchor="middle" class="code">0x7df88120</text><text x="640" y="133" class="ts mono">0x7df88028</text><path d="M304,129.0 L478,129.0" class="ln" marker-end="url(#ah-relhit)"/><text x="390" y="123" text-anchor="middle" class="ts">+ reloc off</text><text x="105" y="164" text-anchor="middle" class="ts">⋮</text><text x="235" y="164" text-anchor="middle" class="ts">⋮</text><text x="555" y="164" text-anchor="middle" class="ts">⋮</text><text x="105" y="188" text-anchor="middle" class="ts">place</text><text x="235" y="188" text-anchor="middle" class="ts">type</text></svg><figcaption><span class="fig-num">Figure 2.4-1.</span> One entry of .rel.dyn with a wrong type.</figcaption></figure>

You can see it at the prompt, at the start of the copy. This is the normal build, then the one with the counter:

```
=> md.l 0x7df88020 4
7df88020: 7df88060 7df880c0 7df88120 7df88180  `..}...} ..}...}
```

```
=> md.l 0x7df88020 4
7df88020: 4a000060 7df880c0 7df88120 7df88180  `..J...} ..}...}
```

So not everything is all right. The first number still points to the old place. It is the address of the function that
handles undefined instructions, and U-Boot uses it only when the CPU meets such an instruction. Until then nobody
notices.

To keep a number before relocation, use `gd`. On a board that runs from RAM, you can also put the variable into
`.data` yourself, with `static int calls __section(".data");`. Then the log says `call 1`.

To undo the changes, run `git checkout board/`.

</details>

## U-Boot without KEEP

`KEEP` in the linker script looks like a detail. Take it out and see how much hangs on it. In
[`arch/arm/cpu/u-boot.lds`](uboot:arch/arm/cpu/u-boot.lds#L145-L147), change the line in `__u_boot_list` to:

```
		*(SORT(__u_boot_list*));
```

1. Build `build-ex`. Does the build fail? How big is `u-boot.bin` now?
2. How many commands are left in the list? Where did the others go?
3. The whole section `__u_boot_list` is only 13,768 bytes. Why did the image lose so much more?
4. Start it. What is the first thing that fails, and why?

<details>
<summary>Answer</summary>

**1.** The build does not fail, and there is no warning. `u-boot.bin` is 317,616 bytes, against 1,303,432 before.

**2.** None:

```
$ arm-linux-gnueabihf-nm build-ex/u-boot | grep -c _u_boot_list_2_cmd_2_
0
```

All 115 are in the first part of `u-boot.map`, under `Discarded input sections`.

**3.** Nothing but its entry leads to the function of a command. When the entry of `md` is dropped, nobody uses
`do_mem_md()` any more, so the linker drops it as well, then the functions that only `do_mem_md()` called, and so on. The
same goes for the drivers. Three quarters of U-Boot are in the image only because of these lists.

**4.** The driver model fails, before the banner:

```
initcall_run_f(): initcall initf_dm() failed
### ERROR ### Please RESET the board ###
```

It looks for its first driver in the list `driver`, and the list is empty
([`dm_init()`](uboot:drivers/core/root.c#L114-L118)). If a function you wrote is missing from U-Boot although its file
was compiled, look under `Discarded input sections` first.

To undo the change, run `git checkout arch/arm/cpu/u-boot.lds`.

</details>
