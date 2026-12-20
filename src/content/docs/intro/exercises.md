---
title: Exercises
description: Five exercises on the Chapter 1 lab, with answers.
post: "1.6"
uboot_version: v2026.10
sidebar:
  order: 6
---

These exercises need the builds from [Section 1.2](/understanding-uboot/intro/lab-setup/). Every command runs from `u-boot/`. Write down your own answer before
you open the one on the page, above all where an exercise asks you to predict something.

## Half the RAM

[Section 1.5](/understanding-uboot/intro/debug-toolkit/#a-crash-at-the-prompt) ran `qemu_arm` with
`-m 1G`. Its RAM went from `0x40000000` to `0x7fffffff`, and `md.l 0x80000000 1` crashed U-Boot because
`0x80000000` is outside the RAM. Now give the machine half as much RAM: start it with `-m 512M` in place
of `-m 1G`. Before you start it, work out from the numbers in Sections 1.2 and 1.5:

1. What will `bdinfo` print for `relocaddr`?
2. What is the last address of the RAM now, and which address do you give `md.l` to get the same crash?
3. Will `pc` in the crash report change? Will `reloc pc`?

Then run it and compare.

<details>
<summary>Answer</summary>

**1.** `relocaddr` is `0x5f6c6000`. 512 MiB is `0x20000000` bytes, so the top of the RAM is `0x20000000`
lower than with 1 GiB. U-Boot copies itself near the top, so its copy moves down by the same amount:
`0x7f6c6000 - 0x20000000 = 0x5f6c6000`.

```
=> bdinfo
...
relocaddr   = 0x5f6c6000
reloc off   = 0x5f6c6000
...
```

**2.** The RAM starts at `0x40000000` and is `0x20000000` bytes long, so its last address is `0x5fffffff`.
The next address, `0x60000000`, is already outside the RAM, and reading it crashes U-Boot:

```
=> md.l 0x60000000 1
data abort
pc : [<5f75b8b4>]	   lr : [<5f75b830>]
reloc pc : [<000958b4>]	   lr : [<00095830>]
...
```

**3.** `pc` changes and `reloc pc` does not. `pc` is an address in the copy in RAM, so it went down by
`0x20000000`, from `0x7f75b8b4` to `0x5f75b8b4`. `reloc pc` is an address in the ELF file, and you ran the
same build, so it is `0x958b4` as before. `addr2line` gives the same line of code, however much RAM the
board has.

</details>

## Keeping the environment

So far, what `saveenv` writes is lost when QEMU exits. To keep it, give the second flash bank a file on your PC. QEMU accepts only a 64 MiB
file here ([`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L137-L145)):

```sh
truncate -s 64M env.img
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin \
    -drive if=pflash,format=raw,index=1,file=env.img
```

`pflash` is QEMU's name for this kind of flash, and `index=1` is the second bank, since the first is
number 0.

1. Set `bootdelay` to 5, save the environment and quit QEMU. Start it again with the same
   `qemu-system-arm` command. Which lines of the log show that U-Boot used the saved environment?
2. Quit QEMU and look at the file with `hexdump -C env.img | head`. Find `bootdelay=5`. What are the four
   bytes in front of the first variable for?
3. Change the `5` to a `9` in the file itself. It is the byte at offset `0x8f`, which is 143 in decimal:

   ```sh
   printf 9 | dd of=env.img bs=1 seek=143 conv=notrunc
   ```

   What will the countdown start at on the next boot?

<details>
<summary>Answer</summary>

**1.** The `bad CRC` warning is gone, and the countdown starts at 5:

```
Loading Environment from Flash... OK
...
Hit any key to stop autoboot: 5
```

**2.** They are the CRC of the saved environment. U-Boot uses it at the next boot to check that the
contents of the flash are good:

```
$ hexdump -C env.img | head
00000000  64 f3 30 e8 61 72 63 68  3d 61 72 6d 00 62 61 75  |d.0.arch=arm.bau|
00000010  64 72 61 74 65 3d 31 31  35 32 30 30 00 62 6f 61  |drate=115200.boa|
...
00000080  20 2d 6c 62 00 62 6f 6f  74 64 65 6c 61 79 3d 35  | -lb.bootdelay=5|
...
```

A CRC is a number computed from a row of bytes. Change one of the bytes, and the CRC comes out different.
[Figure 1.6-1](#fig-envpack) shows how `saveenv` puts the CRC and the variables together
([`env_export()`](uboot:env/common.c#L582-L601)). To keep it small, this environment is only 16 bytes long
and has two variables, `a=1` and `b=2`.

<figure class="figure" id="fig-envpack" data-fig="envpack"><svg viewBox="0 0 770 322" role="img" aria-label="Packing an environment of 16 bytes"><defs><marker id="ah-envpack" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="75" y="18" text-anchor="middle" class="ts">variables in RAM</text><rect x="10" y="28" width="130" height="42" rx="4" class="mem"/><text x="75" y="45" text-anchor="middle" class="ts mono">a=1</text><text x="75" y="62" text-anchor="middle" class="ts mono">b=2</text><path d="M140,49 L268,49" class="ln" marker-end="url(#ah-envpack)"/><circle cx="205" cy="49" r="9" class="step"/><text x="205" y="53" text-anchor="middle" class="stept">1</text><text x="270" y="18" class="ts">12 bytes of data</text><rect x="270" y="28" width="40" height="42" rx="0" class="mem"/><text x="290" y="46" text-anchor="middle" class="ts mono">61</text><text x="290" y="63" text-anchor="middle" class="ts mono">a</text><rect x="310" y="28" width="40" height="42" rx="0" class="mem"/><text x="330" y="46" text-anchor="middle" class="ts mono">3d</text><text x="330" y="63" text-anchor="middle" class="ts mono">=</text><rect x="350" y="28" width="40" height="42" rx="0" class="mem"/><text x="370" y="46" text-anchor="middle" class="ts mono">31</text><text x="370" y="63" text-anchor="middle" class="ts mono">1</text><rect x="390" y="28" width="40" height="42" rx="0" class="mem"/><text x="410" y="46" text-anchor="middle" class="ts mono">00</text><rect x="430" y="28" width="40" height="42" rx="0" class="mem"/><text x="450" y="46" text-anchor="middle" class="ts mono">62</text><text x="450" y="63" text-anchor="middle" class="ts mono">b</text><rect x="470" y="28" width="40" height="42" rx="0" class="mem"/><text x="490" y="46" text-anchor="middle" class="ts mono">3d</text><text x="490" y="63" text-anchor="middle" class="ts mono">=</text><rect x="510" y="28" width="40" height="42" rx="0" class="mem"/><text x="530" y="46" text-anchor="middle" class="ts mono">32</text><text x="530" y="63" text-anchor="middle" class="ts mono">2</text><rect x="550" y="28" width="40" height="42" rx="0" class="mem"/><text x="570" y="46" text-anchor="middle" class="ts mono">00</text><rect x="590" y="28" width="40" height="42" rx="0" class="mem"/><text x="610" y="46" text-anchor="middle" class="ts mono">00</text><rect x="630" y="28" width="40" height="42" rx="0" class="mem"/><text x="650" y="46" text-anchor="middle" class="ts mono">00</text><rect x="670" y="28" width="40" height="42" rx="0" class="mem"/><text x="690" y="46" text-anchor="middle" class="ts mono">00</text><rect x="710" y="28" width="40" height="42" rx="0" class="mem"/><text x="730" y="46" text-anchor="middle" class="ts mono">00</text><rect x="120" y="112" width="140" height="34" rx="4" class="ub"/><text x="190" y="134" text-anchor="middle" class="ts">compute the CRC</text><path d="M330,70 L330,129 L262,129" class="ln" marker-end="url(#ah-envpack)"/><circle cx="295" cy="129" r="9" class="step"/><text x="295" y="133" text-anchor="middle" class="stept">2</text><path d="M190,146 L190,196" class="ln" marker-end="url(#ah-envpack)"/><path d="M510,70 L510,196" class="ln" marker-end="url(#ah-envpack)"/><circle cx="190" cy="170" r="9" class="step"/><text x="190" y="174" text-anchor="middle" class="stept">3</text><circle cx="510" cy="129" r="9" class="step"/><text x="510" y="133" text-anchor="middle" class="stept">3</text><text x="100" y="222" text-anchor="end" class="ts mono">0xbe25cce7</text><rect x="110" y="198" width="40" height="42" rx="0" class="ub"/><text x="130" y="216" text-anchor="middle" class="ts mono">e7</text><rect x="150" y="198" width="40" height="42" rx="0" class="ub"/><text x="170" y="216" text-anchor="middle" class="ts mono">cc</text><rect x="190" y="198" width="40" height="42" rx="0" class="ub"/><text x="210" y="216" text-anchor="middle" class="ts mono">25</text><rect x="230" y="198" width="40" height="42" rx="0" class="ub"/><text x="250" y="216" text-anchor="middle" class="ts mono">be</text><rect x="270" y="198" width="40" height="42" rx="0" class="mem"/><text x="290" y="216" text-anchor="middle" class="ts mono">61</text><text x="290" y="233" text-anchor="middle" class="ts mono">a</text><rect x="310" y="198" width="40" height="42" rx="0" class="mem"/><text x="330" y="216" text-anchor="middle" class="ts mono">3d</text><text x="330" y="233" text-anchor="middle" class="ts mono">=</text><rect x="350" y="198" width="40" height="42" rx="0" class="mem"/><text x="370" y="216" text-anchor="middle" class="ts mono">31</text><text x="370" y="233" text-anchor="middle" class="ts mono">1</text><rect x="390" y="198" width="40" height="42" rx="0" class="mem"/><text x="410" y="216" text-anchor="middle" class="ts mono">00</text><rect x="430" y="198" width="40" height="42" rx="0" class="mem"/><text x="450" y="216" text-anchor="middle" class="ts mono">62</text><text x="450" y="233" text-anchor="middle" class="ts mono">b</text><rect x="470" y="198" width="40" height="42" rx="0" class="mem"/><text x="490" y="216" text-anchor="middle" class="ts mono">3d</text><text x="490" y="233" text-anchor="middle" class="ts mono">=</text><rect x="510" y="198" width="40" height="42" rx="0" class="mem"/><text x="530" y="216" text-anchor="middle" class="ts mono">32</text><text x="530" y="233" text-anchor="middle" class="ts mono">2</text><rect x="550" y="198" width="40" height="42" rx="0" class="mem"/><text x="570" y="216" text-anchor="middle" class="ts mono">00</text><rect x="590" y="198" width="40" height="42" rx="0" class="mem"/><text x="610" y="216" text-anchor="middle" class="ts mono">00</text><rect x="630" y="198" width="40" height="42" rx="0" class="mem"/><text x="650" y="216" text-anchor="middle" class="ts mono">00</text><rect x="670" y="198" width="40" height="42" rx="0" class="mem"/><text x="690" y="216" text-anchor="middle" class="ts mono">00</text><rect x="710" y="198" width="40" height="42" rx="0" class="mem"/><text x="730" y="216" text-anchor="middle" class="ts mono">00</text><text x="526" y="180" class="ts">the 16 bytes to save</text><path d="M430,240 L430,280" class="ln" marker-end="url(#ah-envpack)"/><circle cx="430" cy="259" r="9" class="step"/><text x="430" y="263" text-anchor="middle" class="stept">4</text><rect x="110" y="282" width="640" height="34" rx="4" class="mem"/><text x="430" y="304" text-anchor="middle" class="ts">flash</text></svg><figcaption><span class="fig-num">Figure 1.6-1.</span> Packing an environment of 16 bytes.<ol><li>Write the variables one after the other, each ending in a zero byte, and fill the rest with zeros.</li><li>Compute the CRC of all 12 bytes. It is 0xbe25cce7.</li><li>Put the CRC in front of the data, lowest byte first.</li><li>Write the result to flash.</li></ol></figcaption></figure>

The environment in `env.img` is packed the same way, with 262140 bytes for the variables in place of 12.

**3.** It starts at 2, neither 5 nor 9:

```
*** Warning - bad CRC, using default environment
...
Hit any key to stop autoboot: 2
```

At start-up U-Boot computes the CRC of the variables again and compares it with the saved one. You changed a
variable but not the CRC, so the two differ. U-Boot cannot tell which byte is wrong, so it drops all the
saved variables and uses the default environment. To change a saved variable, use `setenv` and `saveenv`,
which computes a new CRC.

</details>

## Why the Orange Pi PC has no flinfo

This exercise compares the two Arm builds. `flinfo` prints the state of the NOR flash. It works on
`qemu_arm`:

```
=> flinfo

Bank # 1: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
...
```

Type it at the prompt of the Orange Pi PC, and U-Boot does not know the command:

```
=> flinfo
Unknown command 'flinfo' - try 'help'
```

You built both from the same source tree. Find out why only one of them has the command:

1. Which C file declares `flinfo`? Its short help text is `print FLASH memory information`.
2. Was that file compiled for `qemu_arm`? And for the Orange Pi PC?
3. `CONFIG_CMD_FLASH` is the setting that adds this file to a build. Is it on in the `.config` of each
   board? Why would you expect that, given the hardware of the two boards?

<details>
<summary>Answer</summary>

**1.** `cmd/flash.c`. Search for the help text with its quotes:

```
$ git grep -n '"print FLASH memory information"'
cmd/flash.c:657:	"print FLASH memory information",
```

**2.** Only for `qemu_arm`. Compiling `cmd/flash.c` leaves a `cmd/flash.o` in the build directory, and only
one of the two directories has it:

```
$ ls build-qemu_arm/cmd/flash.o
build-qemu_arm/cmd/flash.o
$ ls build-orangepi_pc/cmd/flash.o
ls: cannot access 'build-orangepi_pc/cmd/flash.o': No such file or directory
```

So the code of `flinfo` is in your source tree but not in the U-Boot that runs on the Orange Pi PC, and
typing the command there can only fail.

**3.** It is on for `qemu_arm` and off for the Orange Pi PC, whose `.config` does not mention it at all:

```
$ grep CONFIG_CMD_FLASH build-qemu_arm/.config
CONFIG_CMD_FLASH=y
$ grep CONFIG_CMD_FLASH build-orangepi_pc/.config
```

No line at all means the setting is not available for this board, because it depends on another setting that
is off. A setting that is available but off does have a line. `poweroff`, which this build also leaves out, is
one of those:

```
$ grep CONFIG_CMD_POWEROFF build-orangepi_pc/.config
# CONFIG_CMD_POWEROFF is not set
```

`CONFIG_CMD_FLASH` depends on a NOR flash driver ([`cmd/Kconfig`](uboot:cmd/Kconfig#L1218-L1221)).
`qemu_arm` runs from NOR flash and keeps its environment there, so its build has such a driver. The Orange
Pi PC boots from an SD card, and its build has none. [Section 2.1](/understanding-uboot/build-system/kconfig/#settings-that-need-each-other) explains how settings depend on each other.

When a board does not know a command you read about, check the same three things: the file, its `.o` and
the setting.

</details>

## Two lines of the log

In this exercise you stop U-Boot twice in one run: just before it prints `DRAM:`, and again just before it
prints `Net:`.

1. Which two functions print these lines in the boot log of `qemu_arm`? Both are in `common/`.
2. Where does U-Boot run when it prints each line, in flash or in RAM?
   [Figure 1.3-1](/understanding-uboot/intro/first-boot/#fig-log) shows it.
3. Start QEMU with `-s -S` and stop in both functions with GDB. What do you have to do between the first
   stop and the second?

<details>
<summary>Answer</summary>

**1.** [`announce_dram_init()`](uboot:common/board_f.c#L184-L188) and
[`initr_net()`](uboot:common/board_r.c#L499-L508). Search for the text, then look up from the line it finds
to the name of the function:

```
$ git grep -n '"DRAM:' common/
common/board_f.c:186:	puts("DRAM:  ");
$ git grep -n '"Net:' common/
common/board_r.c:501:	puts("Net:   ");
```

**2.** It prints `DRAM:` from flash, before relocation, and `Net:` from its copy in RAM, after it.

**3.** Load the symbols again, with `reloc off` added. For the first stop the addresses in the ELF file are
right, because U-Boot still runs in flash:

```
(gdb) target remote :1234
...
(gdb) break announce_dram_init
Breakpoint 1 at 0x2acc8: file ../common/board_f.c, line 186.
(gdb) continue

Breakpoint 1, announce_dram_init () at ../common/board_f.c:186
186		puts("DRAM:  ");
```

The QEMU terminal shows only the banner. `initr_net()` will run from the copy in RAM, so reload the symbols
now, then set the second breakpoint:

```
(gdb) symbol-file
...
(gdb) add-symbol-file build-qemu_arm/u-boot -o 0x7f6c6000
...
(gdb) break initr_net
Breakpoint 2 at 0x7f6f1400: file ../common/board_r.c, line 501.
(gdb) continue

Breakpoint 2, initr_net () at ../common/board_r.c:501
501		puts("Net:   ");
```

The last line in the QEMU terminal is now `No USB controllers found`, the one before `Net:`. The two
breakpoint addresses also tell you where U-Boot was each time: `0x2acc8` is in flash and `0x7f6f1400` is
near the top of RAM. Without the reload, the second breakpoint would be at an address in flash and would
never hit.

</details>

## A write that runs too far

Start `qemu_arm` with `-m 1G` again. The third argument of `mw` says how many numbers to write, so this
command writes `0x12345678` eight times, starting at `0x7ffffff0`. That address is in RAM, but U-Boot
crashes:

```
=> mw.l 0x7ffffff0 0x12345678 8
data abort
pc : [<7f6e22c4>]	   lr : [<7f75fa74>]
reloc pc : [<0001c2c4>]	   lr : [<00099a74>]
sp : 7e564e98  ip : 00000098	 fp : 7f6fa448
r10: 00000004  r9 : 7e685e80	 r8 : 00000004
r7 : 7e6b9c58  r6 : 12345678	 r5 : 00000004  r4 : 7ffffff0
r3 : 80000000  r2 : 00000010	 r1 : 00000000  r0 : 00000003
...
```

1. Which line of code failed?
2. Which of the registers `r0` to `r10` holds the address the CPU could not write to? How can you tell?
3. How many of the eight numbers did U-Boot write before it crashed?

Work out the third answer first, then check it with `md.l` at the prompt after the reset. QEMU keeps the
contents of the RAM across a reset.

<details>
<summary>Answer</summary>

**1.** Line 170 of `cmd/mem.c`. Look up `reloc pc` in the ELF file:

```
$ arm-linux-gnueabihf-addr2line -f -e build-qemu_arm/u-boot 0x1c2c4
do_mem_mw
.../u-boot/build-qemu_arm/../cmd/mem.c:170
```

The line is inside the loop of [`do_mem_mw()`](uboot:cmd/mem.c#L168-L178), the function behind `mw`:

```c showLineNumbers startLineNumber=168
	while (count-- > 0) {
		if (size == 4)
			*((u32 *)buf) = (u32)writeval;
```

Each time round, the loop writes one number at `buf` and then moves `buf` forward by the size of the
number, four bytes here.

**2.** `r3`, which holds `0x80000000`. The RAM ends at `0x7fffffff`, so this address is outside it. Two other
registers are easy to recognise: `r4` holds `0x7ffffff0`, the address you typed, which is inside the RAM,
and `r6` holds `0x12345678`, the number being written.

**3.** Four. From `0x7ffffff0` to the end of the RAM at `0x7fffffff` there are 16 bytes, room for four numbers of four
bytes. The fifth would go to `0x80000000`, and there U-Boot crashed. The first four are still there after the reset:

```
=> md.l 0x7ffffff0 4
7ffffff0: 12345678 12345678 12345678 12345678  xV4.xV4.xV4.xV4.
```

The start address was right and the count was too big. In U-Boot's own code, a loop that runs past the end
of a buffer can crash the same way, on a line that looks correct. When that happens, check where the loop
started and how far it was told to go.

</details>
