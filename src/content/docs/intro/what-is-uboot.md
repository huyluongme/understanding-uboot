---
title: What U-Boot is and where it sits
description: How an embedded board boots, from the BootROM to the kernel, and where U-Boot fits in.
post: "1.1"
uboot_version: v2026.10
sidebar:
  order: 1
---

This section follows an embedded board from power-on to the Linux kernel and shows which part of
that path is U-Boot. You need no setup to read it.

## What a bootloader does

[Figure 1.1-1](#fig-role) shows the job of a bootloader as three steps between power-on and Linux.

<figure class="figure" id="fig-role" data-fig="role"><svg viewBox="0 0 770 150" role="img" aria-label="What a bootloader does"><defs><marker id="ah-role" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="40" width="140" height="50" rx="4" class="note"/><text x="70" y="70" text-anchor="middle" class="t">Power on</text><text x="70" y="112" text-anchor="middle" class="ts">CPU at</text><text x="70" y="128" text-anchor="middle" class="ts">the reset vector</text><rect x="157" y="40" width="140" height="50" rx="4" class="ub"/><text x="227" y="63" text-anchor="middle" class="t">Set up</text><text x="227" y="79" text-anchor="middle" class="ts">the hardware</text><text x="227" y="112" text-anchor="middle" class="ts">clocks, DRAM,</text><text x="227" y="128" text-anchor="middle" class="ts">storage</text><path d="M140,65 L155,65" class="ln" marker-end="url(#ah-role)"/><circle cx="169" cy="40" r="9" class="step"/><text x="169" y="44" text-anchor="middle" class="stept">1</text><rect x="314" y="40" width="140" height="50" rx="4" class="ub"/><text x="384" y="63" text-anchor="middle" class="t">Copy the kernel</text><text x="384" y="79" text-anchor="middle" class="ts">into RAM</text><text x="384" y="112" text-anchor="middle" class="ts">from SD card,</text><text x="384" y="128" text-anchor="middle" class="ts">eMMC, network</text><path d="M297,65 L312,65" class="ln" marker-end="url(#ah-role)"/><circle cx="326" cy="40" r="9" class="step"/><text x="326" y="44" text-anchor="middle" class="stept">2</text><rect x="471" y="40" width="140" height="50" rx="4" class="ub"/><text x="541" y="63" text-anchor="middle" class="t">Jump to</text><text x="541" y="79" text-anchor="middle" class="ts">the kernel</text><text x="541" y="112" text-anchor="middle" class="ts">start of</text><text x="541" y="128" text-anchor="middle" class="ts">the kernel</text><path d="M454,65 L469,65" class="ln" marker-end="url(#ah-role)"/><circle cx="483" cy="40" r="9" class="step"/><text x="483" y="44" text-anchor="middle" class="stept">3</text><rect x="628" y="40" width="140" height="50" rx="4" class="os"/><text x="698" y="63" text-anchor="middle" class="t">Linux</text><text x="698" y="79" text-anchor="middle" class="ts">runs</text><text x="698" y="112" text-anchor="middle" class="ts">takes over</text><text x="698" y="128" text-anchor="middle" class="ts">the machine</text><path d="M611,65 L626,65" class="ln" marker-end="url(#ah-role)"/><path d="M157,26 L157,18 L611,18 L611,26" class="ln"/><text x="384" y="12" text-anchor="middle" class="ts">the bootloader (U-Boot)</text></svg><figcaption><span class="fig-num">Figure 1.1-1.</span> What a bootloader does.</figcaption></figure>

A Linux kernel cannot start itself. When the board is switched on, the CPU starts at a fixed
address. The program there has to set up the hardware, copy the kernel from storage into RAM and
jump to it. That program is the bootloader. Many bootloaders also have a command line, where you
can load files, look at memory and test the hardware.

U-Boot is the bootloader on many embedded Linux boards. Its [README](uboot:README#L9-L13) calls it
a boot loader that can "initialize and test the hardware or … download and run application code".
It grew out of PPCBoot, written for PowerPC boards, and ARMBoot, which brought it to ARM
([README](uboot:README#L67-L82)). Its full name is "Das U-Boot"
([README](uboot:README#L89-L91)).

## What U-Boot looks like

Here is U-Boot starting on the Orange Pi PC, the board this book uses as its example, and three
commands typed at its prompt. The board runs in QEMU, in the lab that
[Section 1.2](/understanding-uboot/intro/lab-setup/) sets up.

```
U-Boot SPL 2026.10 (Dec 06 2026 - 17:03:27 +0700)
DRAM: 1024 MiB
...
Trying to boot from MMC1

U-Boot 2026.10 (Dec 06 2026 - 17:03:27 +0700) Allwinner Technology

CPU:   Allwinner H3 (SUN8I 0000)
Model: Xunlong Orange Pi PC
DRAM:  1 GiB
...
MMC:   mmc@1c0f000: 0
...
Net:   eth0: ethernet@1c30000
...
Hit any key to stop autoboot: 0
=> version
U-Boot 2026.10 (Dec 06 2026 - 17:03:27 +0700) Allwinner Technology
arm-linux-gnueabihf-gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0
GNU ld (GNU Binutils for Ubuntu) 2.46
=> mmc info
Device: mmc@1c0f000
...
Mode: SD High Speed (50MHz)
...
Capacity: 64 MiB
Bus Width: 4-bit
...
=> help md
md - memory display

Usage:
md [.b, .w, .l] address [# of objects]
=>
```

- The first lines come from SPL, a small first piece of U-Boot. It sets up the RAM
  (`DRAM: 1024 MiB`) and loads the rest of U-Boot from the SD card. This section explains below
  why U-Boot comes in two pieces.
- The second banner is the full U-Boot. It lists what it found: the CPU, the board, the RAM, the
  SD card and the network.
- `Hit any key to stop autoboot` counts down. If nobody presses a key, U-Boot goes on to start the
  operating system. A key press stops it and gives the prompt, `=>`.
- At the prompt you type commands, as in a shell. `version` prints the version, `mmc info`
  describes the SD card and `help` explains a command.
  [Section 1.3](/understanding-uboot/intro/first-boot/) tries many more.

## What is on a board

[Figure 1.1-2](#fig-board) shows the Orange Pi PC as blocks. Many embedded boards look much the same.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 424" role="img" aria-label="An embedded board as blocks: the Orange Pi PC"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="386" rx="14" class="board"/><text x="16" y="24" class="tb">Board: Orange Pi PC</text><rect x="90" y="40" width="590" height="232" rx="10" class="soc"/><text x="104" y="62" class="tb">SoC (one chip): Allwinner H3</text><path d="M355,72 L355,66 L665,66 L665,72" class="ln"/><text x="510" y="60" text-anchor="middle" class="ts">work from power-on</text><rect x="105" y="76" width="230" height="52" rx="4" class="fw"/><text x="220" y="100" text-anchor="middle" class="t">CPU</text><text x="220" y="116" text-anchor="middle" class="ts">4 Cortex-A7 cores</text><rect x="355" y="76" width="150" height="52" rx="4" class="memry"/><text x="430" y="100" text-anchor="middle" class="t">BootROM</text><text x="430" y="116" text-anchor="middle" class="ts">32 KiB, read-only</text><rect x="520" y="76" width="145" height="52" rx="4" class="memry"/><text x="592.5" y="100" text-anchor="middle" class="t">SRAM</text><text x="592.5" y="116" text-anchor="middle" class="ts">64 KiB</text><path d="M153,160 L593,160" class="bus"/><text x="600" y="158" class="ts">on-chip</text><text x="600" y="172" class="ts">bus</text><path d="M220,128 L220,160" class="ln"/><path d="M430,128 L430,160" class="ln"/><path d="M592,128 L592,160" class="ln"/><path d="M153.0,160 L153.0,190" class="ln"/><rect x="105" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="153" y="221" text-anchor="middle" class="t">DRAM ctrl</text><path d="M153.0,242 L153.0,314" class="ln"/><rect x="105" y="314" width="96" height="56" rx="4" class="memry"/><text x="153" y="340" text-anchor="middle" class="t">DRAM chips</text><text x="153" y="356" text-anchor="middle" class="ts">2 × DDR3, 1 GiB</text><path d="M257.0,160 L257.0,190" class="ln"/><rect x="209" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="257" y="221" text-anchor="middle" class="t">MMC ctrl</text><path d="M257.0,242 L257.0,314" class="ln"/><rect x="209" y="314" width="96" height="56" rx="4" class="part"/><text x="257" y="340" text-anchor="middle" class="t">SD card slot</text><text x="257" y="356" text-anchor="middle" class="ts">the software</text><path d="M361.0,160 L361.0,190" class="ln"/><rect x="313" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="361" y="221" text-anchor="middle" class="t">UART</text><path d="M361.0,242 L361.0,314" class="ln"/><rect x="313" y="314" width="96" height="56" rx="4" class="part"/><text x="361" y="340" text-anchor="middle" class="t">serial pins</text><text x="361" y="356" text-anchor="middle" class="ts">“DEBUG”, UART0</text><path d="M465.0,160 L465.0,190" class="ln"/><rect x="417" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="465" y="221" text-anchor="middle" class="t">I2C</text><path d="M465.0,242 L465.0,314" class="ln"/><rect x="417" y="314" width="96" height="56" rx="4" class="part"/><text x="465" y="340" text-anchor="middle" class="t">regulator</text><text x="465" y="356" text-anchor="middle" class="ts">CPU voltage</text><path d="M593.0,160 L593.0,190" class="ln"/><rect x="521" y="190" width="144" height="52" rx="4" class="ctrl"/><text x="593" y="214" text-anchor="middle" class="t">more controllers</text><text x="593" y="230" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><path d="M593.0,242 L593.0,314" class="ln"/><rect x="521" y="314" width="144" height="56" rx="4" class="part"/><text x="593" y="340" text-anchor="middle" class="t">connectors</text><text x="593" y="356" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><circle cx="153" cy="272" r="4" class="step"/><circle cx="257" cy="272" r="4" class="step"/><circle cx="361" cy="272" r="4" class="step"/><circle cx="465" cy="272" r="4" class="step"/><circle cx="593" cy="272" r="4" class="step"/><text x="34" y="304" text-anchor="middle" class="ts">pins</text><path d="M50,296 L146,275" class="ln" marker-end="url(#ah-board)"/><rect x="2" y="404" width="14" height="14" rx="3" class="fw"/><text x="22" y="415" class="ts">CPU</text><rect x="67.8" y="404" width="14" height="14" rx="3" class="memry"/><text x="87.8" y="415" class="ts">memory</text><rect x="153.4" y="404" width="14" height="14" rx="3" class="ctrl"/><text x="173.4" y="415" class="ts">controller</text><rect x="265.4" y="404" width="14" height="14" rx="3" class="part"/><text x="285.4" y="415" class="ts">other parts on the board</text></svg><figcaption><span class="fig-num">Figure 1.1-2.</span> An embedded board as blocks: the Orange Pi PC.</figcaption></figure>

- **SoC** (system on chip): the main chip, here the Allwinner H3. It holds the CPU, some memory
  and the controllers.
- **CPU**: four Arm Cortex-A7 cores ([`sun8i-h3.dtsi`](uboot:arch/arm/dts/sun8i-h3.dtsi#L74-L75)),
  the part that runs code. The Cortex-A7 is a 32-bit CPU, so the Orange Pi PC is a 32-bit board.
- **BootROM**: 32 KiB of read-only memory holding a program from the chip vendor. It is the first
  code the CPU runs.
- **SRAM** (static RAM): 64 KiB of RAM inside the SoC. It works without any setup, so the first
  code keeps its data and stack there.
- **On-chip bus**: links the CPU to all the other blocks.
- **Controllers**: each one drives a kind of part outside the SoC. The DRAM controller drives the
  DRAM chips, the MMC (MultiMediaCard) controller the SD card, the UART (universal asynchronous
  receiver-transmitter) the serial pins, and I2C, a two-wire bus for small chips, the regulator.
- **Parts on the board**: 1 GiB of DRAM (dynamic RAM) in two DDR3 chips, the SD card slot, the
  serial pins, the voltage regulator and the connectors.

The DRAM is outside the SoC, so the CPU can use it only after the DRAM controller has been set up.
The CPU also cannot run code from the SD card. The MMC controller has to copy it into memory
first. The rest of this section depends on these two facts.

### Each block has a place in the address range

The CPU has no separate wire to each block. It sees one range of 32-bit addresses, from
`0x00000000` to `0xffffffff`, and each block owns a fixed part of it, chosen when the chip was
designed. [Figure 1.1-3](#fig-addrmap) shows where the main blocks of the Allwinner H3 sit.

<figure class="figure" id="fig-addrmap" data-fig="addrmap"><svg viewBox="0 0 770 400" role="img" aria-label="Where the blocks of the Allwinner H3 sit in the address range"><defs><marker id="ah-addrmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="160" width="100" height="60" rx="4" class="fw"/><text x="50" y="188" text-anchor="middle" class="t">CPU</text><text x="50" y="204" text-anchor="middle" class="ts">reads, writes</text><path d="M100,190 L140,190" class="ln" marker-end="url(#ah-addrmap)"/><path d="M150,24 L150,364" class="bus"/><text x="150" y="394" text-anchor="middle" class="ts">on-chip bus</text><text x="200" y="14" class="ts">addresses the CPU sees</text><text x="480" y="30" class="ts mono">0xffffffff</text><rect x="200" y="24" width="270" height="40" rx="4" class="memry"/><text x="335" y="42" text-anchor="middle" class="t">BootROM</text><text x="335" y="58" text-anchor="middle" class="ts">32 KiB</text><text x="480" y="64" class="ts mono">0xffff0000</text><path d="M150,44.0 L198,44.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="44" r="4" class="step"/><rect x="200" y="96" width="270" height="90" rx="4" class="memry"/><text x="335" y="139" text-anchor="middle" class="t">DRAM window</text><text x="335" y="155" text-anchor="middle" class="ts">→ DRAM controller → DDR3 chips</text><text x="480" y="186" class="ts mono">0x40000000</text><path d="M150,141.0 L198,141.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="141" r="4" class="step"/><rect x="200" y="344" width="270" height="34" rx="4" class="memry"/><text x="335" y="366" text-anchor="middle" class="t">SRAM, 64 KiB</text><text x="480" y="378" class="ts mono">0x00000000</text><path d="M150,361.0 L198,361.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="361" r="4" class="step"/><text x="480" y="110" class="ts mono">0xbfffffff</text><text x="335" y="84" text-anchor="middle" class="ts">⋮</text><text x="335" y="205" text-anchor="middle" class="ts">⋮</text><rect x="200" y="214" width="270" height="112" rx="4" class="ctrl"/><text x="210" y="232" class="ts">controller registers</text><path d="M150,270 L198,270" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="270" r="4" class="step"/><rect x="212" y="240" width="246" height="24" rx="4" class="mem"/><text x="335" y="257" text-anchor="middle" class="ts">DRAM controller</text><text x="480" y="256" class="ts mono">0x01c62000</text><rect x="212" y="267" width="246" height="24" rx="4" class="mem"/><text x="335" y="284" text-anchor="middle" class="ts">UART</text><text x="480" y="283" class="ts mono">0x01c28000</text><rect x="212" y="294" width="246" height="24" rx="4" class="mem"/><text x="335" y="311" text-anchor="middle" class="ts">MMC controller</text><text x="480" y="310" class="ts mono">0x01c0f000</text><rect x="582" y="140" width="14" height="14" rx="3" class="memry"/><text x="602" y="151" class="tb">memory</text><text x="602" y="169" class="ts">holds data</text><rect x="582" y="190" width="14" height="14" rx="3" class="ctrl"/><text x="602" y="201" class="tb">registers</text><text x="602" y="219" class="ts">settings and commands</text></svg><figcaption><span class="fig-num">Figure 1.1-3.</span> Where the blocks of the Allwinner H3 sit in the address range.</figcaption></figure>

The CPU has only two ways to talk to a block: read from an address, or write to one. It puts the
address on the bus, and the bus passes the read or write to the block that owns that address. What
the block does with it depends on its kind:

- In memory (the SRAM, the DRAM and the BootROM), an address holds data. A write stores a value,
  and a read gives it back.
- In a controller, an address is a register. A value written there is a setting or a command, and
  a read reports the controller's state. Each controller has its registers at a fixed address, the
  UART's at `0x01c28000` for example
  ([`sunxi-h3-h5.dtsi`](uboot:arch/arm/dts/sunxi-h3-h5.dtsi#L703)).

So the CPU needs no special instructions to drive hardware. Sending a character out of the UART
means writing it to a UART register, and most of U-Boot's drivers are built on reads and writes
like this.

### Example: the DRAM

The DRAM controller owns two parts of the address range: its registers from `0x01c62000`
([`cpu_sun4i.h`](uboot:arch/arm/include/asm/arch-sunxi/cpu_sun4i.h#L119)) and the DRAM window,
`0x40000000`-`0xbfffffff`. [Figure 1.1-4](#fig-ramwrite) shows a write to each.

<figure class="figure" id="fig-ramwrite" data-fig="ramwrite"><svg viewBox="0 0 770 216" role="img" aria-label="The DRAM controller, reached at two addresses"><defs><marker id="ah-ramwrite" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="0" width="585" height="212" rx="10" class="soc"/><text x="14" y="22" class="tb">SoC (Allwinner H3)</text><rect x="15" y="74" width="100" height="96" rx="4" class="fw"/><text x="65" y="120" text-anchor="middle" class="t">CPU</text><text x="65" y="136" text-anchor="middle" class="ts">runs the code</text><path d="M150,46 L150,190" class="bus"/><text x="150" y="205" text-anchor="middle" class="ts">on-chip bus</text><rect x="320" y="34" width="250" height="166" rx="8" class="ctrl"/><text x="332" y="54" class="tb">DRAM controller</text><rect x="332" y="64" width="226" height="52" rx="4" class="mem"/><text x="445" y="88" text-anchor="middle" class="t">registers from 0x01c62000</text><text x="445" y="104" text-anchor="middle" class="ts">settings: chip type, bus width</text><rect x="332" y="128" width="226" height="56" rx="4" class="mem"/><text x="445" y="154" text-anchor="middle" class="t">DRAM window</text><text x="445" y="170" text-anchor="middle" class="ts">0x40000000 – 0xbfffffff</text><path d="M115,90 L330,90" class="ln" marker-end="url(#ah-ramwrite)"/><circle cx="150" cy="90" r="4" class="step"/><circle cx="170" cy="78" r="9" class="step"/><text x="170" y="82" text-anchor="middle" class="stept">1</text><text x="184" y="82" class="ts">write to 0x01c62000</text><path d="M115,156 L330,156" class="ln" marker-end="url(#ah-ramwrite)"/><circle cx="150" cy="156" r="4" class="step"/><circle cx="170" cy="144" r="9" class="step"/><text x="170" y="148" text-anchor="middle" class="stept">2</text><text x="184" y="148" class="ts">write to 0x42000000</text><rect x="625" y="120" width="145" height="72" rx="8" class="memry"/><text x="697.5" y="142" text-anchor="middle" class="tb">DDR3 chips, 1 GiB</text><text x="697.5" y="162" text-anchor="middle" class="ts">0x12345678 stored</text><text x="697.5" y="178" text-anchor="middle" class="ts">at byte 0x02000000</text><path d="M558,156 L623,156" class="ln" marker-end="url(#ah-ramwrite)"/><path d="M558,80 L697,80 L697,118" class="ln dash" marker-end="url(#ah-ramwrite)"/><text x="592" y="72" class="ts">how the chips are driven</text></svg><figcaption><span class="fig-num">Figure 1.1-4.</span> The DRAM controller, reached at two addresses.</figcaption></figure>

1. SPL writes the controller's settings into its registers: the type of the chips, the bus width
   and the size ([`mctl_set_cr()`](uboot:arch/arm/mach-sunxi/dram_sunxi_dw.c#L385)). Until then
   the controller does not know which chips are on the board, and the DRAM cannot be used.
2. A program writes `0x12345678` to `0x42000000`. The address is in the DRAM window, so the bus
   passes the write to the controller. The controller takes away the start of the window and
   stores the value in the DDR3 chips, at byte `0x02000000`.

Both are ordinary writes. Only the address decides whether the value becomes a setting or data in
the RAM. This board has 1 GiB of DRAM, so only `0x40000000`-`0x7fffffff` has RAM behind it. In
[Section 1.3](/understanding-uboot/intro/first-boot/) you make a write like the second one by hand.

## At power-on

When power comes on, the CPU fetches its first instruction from a fixed address, the reset
vector. On the Orange Pi PC that is `0xffff0000`, the start of the BootROM.
[Figure 1.1-5](#fig-poweron) follows what happens next.

<figure class="figure" id="fig-poweron" data-fig="poweron"><svg viewBox="0 0 770 200" role="img" aria-label="Orange Pi PC at power-on"><defs><marker id="ah-poweron" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="24" width="138" height="64" rx="4" class="note"/><text x="69" y="61" text-anchor="middle" class="t">Power on</text><rect x="158" y="24" width="138" height="64" rx="8" class="fw"/><text x="227" y="42" text-anchor="middle" class="tb">CPU</text><text x="227" y="62" text-anchor="middle" class="ts">first instruction</text><text x="227" y="78" text-anchor="middle" class="ts">at 0xffff0000</text><path d="M138,56 L156,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="316" y="24" width="138" height="64" rx="8" class="run"/><text x="385" y="42" text-anchor="middle" class="tb">BootROM</text><text x="385" y="62" text-anchor="middle" class="ts">runs in place,</text><text x="385" y="78" text-anchor="middle" class="ts">from the ROM</text><path d="M296,56 L314,56" class="ln" marker-end="url(#ah-poweron)"/><text x="316" y="16" class="ta">running</text><rect x="474" y="24" width="138" height="64" rx="8" class="ctrl"/><text x="543" y="42" text-anchor="middle" class="tb">MMC controller</text><text x="543" y="62" text-anchor="middle" class="ts">reads the boot image</text><text x="543" y="78" text-anchor="middle" class="ts">from the SD card</text><path d="M454,56 L472,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="632" y="24" width="138" height="64" rx="8" class="memry"/><text x="701" y="42" text-anchor="middle" class="tb">SRAM</text><text x="701" y="62" text-anchor="middle" class="ts">gets a copy of</text><text x="701" y="78" text-anchor="middle" class="ts">the image, runs it</text><path d="M612,56 L630,56" class="ln" marker-end="url(#ah-poweron)"/><text x="0" y="128" class="ts">At this moment:</text><rect x="0" y="140" width="182" height="48" rx="4" class="memry"/><text x="91" y="162" text-anchor="middle" class="t">BootROM</text><text x="91" y="178" text-anchor="middle" class="ts">works, runs in place</text><rect x="196" y="140" width="182" height="48" rx="4" class="memry"/><text x="287" y="162" text-anchor="middle" class="t">SRAM</text><text x="287" y="178" text-anchor="middle" class="ts">works, 64 KiB</text><rect x="392" y="140" width="182" height="48" rx="4" class="note"/><text x="483" y="162" text-anchor="middle" class="t">DRAM</text><text x="483" y="178" text-anchor="middle" class="ts">not set up yet</text><rect x="588" y="140" width="182" height="48" rx="4" class="part"/><text x="679" y="162" text-anchor="middle" class="t">SD card</text><text x="679" y="178" text-anchor="middle" class="ts">holds data, runs no code</text></svg><figcaption><span class="fig-num">Figure 1.1-5.</span> Orange Pi PC at power-on.</figcaption></figure>

The CPU runs the BootROM straight from the ROM. At this point only the SRAM can hold anything
new. The DRAM is not set up, and code on the SD card cannot run. So the BootROM reads a small boot
image from the card through the MMC controller, copies it into SRAM and jumps to it.

Many boards boot this way. The bootloader is kept in SPI NOR flash or at the start of an SD card,
an eMMC (a soldered-on chip that works like an SD card) or a NAND flash. The CPU cannot run code
from any of them, so the first piece of the bootloader is copied into SRAM and has to fit there.

## BootROM, SPL and U-Boot

U-Boot handles the size limit by being built twice: a small SPL that fits in SRAM, and the full
U-Boot. [Figure 1.1-6](#fig-stages) shows the chain on the Orange Pi PC.

<div class="figure-side">

<figure class="figure" id="fig-stages" data-fig="stages"><svg viewBox="0 0 236 400" role="img" aria-label="Stages of the Orange Pi PC boot"><defs><marker id="ah-stages" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="4" y="4" width="228" height="72" rx="8" class="rom"/><text x="118" y="26" text-anchor="middle" class="tb">BootROM</text><text x="118" y="46" text-anchor="middle" class="ts">stored in ROM, in the SoC</text><text x="118" y="62" text-anchor="middle" class="ts">runs from ROM</text><rect x="4" y="104" width="228" height="72" rx="8" class="ub"/><text x="118" y="126" text-anchor="middle" class="tb">U-Boot SPL</text><text x="118" y="146" text-anchor="middle" class="ts">stored on the SD card</text><text x="118" y="162" text-anchor="middle" class="ts">runs from SRAM</text><path d="M118,76 L118,102" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="204" width="228" height="72" rx="8" class="ub"/><text x="118" y="226" text-anchor="middle" class="tb">U-Boot</text><text x="118" y="246" text-anchor="middle" class="ts">stored on the SD card</text><text x="118" y="262" text-anchor="middle" class="ts">runs from DRAM</text><path d="M118,176 L118,202" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="304" width="228" height="72" rx="8" class="os"/><text x="118" y="326" text-anchor="middle" class="tb">Linux kernel</text><text x="118" y="346" text-anchor="middle" class="ts">on the SD card or network</text><text x="118" y="362" text-anchor="middle" class="ts">runs from DRAM</text><path d="M118,276 L118,302" class="ln" marker-end="url(#ah-stages)"/></svg><figcaption><span class="fig-num">Figure 1.1-6.</span> Stages of the Orange Pi PC boot.</figcaption></figure>

- **BootROM**: tries the boot sources in turn, finds a valid image and copies it into SRAM.
  Vendors also call it the ROM code.
- **U-Boot SPL** (Secondary Program Loader): runs from SRAM. It sets up the DRAM controller,
  copies U-Boot from the SD card into DRAM and starts it. On this board it must stay under 24 KiB.
- **U-Boot**: runs from DRAM and is about 530 KiB. It sets up the rest of the hardware, loads the
  kernel and the device tree (DTB), a file that describes the board's hardware, into DRAM and starts
  the kernel.
- **Linux kernel**: runs from DRAM and takes over the machine. It mounts the root filesystem and
  runs `init`, the first program in user space.

</div>

U-Boot's documentation gives the same reason for the split: the full binary "may be too large to
be loaded directly by the Boot ROM" ([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L6-L7)). The
full U-Boot is called U-Boot proper to tell it apart from SPL. The boot log above shows both, the
`U-Boot SPL` banner first, then the banner of U-Boot proper.

[Figure 1.1-7](#fig-soc) goes through the same steps on the chip, one panel per step.

<figure class="figure" id="fig-soc" data-fig="soc"><svg viewBox="0 0 770 544" role="img" aria-label="Booting the Orange Pi PC, step by step"><defs><marker id="ah-soc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><circle cx="12" cy="10" r="9" class="step"/><text x="12" y="14" text-anchor="middle" class="stept">1</text><text x="28" y="15" class="t">BootROM runs, from ROM: it copies SPL from the SD card into SRAM.</text><rect x="10" y="30" width="440" height="120" rx="8" class="note"/><text x="20" y="48" class="ts">SoC (Allwinner H3)</text><rect x="25" y="76" width="110" height="40" rx="4" class="run"/><text x="80" y="101" text-anchor="middle" class="t">BootROM</text><text x="25" y="70" class="ta">running</text><rect x="165" y="38" width="270" height="56" rx="4" class="mem"/><text x="175" y="60" class="ts">SRAM</text><rect x="265" y="44" width="160" height="44" rx="4" class="ub"/><text x="345" y="71" text-anchor="middle" class="t">SPL</text><rect x="165" y="110" width="270" height="32" rx="4" class="mem"/><text x="300" y="131" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="30" width="286" height="48" rx="4" class="note"/><text x="490" y="50" class="ts">DRAM</text><text x="650" y="59" text-anchor="middle" class="ts">not usable yet</text><rect x="480" y="108" width="286" height="48" rx="4" class="mem"/><text x="490" y="137" class="ts">SD card</text><rect x="535" y="115" width="52" height="34" rx="4" class="ub"/><text x="561" y="137" text-anchor="middle" class="ts">SPL</text><rect x="593" y="115" width="70" height="34" rx="4" class="ub"/><text x="628" y="137" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="115" width="92" height="34" rx="4" class="os"/><text x="715" y="137" text-anchor="middle" class="ts">kernel, DTB</text><path d="M561,115 L561,94 L470,94 L470,66 L427,66" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="188" r="9" class="step"/><text x="12" y="192" text-anchor="middle" class="stept">2</text><text x="28" y="193" class="t">SPL runs, from SRAM: it sets up the DRAM controller, then copies U-Boot into DRAM.</text><rect x="10" y="208" width="440" height="120" rx="8" class="note"/><text x="20" y="226" class="ts">SoC (Allwinner H3)</text><rect x="25" y="254" width="110" height="40" rx="4" class="rom"/><text x="80" y="279" text-anchor="middle" class="t">BootROM</text><rect x="165" y="216" width="270" height="56" rx="4" class="mem"/><text x="175" y="238" class="ts">SRAM</text><rect x="265" y="222" width="160" height="44" rx="4" class="run"/><text x="345" y="249" text-anchor="middle" class="t">SPL</text><text x="175" y="258" class="ta">running</text><rect x="165" y="288" width="270" height="32" rx="4" class="mem"/><text x="300" y="309" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="208" width="286" height="48" rx="4" class="mem"/><text x="490" y="228" class="ts">DRAM</text><rect x="593" y="215" width="70" height="34" rx="4" class="ub"/><text x="628" y="237" text-anchor="middle" class="ts">U-Boot</text><rect x="480" y="286" width="286" height="48" rx="4" class="mem"/><text x="490" y="315" class="ts">SD card</text><rect x="535" y="293" width="52" height="34" rx="4" class="ub"/><text x="561" y="315" text-anchor="middle" class="ts">SPL</text><rect x="593" y="293" width="70" height="34" rx="4" class="ub"/><text x="628" y="315" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="293" width="92" height="34" rx="4" class="os"/><text x="715" y="315" text-anchor="middle" class="ts">kernel, DTB</text><path d="M345,266 L345,286" class="ln" marker-end="url(#ah-soc)"/><text x="355" y="282" class="ts">set up</text><path d="M628,293 L628,251" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="366" r="9" class="step"/><text x="12" y="370" text-anchor="middle" class="stept">3</text><text x="28" y="371" class="t">U-Boot runs, from DRAM: it loads the kernel and the DTB into DRAM, then jumps to the kernel.</text><rect x="10" y="386" width="440" height="120" rx="8" class="note"/><text x="20" y="404" class="ts">SoC (Allwinner H3)</text><rect x="25" y="432" width="110" height="40" rx="4" class="rom"/><text x="80" y="457" text-anchor="middle" class="t">BootROM</text><rect x="165" y="394" width="270" height="56" rx="4" class="mem"/><text x="175" y="416" class="ts">SRAM</text><rect x="265" y="400" width="160" height="44" rx="4" class="ub"/><text x="345" y="427" text-anchor="middle" class="t">SPL</text><rect x="165" y="466" width="270" height="32" rx="4" class="mem"/><text x="300" y="487" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="386" width="286" height="48" rx="4" class="mem"/><text x="490" y="406" class="ts">DRAM</text><rect x="593" y="393" width="70" height="34" rx="4" class="run"/><text x="628" y="415" text-anchor="middle" class="ts">U-Boot</text><text x="490" y="424" class="ta">running</text><rect x="669" y="393" width="92" height="34" rx="4" class="os"/><text x="715" y="415" text-anchor="middle" class="ts">kernel, DTB</text><rect x="480" y="464" width="286" height="48" rx="4" class="mem"/><text x="490" y="493" class="ts">SD card</text><rect x="535" y="471" width="52" height="34" rx="4" class="ub"/><text x="561" y="493" text-anchor="middle" class="ts">SPL</text><rect x="593" y="471" width="70" height="34" rx="4" class="ub"/><text x="628" y="493" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="471" width="92" height="34" rx="4" class="os"/><text x="715" y="493" text-anchor="middle" class="ts">kernel, DTB</text><path d="M715,471 L715,429" class="ln" marker-end="url(#ah-soc)"/><rect x="10" y="526" width="14" height="14" rx="3" class="ub"/><text x="30" y="537" class="ts">built from U-Boot source</text><rect x="214.4" y="526" width="14" height="14" rx="3" class="os"/><text x="234.4" y="537" class="ts">operating system</text></svg><figcaption><span class="fig-num">Figure 1.1-7.</span> Booting the Orange Pi PC, step by step.</figcaption></figure>

Step 2 in the figure, setting up the DRAM, works like this. SPL knows the type of the chips from the build, finds the bus width
and the size by writing to the RAM and checking what comes back, and writes the result into the
DRAM controller's registers ([`sunxi_dram_init()`](uboot:arch/arm/mach-sunxi/dram_sunxi_dw.c#L825)).
The `DRAM: 1024 MiB` line in the boot log is the size it found
([`board.c`](uboot:board/sunxi/board.c#L655-L657)). Section 8.3 goes through this code.

## How the BootROM finds an image

Before it can load anything, the BootROM has to find an image. [Figure 1.1-8](#fig-bootrom) shows the
order in which the Allwinner H3 looks.

<figure class="figure" id="fig-bootrom" data-fig="bootrom"><svg viewBox="0 0 770 400" role="img" aria-label="How the Allwinner H3's BootROM finds an image"><defs><marker id="ah-bootrom" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="60" y="6" width="180" height="34" rx="4" class="rom"/><text x="150" y="28" text-anchor="middle" class="t">Reset</text><path d="M150,40 L150,62" class="ln" marker-end="url(#ah-bootrom)"/><polygon points="40,88 64,64 236,64 260,88 236,112 64,112" class="mem"/><text x="150" y="86" text-anchor="middle" class="t">SD card</text><text x="150" y="102" text-anchor="middle" class="ts">valid image?</text><path d="M260,88 L338,88" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="82" text-anchor="middle" class="ts">Yes</text><rect x="340" y="68" width="170" height="40" rx="4" class="ub"/><text x="425" y="93" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,88 L568,88" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="68" width="130" height="40" rx="4" class="ub"/><text x="635" y="93" text-anchor="middle" class="ts">run it</text><path d="M150,112 L150,134" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="128" class="ts">No</text><polygon points="40,160 64,136 236,136 260,160 236,184 64,184" class="mem"/><text x="150" y="158" text-anchor="middle" class="t">NAND flash</text><text x="150" y="174" text-anchor="middle" class="ts">valid image?</text><path d="M260,160 L338,160" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="154" text-anchor="middle" class="ts">Yes</text><rect x="340" y="140" width="170" height="40" rx="4" class="ub"/><text x="425" y="165" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,160 L568,160" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="140" width="130" height="40" rx="4" class="ub"/><text x="635" y="165" text-anchor="middle" class="ts">run it</text><path d="M150,184 L150,206" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="200" class="ts">No</text><polygon points="40,232 64,208 236,208 260,232 236,256 64,256" class="mem"/><text x="150" y="230" text-anchor="middle" class="t">eMMC</text><text x="150" y="246" text-anchor="middle" class="ts">valid image?</text><path d="M260,232 L338,232" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="226" text-anchor="middle" class="ts">Yes</text><rect x="340" y="212" width="170" height="40" rx="4" class="ub"/><text x="425" y="237" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,232 L568,232" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="212" width="130" height="40" rx="4" class="ub"/><text x="635" y="237" text-anchor="middle" class="ts">run it</text><path d="M150,256 L150,278" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="272" class="ts">No</text><polygon points="40,304 64,280 236,280 260,304 236,328 64,328" class="mem"/><text x="150" y="302" text-anchor="middle" class="t">SPI NOR flash</text><text x="150" y="318" text-anchor="middle" class="ts">valid image?</text><path d="M260,304 L338,304" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="298" text-anchor="middle" class="ts">Yes</text><rect x="340" y="284" width="170" height="40" rx="4" class="ub"/><text x="425" y="309" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,304 L568,304" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="284" width="130" height="40" rx="4" class="ub"/><text x="635" y="309" text-anchor="middle" class="ts">run it</text><path d="M150,328 L150,350" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="344" class="ts">No</text><rect x="40" y="352" width="220" height="44" rx="4" class="note"/><text x="150" y="372" text-anchor="middle" class="t">FEL</text><text x="150" y="388" text-anchor="middle" class="ts">wait for a computer on USB</text></svg><figcaption><span class="fig-num">Figure 1.1-8.</span> How the Allwinner H3's BootROM finds an image.</figcaption></figure>

The BootROM looks for the image 8 KiB from the start of the SD card, and on the Allwinner H3 also
at 128 KiB ([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L128)). SPI NOR flash comes last
([`board.c`](uboot:arch/arm/mach-sunxi/board.c#L287-L289),
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L242-L245)). A valid image starts with an eGON
header that holds a checksum ([`sunxi_image.h`](uboot:include/sunxi_image.h#L35-L39)). Other SoCs
read the boot source from boot mode pins on the board instead, as TI's AM62x does
([`am62x_sk.rst`](uboot:doc/board/ti/am62x_sk.rst#L272-L274)).

If no source has a valid image, the Allwinner H3 goes into FEL, the chip's recovery mode. A computer on the
USB port can then write code into memory and run it
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L278-L283)), which is how a board with a broken
bootloader is brought back.

## Where each stage sits in memory

[Figure 1.1-9](#fig-memory) follows one boot of the Orange Pi PC through memory.

<figure class="figure" id="fig-memory" data-fig="memory"><svg viewBox="0 0 775 390" role="img" aria-label="Orange Pi PC: where each stage is loaded"><defs><marker id="ah-memory" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="20" y="40" class="tb">SD card</text><rect x="20" y="50" width="150" height="210" rx="6" class="mem"/><rect x="30" y="62" width="130" height="40" rx="6" class="ub"/><text x="40" y="78" class="ts mono">8 KiB</text><text x="40" y="95" class="t">SPL</text><rect x="30" y="112" width="130" height="40" rx="6" class="ub"/><text x="40" y="128" class="ts mono">40 KiB</text><text x="40" y="145" class="t">u-boot.img</text><rect x="30" y="190" width="130" height="55" rx="6" class="os"/><text x="40" y="211" class="t">OS files</text><text x="40" y="227" class="ts">kernel, DTB,</text><text x="40" y="240" class="ts">initramfs</text><rect x="260" y="62" width="170" height="40" rx="6" class="rom"/><text x="272" y="79" class="t">BootROM</text><text x="272" y="95" class="ts">in the chip, runs first</text><text x="260" y="182" class="tb">on-chip SRAM</text><rect x="260" y="192" width="170" height="118" rx="6" class="mem"/><rect x="270" y="202" width="150" height="40" rx="6" class="ub"/><text x="280" y="218" class="ts mono">0x00044000</text><text x="280" y="235" class="t">PSCI code</text><rect x="270" y="258" width="150" height="40" rx="6" class="ub"/><text x="280" y="274" class="ts mono">0x00000060</text><text x="280" y="291" class="t">SPL</text><text x="520" y="40" class="tb">DRAM</text><text x="570" y="40" class="ts mono">0x40000000 – 0x7fffffff</text><rect x="520" y="50" width="210" height="290" rx="6" class="mem"/><rect x="530" y="60" width="190" height="40" rx="6" class="ub"/><text x="540" y="76" class="ts mono">0x7df88000</text><text x="540" y="93" class="t">U-Boot after relocation</text><rect x="530" y="147" width="190" height="40" rx="6" class="ub"/><text x="540" y="163" class="ts mono">0x4a000000</text><text x="540" y="180" class="t">U-Boot as loaded by SPL</text><rect x="530" y="230" width="190" height="30" rx="6" class="os"/><text x="540" y="250" class="ts mono">0x43400000</text><text x="640" y="250" class="t">initramfs</text><rect x="530" y="264" width="190" height="30" rx="6" class="os"/><text x="540" y="284" class="ts mono">0x43000000</text><text x="640" y="284" class="t">DTB</text><rect x="530" y="298" width="190" height="30" rx="6" class="os"/><text x="540" y="318" class="ts mono">0x42000000</text><text x="640" y="318" class="t">kernel</text><path d="M160,82 C215,82 215,278 268,278" class="ln" marker-end="url(#ah-memory)"/><circle cx="214" cy="180" r="9" class="step"/><text x="214" y="184" text-anchor="middle" class="stept">1</text><path d="M420,268 L518,215" class="ln" marker-end="url(#ah-memory)"/><circle cx="470" cy="241" r="9" class="step"/><text x="470" y="245" text-anchor="middle" class="stept">2</text><path d="M160,132 L528,167" class="ln" marker-end="url(#ah-memory)"/><circle cx="345" cy="150" r="9" class="step"/><text x="345" y="154" text-anchor="middle" class="stept">3</text><path d="M720,167 L748,167 L748,80 L722,80" class="ln dash" marker-end="url(#ah-memory)"/><circle cx="748" cy="123" r="9" class="step"/><text x="748" y="127" text-anchor="middle" class="stept">4</text><path d="M95,245 L95,372 L500,372 L500,279 L528,279" class="ln" marker-end="url(#ah-memory)"/><circle cx="300" cy="372" r="9" class="step"/><text x="300" y="376" text-anchor="middle" class="stept">5</text></svg><figcaption><span class="fig-num">Figure 1.1-9.</span> Orange Pi PC: where each stage is loaded.<ol><li>BootROM copies SPL into SRAM.</li><li>SPL sets up the DRAM controller.</li><li>SPL copies u-boot.img into DRAM.</li><li>U-Boot moves itself to the top of DRAM (relocation).</li><li>U-Boot loads the OS files and jumps to the kernel.</li></ol></figcaption></figure>

SPL runs from SRAM, and everything after it runs from DRAM. SPL loads U-Boot at the address it was
built for, `0x4a000000`. U-Boot then moves itself to the top of DRAM
([`memory.rst`](uboot:doc/develop/memory.rst#L18-L24)), a step called relocation that
Section 3.5 explains. The kernel, the device tree and the initramfs, a small root filesystem
loaded into RAM, go low in DRAM.

## Other ways to boot

Not every machine has a BootROM. The simplest put the bootloader at the reset vector, in flash the
CPU can run code from. The lab's `qemu_arm` works this way, as [Figure 1.1-10](#fig-reset) shows.

<figure class="figure" id="fig-reset" data-fig="reset"><svg viewBox="0 0 770 300" role="img" aria-label="The simple case: qemu_arm, with U-Boot in flash at the reset vector"><defs><marker id="ah-reset" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="300" y="22" class="tb">qemu_arm</text><rect x="300" y="40" width="170" height="100" rx="4" class="mem"/><text x="385" y="88" text-anchor="middle" class="t">RAM, 1 GiB</text><text x="385" y="104" text-anchor="middle" class="ts">works from power-on</text><text x="205" y="48" class="ts mono">0x7fffffff</text><text x="205" y="140" class="ts mono">0x40000000</text><text x="385" y="172" text-anchor="middle" class="ts">⋮</text><rect x="300" y="190" width="170" height="92" rx="4" class="mem"/><text x="385" y="210" text-anchor="middle" class="ts">flash, 64 MiB</text><rect x="312" y="230" width="146" height="40" rx="4" class="ub"/><text x="385" y="255" text-anchor="middle" class="t">U-Boot</text><text x="205" y="198" class="ts mono">0x03ffffff</text><text x="205" y="282" class="ts mono">0x00000000</text><circle cx="458" cy="270" r="4" class="step"/><path d="M590,270 L466,270" class="ln" marker-end="url(#ah-reset)"/><text x="600" y="266" class="t">reset vector:</text><text x="600" y="284" class="ts">the CPU starts here</text></svg><figcaption><span class="fig-num">Figure 1.1-10.</span> The simple case: qemu_arm, with U-Boot in flash at the reset vector.</figcaption></figure>

The reset vector is address 0 and the flash there holds U-Boot, so U-Boot runs first. There is no
BootROM and no SPL. Older boards with NOR flash booted like this.

:::note[QEMU and real boards]
In QEMU the RAM works from power-on. A real board built this way first sets up the RAM while
running from flash, then copies the bootloader into RAM.
:::

[Figure 1.1-11](#fig-three) puts three boot chains side by side: the two from the lab and the one used by
the 64-bit Allwinner chips.

<figure class="figure" id="fig-three" data-fig="three"><svg viewBox="0 0 770 250" role="img" aria-label="Three boot chains"><defs><marker id="ah-three" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="47" class="tb">qemu_arm</text><text x="0" y="63" class="ts">QEMU virt, 32-bit</text><text x="0" y="112" class="tb">Orange Pi PC</text><text x="0" y="128" class="ts">Allwinner H3, 32-bit</text><text x="0" y="177" class="tb">64-bit Allwinner</text><text x="0" y="193" class="ts">A64, H5, H6, …</text><rect x="170" y="30" width="340" height="40" rx="6" class="note"/><text x="182" y="54" class="ts">QEMU puts U-Boot in flash, RAM already works</text><rect x="530" y="30" width="100" height="40" rx="4" class="ub"/><text x="580" y="55" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="30" width="100" height="40" rx="4" class="os"/><text x="700" y="55" text-anchor="middle" class="t">Linux</text><path d="M630,50 L648,50" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="95" width="100" height="40" rx="4" class="rom"/><text x="220" y="120" text-anchor="middle" class="t">BootROM</text><rect x="290" y="95" width="100" height="40" rx="4" class="ub"/><text x="340" y="120" text-anchor="middle" class="t">SPL</text><rect x="530" y="95" width="100" height="40" rx="4" class="ub"/><text x="580" y="120" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="95" width="100" height="40" rx="4" class="os"/><text x="700" y="120" text-anchor="middle" class="t">Linux</text><path d="M270,115 L288,115" class="ln" marker-end="url(#ah-three)"/><path d="M390,115 L528,115" class="ln" marker-end="url(#ah-three)"/><path d="M630,115 L648,115" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="160" width="100" height="40" rx="4" class="rom"/><text x="220" y="185" text-anchor="middle" class="t">BootROM</text><rect x="290" y="160" width="100" height="40" rx="4" class="ub"/><text x="340" y="185" text-anchor="middle" class="t">SPL</text><path d="M270,180 L288,180" class="ln" marker-end="url(#ah-three)"/><rect x="410" y="160" width="100" height="40" rx="4" class="fw"/><text x="460" y="185" text-anchor="middle" class="t">TF-A BL31</text><path d="M390,180 L408,180" class="ln" marker-end="url(#ah-three)"/><rect x="530" y="160" width="100" height="40" rx="4" class="ub"/><text x="580" y="185" text-anchor="middle" class="t">U-Boot</text><path d="M510,180 L528,180" class="ln" marker-end="url(#ah-three)"/><rect x="650" y="160" width="100" height="40" rx="4" class="os"/><text x="700" y="185" text-anchor="middle" class="t">Linux</text><path d="M630,180 L648,180" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="222" width="14" height="14" rx="3" class="rom"/><text x="190" y="233" class="ts">chip vendor ROM</text><rect x="303" y="222" width="14" height="14" rx="3" class="ub"/><text x="323" y="233" class="ts">built from U-Boot source</text><rect x="495.4" y="222" width="14" height="14" rx="3" class="fw"/><text x="515.4" y="233" class="ts">other firmware</text><rect x="621.8" y="222" width="14" height="14" rx="3" class="os"/><text x="641.8" y="233" class="ts">operating system</text></svg><figcaption><span class="fig-num">Figure 1.1-11.</span> Three boot chains.</figcaption></figure>

The 64-bit chain adds one stage. SPL also loads BL31, part of TF-A (Trusted Firmware-A), Arm's
reference firmware for 64-bit Arm chips, and BL31 then starts U-Boot
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L38-L41),
[`spl.rst`](uboot:doc/develop/spl.rst#L114-L116)). This book stays with 32-bit Arm, and an
appendix page shows what changes on 64-bit chips.

U-Boot can also be built with more early stages than SPL, called TPL and VPL, but few boards use
them ([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L9-L27)).

## What U-Boot proper does

Once it runs from DRAM, U-Boot proper is a complete program with no operating system under it.
[Figure 1.1-12](#fig-proper) shows its main parts and the three ways it starts an OS.

<figure class="figure" id="fig-proper" data-fig="proper"><svg viewBox="0 0 770 265" role="img" aria-label="What U-Boot proper is made of"><defs><marker id="ah-proper" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="430" height="235" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot proper</text><rect x="25" y="50" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="73" text-anchor="middle" class="t">shell</text><text x="122.5" y="89" text-anchor="middle" class="ts">commands you type</text><rect x="235" y="50" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="73" text-anchor="middle" class="t">environment</text><text x="332.5" y="89" text-anchor="middle" class="ts">variables, boot config</text><rect x="25" y="115" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="138" text-anchor="middle" class="t">driver model</text><text x="122.5" y="154" text-anchor="middle" class="ts">storage, net, USB, video</text><rect x="235" y="115" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="138" text-anchor="middle" class="t">device tree</text><text x="332.5" y="154" text-anchor="middle" class="ts">what hardware exists</text><rect x="25" y="185" width="405" height="50" rx="4" class="ub"/><text x="227.5" y="208" text-anchor="middle" class="t">autoboot</text><text x="227.5" y="224" text-anchor="middle" class="ts">countdown, then the boot command</text><path d="M430,210 L480,210" class="ln"/><path d="M480,60 L480,210" class="ln"/><rect x="520" y="35" width="240" height="50" rx="4" class="os"/><text x="640" y="58" text-anchor="middle" class="t">FIT or legacy image</text><text x="640" y="74" text-anchor="middle" class="ts">bootm</text><path d="M480,60 L518,60" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="110" width="240" height="50" rx="4" class="os"/><text x="640" y="133" text-anchor="middle" class="t">Linux kernel Image</text><text x="640" y="149" text-anchor="middle" class="ts">booti, bootz</text><path d="M480,135 L518,135" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="185" width="240" height="50" rx="4" class="os"/><text x="640" y="208" text-anchor="middle" class="t">UEFI application</text><text x="640" y="224" text-anchor="middle" class="ts">bootefi: GRUB, Linux</text><path d="M480,210 L518,210" class="ln" marker-end="url(#ah-proper)"/></svg><figcaption><span class="fig-num">Figure 1.1-12.</span> What U-Boot proper is made of.</figcaption></figure>

The device tree says what hardware the board has, and the driver model runs it. The environment
holds variables, among them the command that boots the board. The shell is the prompt you type
at, and if you type nothing, autoboot counts down and runs the boot command.

U-Boot can start a kernel image directly, or start a program through UEFI (Unified Extensible
Firmware Interface), the firmware interface PCs use. Its UEFI support is the part that embedded
boards need ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L16-L23)), and it is enough to run GRUB
or the Linux kernel ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L7-L11)). Chapter 3 follows
U-Boot from reset to the prompt, and Chapter 7 covers starting an OS.

## After the kernel starts

[Figure 1.1-13](#fig-after) compares memory on the Orange Pi PC before and after the jump to the kernel.

<figure class="figure" id="fig-after" data-fig="after"><svg viewBox="0 0 770 300" role="img" aria-label="Orange Pi PC before and after Linux starts"><defs><marker id="ah-after" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="210" y="22" text-anchor="middle" class="tb">while U-Boot runs</text><rect x="110" y="40" width="200" height="150" rx="4" class="mem"/><text x="120" y="58" class="ts">DRAM</text><rect x="110" y="220" width="200" height="60" rx="4" class="mem"/><text x="120" y="238" class="ts">SRAM A2</text><rect x="122" y="244" width="176" height="28" rx="4" class="ub"/><text x="210" y="263" text-anchor="middle" class="ts">PSCI code</text><text x="600" y="22" text-anchor="middle" class="tb">after Linux starts</text><rect x="500" y="40" width="200" height="150" rx="4" class="mem"/><text x="510" y="58" class="ts">DRAM</text><rect x="500" y="220" width="200" height="60" rx="4" class="mem"/><text x="510" y="238" class="ts">SRAM A2</text><rect x="512" y="244" width="176" height="28" rx="4" class="ub"/><text x="600" y="263" text-anchor="middle" class="ts">PSCI code</text><rect x="122" y="64" width="176" height="34" rx="4" class="ub"/><text x="210" y="86" text-anchor="middle" class="ts">U-Boot</text><rect x="122" y="146" width="176" height="34" rx="4" class="os"/><text x="210" y="168" text-anchor="middle" class="ts">kernel, DTB</text><rect x="512" y="64" width="176" height="116" rx="4" class="os"/><text x="600" y="120" text-anchor="middle" class="t">Linux</text><text x="600" y="136" text-anchor="middle" class="ts">uses all of DRAM</text><text x="10" y="48" class="ts mono">0x7fffffff</text><text x="10" y="190" class="ts mono">0x40000000</text><text x="10" y="228" class="ts mono">0x00044000</text><path d="M312,115 L498,115" class="ln" marker-end="url(#ah-after)"/><text x="405" y="105" text-anchor="middle" class="ts">jump to</text><text x="405" y="133" text-anchor="middle" class="ts">the kernel</text><path d="M688,150 L745,150 L745,258 L690,258" class="ln dash" marker-end="url(#ah-after)"/><text x="738" y="203" text-anchor="end" class="ts">calls it to start</text><text x="738" y="216" text-anchor="end" class="ts">CPU cores</text></svg><figcaption><span class="fig-num">Figure 1.1-13.</span> Orange Pi PC before and after Linux starts.</figcaption></figure>

Linux takes the whole machine and reuses the memory U-Boot ran in. One piece of U-Boot stays. The
Allwinner H3 has no TF-A, so U-Boot itself provides PSCI (Power State Coordination Interface), the calls
Linux makes to turn CPU cores on and off
([`psci_cpu_on()`](uboot:arch/arm/cpu/armv7/sunxi/psci.c#L297)). It leaves that code in SRAM at
`0x00044000`. An OS started through UEFI also keeps a small part of U-Boot, its runtime services
([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L829-L836)).

## One code base, many boards

[Figure 1.1-14](#fig-tree) shows how one source tree serves every board.

<figure class="figure" id="fig-tree" data-fig="tree"><svg viewBox="0 0 770 250" role="img" aria-label="One source tree, many targets"><defs><marker id="ah-tree" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="340" height="210" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot source tree</text><rect x="25" y="50" width="310" height="56" rx="4" class="ub"/><text x="180" y="76" text-anchor="middle" class="t">shared code</text><text x="180" y="92" text-anchor="middle" class="ts">boot flow, subsystems, drivers</text><rect x="25" y="124" width="150" height="56" rx="4" class="mem"/><text x="100" y="150" text-anchor="middle" class="t">arch/</text><text x="100" y="166" text-anchor="middle" class="ts">12 architectures</text><rect x="185" y="124" width="150" height="56" rx="4" class="mem"/><text x="260" y="150" text-anchor="middle" class="t">configs/</text><text x="260" y="166" text-anchor="middle" class="ts">1534 defconfigs</text><path d="M350,125 L470,125" class="ln"/><text x="410" y="115" text-anchor="middle" class="ts">one defconfig</text><path d="M470,45 L470,205" class="ln"/><rect x="510" y="20" width="250" height="50" rx="4" class="ub"/><text x="635" y="43" text-anchor="middle" class="t">sandbox</text><text x="635" y="59" text-anchor="middle" class="ts">runs as a Linux program</text><path d="M470,45 L508,45" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="100" width="250" height="50" rx="4" class="ub"/><text x="635" y="123" text-anchor="middle" class="t">qemu_arm</text><text x="635" y="139" text-anchor="middle" class="ts">QEMU virt, 32-bit Arm</text><path d="M470,125 L508,125" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="180" width="250" height="50" rx="4" class="ub"/><text x="635" y="203" text-anchor="middle" class="t">orangepi_pc</text><text x="635" y="219" text-anchor="middle" class="ts">SPL + U-Boot, Allwinner H3</text><path d="M470,205 L508,205" class="ln" marker-end="url(#ah-tree)"/></svg><figcaption><span class="fig-num">Figure 1.1-14.</span> One source tree, many targets.</figcaption></figure>

The v2026.10 tree has 12 architecture directories under `arch/` and 1,534 board configurations,
called defconfigs, in `configs/`. A board is mostly a configuration of shared code: the boot flow,
the subsystems and most drivers are the same everywhere. That is why what you learn on QEMU and
sandbox carries over to a real board. Chapter 2 shows how a defconfig becomes a binary.

:::tip[Key points]
- A bootloader sets up the hardware, copies the kernel into RAM and jumps to it.
- On many SoCs the CPU starts in the BootROM, which can only load a small image into the on-chip
  SRAM. With U-Boot, that image is SPL.
- SPL sets up DRAM and loads U-Boot proper, which loads and starts the kernel.
- Once Linux runs, almost nothing of U-Boot is left in memory.
:::
