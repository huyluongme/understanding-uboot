---
draft: true
title: What U-Boot is and where it sits
description: How an embedded board boots, from the BootROM to the kernel, and the place U-Boot takes in it.
post: "1.1"
uboot_version: v2026.10
sidebar:
  order: 1
---

This post answers two questions: what runs on an embedded board between power-on and the Linux
kernel, and where U-Boot fits in that sequence. It needs no earlier knowledge of U-Boot and no
setup.

## What a bootloader does

[Figure 1.1-1](#fig-role) shows the bootloader's job as three steps between power-on and Linux.

<figure class="figure" id="fig-role" data-fig="role"><svg viewBox="0 0 770 150" role="img" aria-label="What a bootloader does"><defs><marker id="ah-role" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="40" width="140" height="50" rx="4" class="note"/><text x="70" y="70" text-anchor="middle" class="t">Power on</text><text x="70" y="112" text-anchor="middle" class="ts">CPU at</text><text x="70" y="128" text-anchor="middle" class="ts">the reset vector</text><rect x="157" y="40" width="140" height="50" rx="4" class="ub"/><text x="227" y="63" text-anchor="middle" class="t">Set up</text><text x="227" y="79" text-anchor="middle" class="ts">the hardware</text><text x="227" y="112" text-anchor="middle" class="ts">clocks, DRAM,</text><text x="227" y="128" text-anchor="middle" class="ts">storage</text><path d="M140,65 L155,65" class="ln" marker-end="url(#ah-role)"/><circle cx="169" cy="40" r="9" class="step"/><text x="169" y="44" text-anchor="middle" class="stept">1</text><rect x="314" y="40" width="140" height="50" rx="4" class="ub"/><text x="384" y="63" text-anchor="middle" class="t">Copy the kernel</text><text x="384" y="79" text-anchor="middle" class="ts">into RAM</text><text x="384" y="112" text-anchor="middle" class="ts">from SD card,</text><text x="384" y="128" text-anchor="middle" class="ts">eMMC, network</text><path d="M297,65 L312,65" class="ln" marker-end="url(#ah-role)"/><circle cx="326" cy="40" r="9" class="step"/><text x="326" y="44" text-anchor="middle" class="stept">2</text><rect x="471" y="40" width="140" height="50" rx="4" class="ub"/><text x="541" y="63" text-anchor="middle" class="t">Jump to</text><text x="541" y="79" text-anchor="middle" class="ts">the kernel</text><text x="541" y="112" text-anchor="middle" class="ts">start of</text><text x="541" y="128" text-anchor="middle" class="ts">the kernel</text><path d="M454,65 L469,65" class="ln" marker-end="url(#ah-role)"/><circle cx="483" cy="40" r="9" class="step"/><text x="483" y="44" text-anchor="middle" class="stept">3</text><rect x="628" y="40" width="140" height="50" rx="4" class="os"/><text x="698" y="63" text-anchor="middle" class="t">Linux</text><text x="698" y="79" text-anchor="middle" class="ts">runs</text><text x="698" y="112" text-anchor="middle" class="ts">takes over</text><text x="698" y="128" text-anchor="middle" class="ts">the machine</text><path d="M611,65 L626,65" class="ln" marker-end="url(#ah-role)"/><path d="M157,26 L157,18 L611,18 L611,26" class="ln"/><text x="384" y="12" text-anchor="middle" class="ts">the bootloader (U-Boot)</text></svg><figcaption><span class="fig-num">Figure 1.1-1.</span> What a bootloader does.</figcaption></figure>

A Linux kernel cannot start by itself. When the board is switched on, the CPU starts at a fixed
address, and the program there has to set up the hardware, copy the kernel from storage into RAM
and jump to it. That program is the bootloader. Most bootloaders also have a shell, with commands
to load files, look at memory and test the hardware.

U-Boot is the bootloader on most embedded boards. Its [README](uboot:README#L9-L13) still calls it
a boot loader that can "initialize and test the hardware or … download and run application code".
It started as PPCBoot for PowerPC boards, then became ARMBoot ([README](uboot:README#L67-L82)). The
official name is "Das U-Boot" ([README](uboot:README#L89-L91)).

## What U-Boot looks like

This is U-Boot starting on the Orange Pi PC, the board this post uses as its example, followed by
three commands typed at its prompt. Lines left out are marked `...`.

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
Hit any key to stop autoboot:  0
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

- The first lines come from SPL, a small first part of U-Boot. It sets up the RAM
  (`DRAM: 1024 MiB`) and loads the rest of U-Boot from the SD card. Later sections explain why
  U-Boot comes in two parts.
- The second banner is the full U-Boot. It lists what it found: the CPU, the board, the RAM, the
  SD card and the network.
- `Hit any key to stop autoboot` counts down. If nobody presses a key, U-Boot goes on and starts
  the operating system. A key press gives the prompt, `=>`.
- At the prompt you type commands, as in a shell. `version` prints the version, `mmc info`
  describes the SD card, and `help` explains a command. Post 1.3 tries many more.

## The lab

The log above was not taken on a real board. The handbook comes with a lab: U-Boot built from
source and run on your own Linux PC, so you can try everything without hardware.
[Post 1.2](/understanding-uboot/intro/lab-setup/) sets it up. It has three targets:

- **sandbox**: U-Boot built as an ordinary Linux program. It needs nothing else, and it is the
  quickest place to try commands and look at how U-Boot works inside.
- **qemu_arm64**: U-Boot for `virt`, a 64-bit Arm machine that exists only in QEMU. QEMU is a
  program that emulates a whole computer (CPU, memory and devices) on your PC. This target is used
  to follow the boot step by step from the first instruction.
- **orangepi_pc**: U-Boot for the Orange Pi PC, running in QEMU's model of that board. It boots in
  stages like the real board, and the log above comes from it.

## What is on a board

Before following the boot, it helps to know what is on a board and how the CPU reaches each part.
[Figure 1.1-2](#fig-board) shows the Orange Pi PC, the embedded board this handbook uses as its example, as blocks. Most
embedded boards have the same shape, so the picture carries over to other boards.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 520" role="img" aria-label="An embedded board as blocks: the Orange Pi PC"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="386" rx="14" class="board"/><text x="16" y="24" class="tb">Board: Orange Pi PC</text><rect x="90" y="40" width="590" height="232" rx="10" class="soc"/><text x="104" y="62" class="tb">SoC (one chip): Allwinner H3</text><path d="M355,72 L355,66 L665,66 L665,72" class="ln"/><text x="510" y="60" text-anchor="middle" class="ts">work from power-on</text><rect x="105" y="76" width="230" height="52" rx="4" class="fw"/><text x="220" y="100" text-anchor="middle" class="t">CPU</text><text x="220" y="116" text-anchor="middle" class="ts">4 Cortex-A7 cores</text><rect x="355" y="76" width="150" height="52" rx="4" class="memry"/><text x="430" y="100" text-anchor="middle" class="t">BootROM</text><text x="430" y="116" text-anchor="middle" class="ts">32 KiB at 0xffff0000</text><rect x="520" y="76" width="145" height="52" rx="4" class="memry"/><text x="592.5" y="100" text-anchor="middle" class="t">SRAM</text><text x="592.5" y="116" text-anchor="middle" class="ts">64 KiB at 0x00000000</text><path d="M153,160 L593,160" class="bus"/><text x="600" y="158" class="ts">on-chip</text><text x="600" y="172" class="ts">bus</text><path d="M220,128 L220,160" class="ln"/><path d="M430,128 L430,160" class="ln"/><path d="M592,128 L592,160" class="ln"/><path d="M153.0,160 L153.0,190" class="ln"/><rect x="105" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="153" y="214" text-anchor="middle" class="t">DRAM ctrl</text><text x="153" y="230" text-anchor="middle" class="ts">0x01c62000</text><path d="M153.0,242 L153.0,314" class="ln"/><rect x="105" y="314" width="96" height="56" rx="4" class="memry"/><text x="153" y="340" text-anchor="middle" class="t">DRAM chips</text><text x="153" y="356" text-anchor="middle" class="ts">2 × DDR3, 1 GiB</text><path d="M257.0,160 L257.0,190" class="ln"/><rect x="209" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="257" y="214" text-anchor="middle" class="t">MMC ctrl</text><text x="257" y="230" text-anchor="middle" class="ts">0x01c0f000</text><path d="M257.0,242 L257.0,314" class="ln"/><rect x="209" y="314" width="96" height="56" rx="4" class="part"/><text x="257" y="340" text-anchor="middle" class="t">SD card slot</text><text x="257" y="356" text-anchor="middle" class="ts">the software</text><path d="M361.0,160 L361.0,190" class="ln"/><rect x="313" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="361" y="214" text-anchor="middle" class="t">UART</text><text x="361" y="230" text-anchor="middle" class="ts">0x01c28000</text><path d="M361.0,242 L361.0,314" class="ln"/><rect x="313" y="314" width="96" height="56" rx="4" class="part"/><text x="361" y="340" text-anchor="middle" class="t">serial pins</text><text x="361" y="356" text-anchor="middle" class="ts">“DEBUG”, UART0</text><path d="M465.0,160 L465.0,190" class="ln"/><rect x="417" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="465" y="214" text-anchor="middle" class="t">I2C</text><text x="465" y="230" text-anchor="middle" class="ts">0x01f02400</text><path d="M465.0,242 L465.0,314" class="ln"/><rect x="417" y="314" width="96" height="56" rx="4" class="part"/><text x="465" y="340" text-anchor="middle" class="t">regulator</text><text x="465" y="356" text-anchor="middle" class="ts">CPU voltage</text><path d="M593.0,160 L593.0,190" class="ln"/><rect x="521" y="190" width="144" height="52" rx="4" class="ctrl"/><text x="593" y="214" text-anchor="middle" class="t">more controllers</text><text x="593" y="230" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><path d="M593.0,242 L593.0,314" class="ln"/><rect x="521" y="314" width="144" height="56" rx="4" class="part"/><text x="593" y="340" text-anchor="middle" class="t">connectors</text><text x="593" y="356" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><circle cx="153" cy="272" r="4" class="step"/><circle cx="257" cy="272" r="4" class="step"/><circle cx="361" cy="272" r="4" class="step"/><circle cx="465" cy="272" r="4" class="step"/><circle cx="593" cy="272" r="4" class="step"/><text x="34" y="304" text-anchor="middle" class="ts">pins</text><path d="M50,296 L146,275" class="ln" marker-end="url(#ah-board)"/><text x="2" y="414" class="ts">addresses the CPU sees (32-bit), not to scale</text><text x="768" y="414" text-anchor="end" class="ts mono">0xffffffff</text><rect x="2" y="422" width="766" height="32" rx="4" class="mem"/><rect x="2" y="422" width="90" height="32" rx="4" class="memry"/><text x="47" y="443" text-anchor="middle" class="ts">SRAM</text><text x="2" y="470" class="ts mono">0x00000000</text><rect x="132" y="422" width="150" height="32" rx="4" class="ctrl"/><text x="207" y="443" text-anchor="middle" class="ts">controllers</text><text x="132" y="470" class="ts mono">0x01c00000</text><rect x="340" y="422" width="250" height="32" rx="4" class="memry"/><text x="465" y="443" text-anchor="middle" class="ts">DRAM, 1 GiB</text><text x="340" y="470" class="ts mono">0x40000000</text><rect x="668" y="422" width="100" height="32" rx="4" class="memry"/><text x="718" y="443" text-anchor="middle" class="ts">BootROM</text><text x="668" y="470" class="ts mono">0xffff0000</text><rect x="2" y="492" width="14" height="14" rx="3" class="fw"/><text x="22" y="503" class="ts">CPU</text><rect x="67.8" y="492" width="14" height="14" rx="3" class="memry"/><text x="87.8" y="503" class="ts">memory</text><rect x="153.4" y="492" width="14" height="14" rx="3" class="ctrl"/><text x="173.4" y="503" class="ts">controller</text><rect x="265.4" y="492" width="14" height="14" rx="3" class="part"/><text x="285.4" y="503" class="ts">other parts on the board</text></svg><figcaption><span class="fig-num">Figure 1.1-2.</span> An embedded board as blocks: the Orange Pi PC.</figcaption></figure>

From the outside in:

- **Board**: the printed circuit board, with every chip and connector soldered onto it. "Orange Pi
  PC" is the name of the board.
- **SoC** (system on chip): the biggest chip on the board. It is a real chip, one package with a
  whole computer's core inside: the CPU, a little memory and many controllers. "Allwinner H3" is
  the name of this SoC.
- **CPU**: the part of the SoC that runs code. In the H3 it is four Cortex-A7 cores, a CPU design
  from Arm ([`sun8i-h3.dtsi`](uboot:arch/arm/dts/sun8i-h3.dtsi#L74-L75)). So the H3 is not the
  CPU: the CPU is inside the H3.
- **BootROM and SRAM**: memory inside the SoC that works as soon as power comes on. The BootROM
  holds a program the chip vendor wrote: 32 KiB at `0xffff0000`. That is near the very top of the
  addresses the H3's 32-bit CPU can use, which end at `0xffffffff`. The SRAM (static
  RAM) is the working memory: 64 KiB at address 0, plus two smaller blocks.
- **On-chip bus**: connects the CPU to every other block in the SoC. Each block has an address,
  and the CPU reaches it the same way it reads memory. The bar at the bottom of the figure puts the
  blocks in order, from `0x00000000` to `0xffffffff`. The DRAM controller, for example, is at
  `0x01c62000` ([`cpu_sun4i.h`](uboot:arch/arm/include/asm/arch-sunxi/cpu_sun4i.h#L119)).
- **Controllers**: the blocks that drive the parts outside the chip, through the SoC's pins. The
  DRAM controller drives the DRAM chips, the MMC (MultiMediaCard) controller the SD card, the UART
  (universal asynchronous receiver-transmitter) the serial console, and I2C (a two-wire bus for
  small chips) the voltage regulator.
- **Parts on the board**: two DDR3 chips of DRAM (dynamic RAM) as the main memory, 1 GiB in all,
  the SD card slot that holds the software, the serial pins marked "DEBUG" on the board, the
  voltage regulator, and the connectors.

Two facts follow, and the rest of this post relies on them. DRAM is outside the SoC, so the CPU can
use it only after the DRAM controller has been set up for those chips. And the CPU cannot run code
from the SD card: the MMC controller has to copy blocks of the card into memory first. Part 7 covers
the MMC controller and its driver.

[Figure 1.1-3](#fig-ramwrite) follows one write to RAM on the Orange Pi PC: a program running on the CPU
stores the value `0x12345678` at address `0x42000000`.

<figure class="figure" id="fig-ramwrite" data-fig="ramwrite"><svg viewBox="0 0 770 230" role="img" aria-label="One write to RAM, step by step"><defs><marker id="ah-ramwrite" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="10" width="170" height="78" rx="8" class="fw"/><text x="85" y="35" text-anchor="middle" class="tb">CPU</text><text x="85" y="55" text-anchor="middle" class="ts">writes 0x12345678</text><text x="85" y="71" text-anchor="middle" class="ts">to 0x42000000</text><rect x="200" y="10" width="170" height="78" rx="8" class="ctrl"/><text x="285" y="35" text-anchor="middle" class="tb">on-chip bus</text><text x="285" y="55" text-anchor="middle" class="ts">0x40000000 … 0xbfffffff</text><text x="285" y="71" text-anchor="middle" class="ts">→ DRAM controller</text><path d="M170,49 L198,49" class="ln" marker-end="url(#ah-ramwrite)"/><rect x="400" y="10" width="170" height="78" rx="8" class="ctrl"/><text x="485" y="35" text-anchor="middle" class="tb">DRAM controller</text><text x="485" y="55" text-anchor="middle" class="ts">0x42000000 − 0x40000000</text><text x="485" y="71" text-anchor="middle" class="ts">= 0x02000000</text><path d="M370,49 L398,49" class="ln" marker-end="url(#ah-ramwrite)"/><rect x="600" y="10" width="170" height="78" rx="8" class="memry"/><text x="685" y="35" text-anchor="middle" class="tb">2 DDR3 chips</text><text x="685" y="55" text-anchor="middle" class="ts">byte 0x02000000</text><text x="685" y="71" text-anchor="middle" class="ts">32 MiB into the RAM</text><path d="M570,49 L598,49" class="ln" marker-end="url(#ah-ramwrite)"/><text x="770" y="142" text-anchor="end" class="ts">the 2 GiB DRAM window, not to scale</text><rect x="0" y="150" width="385" height="36" rx="4" class="memry"/><text x="192.5" y="173" text-anchor="middle" class="ts">1 GiB of DRAM on this board</text><rect x="385" y="150" width="385" height="36" rx="4" class="note"/><text x="577.5" y="173" text-anchor="middle" class="ts">no DRAM behind these addresses</text><path d="M60,144 L60,150" class="ln"/><circle cx="60" cy="150" r="4" class="step"/><text x="52" y="142" class="ts mono">0x42000000</text><text x="0" y="204" class="ts mono">0x40000000</text><text x="385" y="204" text-anchor="middle" class="ts mono">0x80000000</text><text x="770" y="204" text-anchor="end" class="ts mono">0xbfffffff</text></svg><figcaption><span class="fig-num">Figure 1.1-3.</span> One write to RAM, step by step.</figcaption></figure>

- The CPU only puts the address on the bus. It does not know whether a RAM or a UART is behind it.
- The bus sends every address from `0x40000000` to `0xbfffffff` to the DRAM controller. That is
  the 2 GiB window the H3 keeps for DRAM.
- The DRAM controller subtracts the start of the window, so `0x42000000` is byte `0x02000000` of
  the RAM, 32 MiB in. It then drives the DDR3 chips to store the value. A read goes the same way
  back.

The window is fixed in the chip, the amount of DRAM is not. The Orange Pi PC has 1 GiB, so only
`0x40000000`–`0x7fffffff` has RAM behind it. Nobody tells the CPU the size. The bootloader measures it
while it sets up the DRAM controller, and later tells Linux. Part 8 shows how, and post 1.3 does a
write like this one by hand.

:::note[Who decides these addresses]
The chip vendor fixes the address of every block when it designs the SoC, and lists them in the
datasheet's memory map. The gaps between blocks cost nothing: an address is only a number, and
where no block answers, there is nothing. Large round regions keep the bus simple and leave room
for more DRAM on another board or for new blocks in a later chip. The board only decides how much
DRAM to fit, and software learns the addresses from the device tree, a file that describes the
board's hardware (Part 4).
:::

## At power-on: where the CPU starts

When power comes on, the CPU fetches its first instruction from a fixed address, the reset vector.
On the Orange Pi PC that address is `0xffff0000`, the start of the BootROM in
[Figure 1.1-2](#fig-board). [Figure 1.1-4](#fig-poweron) follows what happens next.

<figure class="figure" id="fig-poweron" data-fig="poweron"><svg viewBox="0 0 770 200" role="img" aria-label="Orange Pi PC at power-on"><defs><marker id="ah-poweron" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="24" width="138" height="64" rx="4" class="note"/><text x="69" y="61" text-anchor="middle" class="t">Power on</text><rect x="158" y="24" width="138" height="64" rx="8" class="fw"/><text x="227" y="42" text-anchor="middle" class="tb">CPU</text><text x="227" y="62" text-anchor="middle" class="ts">first instruction</text><text x="227" y="78" text-anchor="middle" class="ts">at 0xffff0000</text><path d="M138,56 L156,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="316" y="24" width="138" height="64" rx="8" class="run"/><text x="385" y="42" text-anchor="middle" class="tb">BootROM</text><text x="385" y="62" text-anchor="middle" class="ts">runs in place,</text><text x="385" y="78" text-anchor="middle" class="ts">from the ROM</text><path d="M296,56 L314,56" class="ln" marker-end="url(#ah-poweron)"/><text x="316" y="16" class="ta">running</text><rect x="474" y="24" width="138" height="64" rx="8" class="ctrl"/><text x="543" y="42" text-anchor="middle" class="tb">MMC controller</text><text x="543" y="62" text-anchor="middle" class="ts">reads the boot image</text><text x="543" y="78" text-anchor="middle" class="ts">from the SD card</text><path d="M454,56 L472,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="632" y="24" width="138" height="64" rx="8" class="memry"/><text x="701" y="42" text-anchor="middle" class="tb">SRAM</text><text x="701" y="62" text-anchor="middle" class="ts">gets a copy of</text><text x="701" y="78" text-anchor="middle" class="ts">the image, runs it</text><path d="M612,56 L630,56" class="ln" marker-end="url(#ah-poweron)"/><text x="0" y="128" class="ts">At this moment:</text><rect x="0" y="140" width="182" height="48" rx="4" class="memry"/><text x="91" y="162" text-anchor="middle" class="t">BootROM</text><text x="91" y="178" text-anchor="middle" class="ts">works, runs in place</text><rect x="196" y="140" width="182" height="48" rx="4" class="memry"/><text x="287" y="162" text-anchor="middle" class="t">SRAM</text><text x="287" y="178" text-anchor="middle" class="ts">works, 64 KiB</text><rect x="392" y="140" width="182" height="48" rx="4" class="note"/><text x="483" y="162" text-anchor="middle" class="t">DRAM</text><text x="483" y="178" text-anchor="middle" class="ts">not set up yet</text><rect x="588" y="140" width="182" height="48" rx="4" class="part"/><text x="679" y="162" text-anchor="middle" class="t">SD card</text><text x="679" y="178" text-anchor="middle" class="ts">holds data, runs no code</text></svg><figcaption><span class="fig-num">Figure 1.1-4.</span> Orange Pi PC at power-on.</figcaption></figure>

The CPU runs the BootROM in place, from the ROM. At this moment the
BootROM has only the SRAM to work with: DRAM is not set up, and the CPU cannot run code from the SD
card. So the BootROM reads a small boot image from the card through the MMC controller, copies it
into SRAM and jumps to it.

Most boards today boot this way. The bootloader sits in a small SPI NOR flash chip, or at the start
of an SD card, an eMMC (a soldered-on chip that works like an SD card) or a NAND flash. The OS and
its files often live elsewhere, on the larger eMMC or NAND, like the C: and D: drives of a PC. The
H3 cannot run code in place from any of these, so the BootROM copies the first piece of the
bootloader into SRAM. That piece has to fit in the SRAM, which is why the bootloader is split into
stages. Part 7 covers how U-Boot reads SD cards and eMMC.

## BootROM, SPL and U-Boot

On the Orange Pi PC the bootloader is U-Boot, built in two stages: a small SPL that fits in SRAM,
and the full U-Boot. [Figure 1.1-5](#fig-stages) shows the whole chain.

<div class="figure-side">

<figure class="figure" id="fig-stages" data-fig="stages"><svg viewBox="0 0 236 400" role="img" aria-label="Stages of the Orange Pi PC boot"><defs><marker id="ah-stages" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="4" y="4" width="228" height="72" rx="8" class="rom"/><text x="118" y="26" text-anchor="middle" class="tb">BootROM</text><text x="118" y="46" text-anchor="middle" class="ts">stored in ROM, in the SoC</text><text x="118" y="62" text-anchor="middle" class="ts">runs from ROM</text><rect x="4" y="104" width="228" height="72" rx="8" class="ub"/><text x="118" y="126" text-anchor="middle" class="tb">U-Boot SPL</text><text x="118" y="146" text-anchor="middle" class="ts">stored on the SD card</text><text x="118" y="162" text-anchor="middle" class="ts">runs from SRAM</text><path d="M118,76 L118,102" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="204" width="228" height="72" rx="8" class="ub"/><text x="118" y="226" text-anchor="middle" class="tb">U-Boot</text><text x="118" y="246" text-anchor="middle" class="ts">stored on the SD card</text><text x="118" y="262" text-anchor="middle" class="ts">runs from DRAM</text><path d="M118,176 L118,202" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="304" width="228" height="72" rx="8" class="os"/><text x="118" y="326" text-anchor="middle" class="tb">Linux kernel</text><text x="118" y="346" text-anchor="middle" class="ts">on the SD card or network</text><text x="118" y="362" text-anchor="middle" class="ts">runs from DRAM</text><path d="M118,276 L118,302" class="ln" marker-end="url(#ah-stages)"/></svg><figcaption><span class="fig-num">Figure 1.1-5.</span> Stages of the Orange Pi PC boot.</figcaption></figure>

- **BootROM** (vendors also say "ROM code"): tries the boot sources in turn, finds a valid image
  and copies it into SRAM. DRAM is not set up yet, so the image has to fit in SRAM.
- **U-Boot SPL** (Secondary Program Loader): runs from SRAM. Sets up the DRAM controller, copies
  U-Boot from the SD card into DRAM and starts it. On this board it must stay under 24 KiB.
- **U-Boot**: runs from DRAM, about 530 KiB. Sets up the rest of the hardware (network, USB and so
  on), loads the kernel and the device tree (DTB, a description of the board's hardware) into DRAM
  and starts the kernel.
- **Linux kernel**: runs from DRAM and takes over the machine. The bootloader is gone. It mounts
  the root filesystem and runs `init`, the first program in user space.

</div>

The size of the SRAM is why U-Boot is split: the full binary "may be too large to be loaded
directly by the Boot ROM" ([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L6-L7)). [Figure 1.1-6](#fig-soc)
goes through the same steps on the chip itself, one at a time.

<figure class="figure" id="fig-soc" data-fig="soc"><svg viewBox="0 0 770 516" role="img" aria-label="Booting the Orange Pi PC, step by step"><defs><marker id="ah-soc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><circle cx="12" cy="10" r="9" class="step"/><text x="12" y="14" text-anchor="middle" class="stept">1</text><text x="28" y="15" class="t">BootROM runs, from ROM: it copies SPL from the SD card into SRAM.</text><rect x="10" y="30" width="440" height="120" rx="8" class="note"/><text x="20" y="48" class="ts">SoC (Allwinner H3)</text><rect x="25" y="76" width="110" height="40" rx="4" class="run"/><text x="80" y="101" text-anchor="middle" class="t">BootROM</text><text x="25" y="70" class="ta">running</text><rect x="165" y="38" width="270" height="56" rx="4" class="mem"/><text x="175" y="60" class="ts">SRAM</text><rect x="265" y="44" width="160" height="44" rx="4" class="ub"/><text x="345" y="71" text-anchor="middle" class="t">SPL</text><rect x="165" y="110" width="270" height="32" rx="4" class="mem"/><text x="300" y="131" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="30" width="286" height="48" rx="4" class="note"/><text x="490" y="50" class="ts">DRAM</text><text x="650" y="59" text-anchor="middle" class="ts">not usable yet</text><rect x="480" y="108" width="286" height="48" rx="4" class="mem"/><text x="490" y="137" class="ts">SD card</text><rect x="535" y="115" width="52" height="34" rx="4" class="ub"/><text x="561" y="137" text-anchor="middle" class="ts">SPL</text><rect x="593" y="115" width="70" height="34" rx="4" class="ub"/><text x="628" y="137" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="115" width="92" height="34" rx="4" class="os"/><text x="715" y="137" text-anchor="middle" class="ts">kernel, DTB</text><path d="M561,115 L561,94 L470,94 L470,66 L427,66" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="188" r="9" class="step"/><text x="12" y="192" text-anchor="middle" class="stept">2</text><text x="28" y="193" class="t">SPL runs, from SRAM: it sets up the DRAM controller, then copies U-Boot into DRAM.</text><rect x="10" y="208" width="440" height="120" rx="8" class="note"/><text x="20" y="226" class="ts">SoC (Allwinner H3)</text><rect x="25" y="254" width="110" height="40" rx="4" class="rom"/><text x="80" y="279" text-anchor="middle" class="t">BootROM</text><rect x="165" y="216" width="270" height="56" rx="4" class="mem"/><text x="175" y="238" class="ts">SRAM</text><rect x="265" y="222" width="160" height="44" rx="4" class="run"/><text x="345" y="249" text-anchor="middle" class="t">SPL</text><text x="175" y="258" class="ta">running</text><rect x="165" y="288" width="270" height="32" rx="4" class="mem"/><text x="300" y="309" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="208" width="286" height="48" rx="4" class="mem"/><text x="490" y="228" class="ts">DRAM</text><rect x="593" y="215" width="70" height="34" rx="4" class="ub"/><text x="628" y="237" text-anchor="middle" class="ts">U-Boot</text><rect x="480" y="286" width="286" height="48" rx="4" class="mem"/><text x="490" y="315" class="ts">SD card</text><rect x="535" y="293" width="52" height="34" rx="4" class="ub"/><text x="561" y="315" text-anchor="middle" class="ts">SPL</text><rect x="593" y="293" width="70" height="34" rx="4" class="ub"/><text x="628" y="315" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="293" width="92" height="34" rx="4" class="os"/><text x="715" y="315" text-anchor="middle" class="ts">kernel, DTB</text><path d="M345,266 L345,286" class="ln" marker-end="url(#ah-soc)"/><text x="355" y="282" class="ts">set up</text><path d="M628,293 L628,251" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="366" r="9" class="step"/><text x="12" y="370" text-anchor="middle" class="stept">3</text><text x="28" y="371" class="t">U-Boot runs, from DRAM: it loads the kernel and the DTB into DRAM, then jumps to the kernel.</text><rect x="10" y="386" width="440" height="120" rx="8" class="note"/><text x="20" y="404" class="ts">SoC (Allwinner H3)</text><rect x="25" y="432" width="110" height="40" rx="4" class="rom"/><text x="80" y="457" text-anchor="middle" class="t">BootROM</text><rect x="165" y="394" width="270" height="56" rx="4" class="mem"/><text x="175" y="416" class="ts">SRAM</text><rect x="265" y="400" width="160" height="44" rx="4" class="ub"/><text x="345" y="427" text-anchor="middle" class="t">SPL</text><rect x="165" y="466" width="270" height="32" rx="4" class="mem"/><text x="300" y="487" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="386" width="286" height="48" rx="4" class="mem"/><text x="490" y="406" class="ts">DRAM</text><rect x="593" y="393" width="70" height="34" rx="4" class="run"/><text x="628" y="415" text-anchor="middle" class="ts">U-Boot</text><text x="490" y="424" class="ta">running</text><rect x="669" y="393" width="92" height="34" rx="4" class="os"/><text x="715" y="415" text-anchor="middle" class="ts">kernel, DTB</text><rect x="480" y="464" width="286" height="48" rx="4" class="mem"/><text x="490" y="493" class="ts">SD card</text><rect x="535" y="471" width="52" height="34" rx="4" class="ub"/><text x="561" y="493" text-anchor="middle" class="ts">SPL</text><rect x="593" y="471" width="70" height="34" rx="4" class="ub"/><text x="628" y="493" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="471" width="92" height="34" rx="4" class="os"/><text x="715" y="493" text-anchor="middle" class="ts">kernel, DTB</text><path d="M715,471 L715,429" class="ln" marker-end="url(#ah-soc)"/></svg><figcaption><span class="fig-num">Figure 1.1-6.</span> Booting the Orange Pi PC, step by step. In each step the box marked “running” is the code the CPU is executing. Blue: built from U-Boot. Green: files of the OS.</figcaption></figure>

The log at the start of this post shows the split: a `U-Boot SPL` banner, `DRAM: 1024 MiB`,
then a second banner from U-Boot proper, as the full U-Boot is called to tell it apart from SPL.

## How the BootROM finds an image

When the BootROM starts, it first has to find an image to load. [Figure 1.1-7](#fig-bootrom) shows the
order in which the H3 looks.

<figure class="figure" id="fig-bootrom" data-fig="bootrom"><svg viewBox="0 0 770 400" role="img" aria-label="How the H3's BootROM finds an image"><defs><marker id="ah-bootrom" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="60" y="6" width="180" height="34" rx="4" class="rom"/><text x="150" y="28" text-anchor="middle" class="t">Reset</text><path d="M150,40 L150,62" class="ln" marker-end="url(#ah-bootrom)"/><polygon points="40,88 64,64 236,64 260,88 236,112 64,112" class="mem"/><text x="150" y="86" text-anchor="middle" class="t">SD card</text><text x="150" y="102" text-anchor="middle" class="ts">valid image?</text><path d="M260,88 L338,88" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="82" text-anchor="middle" class="ts">Yes</text><rect x="340" y="68" width="170" height="40" rx="4" class="ub"/><text x="425" y="93" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,88 L568,88" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="68" width="130" height="40" rx="4" class="ub"/><text x="635" y="93" text-anchor="middle" class="ts">run it</text><path d="M150,112 L150,134" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="128" class="ts">No</text><polygon points="40,160 64,136 236,136 260,160 236,184 64,184" class="mem"/><text x="150" y="158" text-anchor="middle" class="t">NAND flash</text><text x="150" y="174" text-anchor="middle" class="ts">valid image?</text><path d="M260,160 L338,160" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="154" text-anchor="middle" class="ts">Yes</text><rect x="340" y="140" width="170" height="40" rx="4" class="ub"/><text x="425" y="165" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,160 L568,160" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="140" width="130" height="40" rx="4" class="ub"/><text x="635" y="165" text-anchor="middle" class="ts">run it</text><path d="M150,184 L150,206" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="200" class="ts">No</text><polygon points="40,232 64,208 236,208 260,232 236,256 64,256" class="mem"/><text x="150" y="230" text-anchor="middle" class="t">eMMC</text><text x="150" y="246" text-anchor="middle" class="ts">valid image?</text><path d="M260,232 L338,232" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="226" text-anchor="middle" class="ts">Yes</text><rect x="340" y="212" width="170" height="40" rx="4" class="ub"/><text x="425" y="237" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,232 L568,232" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="212" width="130" height="40" rx="4" class="ub"/><text x="635" y="237" text-anchor="middle" class="ts">run it</text><path d="M150,256 L150,278" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="272" class="ts">No</text><polygon points="40,304 64,280 236,280 260,304 236,328 64,328" class="mem"/><text x="150" y="302" text-anchor="middle" class="t">SPI NOR flash</text><text x="150" y="318" text-anchor="middle" class="ts">valid image?</text><path d="M260,304 L338,304" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="298" text-anchor="middle" class="ts">Yes</text><rect x="340" y="284" width="170" height="40" rx="4" class="ub"/><text x="425" y="309" text-anchor="middle" class="ts">copy it into SRAM</text><path d="M510,304 L568,304" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="284" width="130" height="40" rx="4" class="ub"/><text x="635" y="309" text-anchor="middle" class="ts">run it</text><path d="M150,328 L150,350" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="344" class="ts">No</text><rect x="40" y="352" width="220" height="44" rx="4" class="note"/><text x="150" y="372" text-anchor="middle" class="t">FEL</text><text x="150" y="388" text-anchor="middle" class="ts">wait for a computer on USB</text></svg><figcaption><span class="fig-num">Figure 1.1-7.</span> How the H3's BootROM finds an image. Allwinner H3. On the SD card and eMMC it looks at 8 KiB, then at 128 KiB. A valid image starts with an eGON header with the right checksum. From doc/board/allwinner/sunxi.rst and arch/arm/mach-sunxi/board.c.</figcaption></figure>

The order comes from U-Boot's documentation for these chips
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L128),
[`board.c`](uboot:arch/arm/mach-sunxi/board.c#L287-L289),
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L242-L245)). A valid image starts with the eGON
header and its checksum ([`sunxi_image.h`](uboot:include/sunxi_image.h#L35-L39)). With secure boot
turned on, it also needs a valid signature. Other SoCs pick the boot source from boot mode pins on
the board, as TI's AM62x does ([`am62x_sk.rst`](uboot:doc/board/ti/am62x_sk.rst#L272-L274)).

FEL, at the bottom, is Allwinner's recovery mode: a computer on the USB port can write code into
memory and run it ([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L278-L283)). That is how a
board with a broken bootloader is brought back.

## Where each stage sits in memory

[Figure 1.1-8](#fig-memory) follows one boot of the Orange Pi PC through memory.

<figure class="figure" id="fig-memory" data-fig="memory"><svg viewBox="0 0 775 390" role="img" aria-label="Orange Pi PC: where each stage is loaded"><defs><marker id="ah-memory" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="20" y="40" class="tb">SD card</text><rect x="20" y="50" width="150" height="210" rx="6" class="mem"/><rect x="30" y="62" width="130" height="40" rx="6" class="ub"/><text x="40" y="78" class="ts mono">8 KiB</text><text x="40" y="95" class="t">SPL</text><rect x="30" y="112" width="130" height="40" rx="6" class="ub"/><text x="40" y="128" class="ts mono">40 KiB</text><text x="40" y="145" class="t">u-boot.img</text><rect x="30" y="190" width="130" height="55" rx="6" class="os"/><text x="40" y="211" class="t">OS files</text><text x="40" y="227" class="ts">kernel, DTB,</text><text x="40" y="240" class="ts">initramfs</text><rect x="260" y="62" width="170" height="40" rx="6" class="rom"/><text x="272" y="79" class="t">BootROM</text><text x="272" y="95" class="ts">in the chip, runs first</text><text x="260" y="182" class="tb">on-chip SRAM</text><rect x="260" y="192" width="170" height="118" rx="6" class="mem"/><rect x="270" y="202" width="150" height="40" rx="6" class="ub"/><text x="280" y="218" class="ts mono">0x00044000</text><text x="280" y="235" class="t">PSCI code</text><rect x="270" y="258" width="150" height="40" rx="6" class="ub"/><text x="280" y="274" class="ts mono">0x00000060</text><text x="280" y="291" class="t">SPL</text><text x="520" y="40" class="tb">DRAM</text><text x="570" y="40" class="ts mono">0x40000000 – 0x7fffffff</text><rect x="520" y="50" width="210" height="290" rx="6" class="mem"/><rect x="530" y="60" width="190" height="40" rx="6" class="ub"/><text x="540" y="76" class="ts mono">0x7df88000</text><text x="540" y="93" class="t">U-Boot after relocation</text><rect x="530" y="147" width="190" height="40" rx="6" class="ub"/><text x="540" y="163" class="ts mono">0x4a000000</text><text x="540" y="180" class="t">U-Boot as loaded by SPL</text><rect x="530" y="230" width="190" height="30" rx="6" class="os"/><text x="540" y="250" class="ts mono">0x43400000</text><text x="640" y="250" class="t">initramfs</text><rect x="530" y="264" width="190" height="30" rx="6" class="os"/><text x="540" y="284" class="ts mono">0x43000000</text><text x="640" y="284" class="t">DTB</text><rect x="530" y="298" width="190" height="30" rx="6" class="os"/><text x="540" y="318" class="ts mono">0x42000000</text><text x="640" y="318" class="t">kernel</text><path d="M160,82 C215,82 215,278 268,278" class="ln" marker-end="url(#ah-memory)"/><circle cx="214" cy="180" r="9" class="step"/><text x="214" y="184" text-anchor="middle" class="stept">1</text><path d="M420,268 L518,215" class="ln" marker-end="url(#ah-memory)"/><circle cx="470" cy="241" r="9" class="step"/><text x="470" y="245" text-anchor="middle" class="stept">2</text><path d="M160,132 L528,167" class="ln" marker-end="url(#ah-memory)"/><circle cx="345" cy="150" r="9" class="step"/><text x="345" y="154" text-anchor="middle" class="stept">3</text><path d="M720,167 L748,167 L748,80 L722,80" class="ln dash" marker-end="url(#ah-memory)"/><circle cx="748" cy="123" r="9" class="step"/><text x="748" y="127" text-anchor="middle" class="stept">4</text><path d="M95,245 L95,372 L500,372 L500,279 L528,279" class="ln" marker-end="url(#ah-memory)"/><circle cx="300" cy="372" r="9" class="step"/><text x="300" y="376" text-anchor="middle" class="stept">5</text></svg><figcaption><span class="fig-num">Figure 1.1-8.</span> Orange Pi PC: where each stage is loaded. Addresses from orangepi_pc_defconfig at v2026.10. Not to scale.<ol><li>BootROM copies SPL into SRAM.</li><li>SPL sets up the DRAM controller.</li><li>SPL copies u-boot.img into DRAM.</li><li>U-Boot moves itself to the top of DRAM (relocation).</li><li>U-Boot loads the OS files and jumps to the kernel.</li></ol></figcaption></figure>

SPL runs from SRAM, and everything after it runs from DRAM. SPL loads U-Boot at the address it was
built for, `0x4a000000`, and U-Boot then moves itself to the top of DRAM
([`memory.rst`](uboot:doc/develop/memory.rst#L18-L24)). That move is relocation, the subject of
post 3.5. The kernel, the DTB and the initramfs (a small root filesystem loaded into RAM) are
loaded low in DRAM.

## Boards without a BootROM, and other boot chains

Not every machine boots through a BootROM. The simplest put the bootloader right at the reset
vector. The lab's `qemu_arm64` is one of these. [Figure 1.1-9](#fig-reset) shows how it boots.

<figure class="figure" id="fig-reset" data-fig="reset"><svg viewBox="0 0 770 300" role="img" aria-label="The simple case: bootloader in flash at the reset vector"><defs><marker id="ah-reset" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="300" y="22" class="tb">qemu_arm64</text><rect x="300" y="40" width="170" height="100" rx="4" class="mem"/><text x="385" y="88" text-anchor="middle" class="t">RAM, 1 GiB</text><text x="385" y="104" text-anchor="middle" class="ts">works from power-on</text><text x="205" y="48" class="ts mono">0x7fffffff</text><text x="205" y="140" class="ts mono">0x40000000</text><text x="385" y="172" text-anchor="middle" class="ts">⋮</text><rect x="300" y="190" width="170" height="92" rx="4" class="mem"/><text x="385" y="210" text-anchor="middle" class="ts">flash, 64 MiB</text><rect x="312" y="230" width="146" height="40" rx="4" class="ub"/><text x="385" y="255" text-anchor="middle" class="t">U-Boot</text><text x="205" y="198" class="ts mono">0x03ffffff</text><text x="205" y="282" class="ts mono">0x00000000</text><circle cx="458" cy="270" r="4" class="step"/><path d="M590,270 L466,270" class="ln" marker-end="url(#ah-reset)"/><text x="600" y="266" class="t">reset vector:</text><text x="600" y="284" class="ts">the CPU starts here</text></svg><figcaption><span class="fig-num">Figure 1.1-9.</span> The simple case: bootloader in flash at the reset vector. qemu_arm64 in the lab. Addresses from QEMU's memory map. Not to scale.</figcaption></figure>

Here the reset vector is address 0, and flash sits there with U-Boot in it, so U-Boot runs first,
straight from flash. There is no BootROM and no SPL. Older boards did this with NOR flash, which the
CPU can run code from directly.

:::note[QEMU and real boards]
In QEMU the RAM works from power-on. On a real board built this way, the bootloader first sets up
the RAM while running from flash, then copies itself into RAM.
:::

[Figure 1.1-10](#fig-three) lines up three boot chains: two from the lab and one from the 64-bit Allwinner
boards.

<figure class="figure" id="fig-three" data-fig="three"><svg viewBox="0 0 770 250" role="img" aria-label="Three boot chains"><defs><marker id="ah-three" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="47" class="tb">qemu_arm64</text><text x="0" y="63" class="ts">QEMU virt</text><text x="0" y="112" class="tb">Orange Pi PC</text><text x="0" y="128" class="ts">Allwinner H3, 32-bit</text><text x="0" y="177" class="tb">64-bit Allwinner</text><text x="0" y="193" class="ts">A64, H5, H6, …</text><rect x="170" y="30" width="340" height="40" rx="6" class="note"/><text x="182" y="54" class="ts">QEMU puts U-Boot in flash, RAM already works</text><rect x="530" y="30" width="100" height="40" rx="4" class="ub"/><text x="580" y="55" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="30" width="100" height="40" rx="4" class="os"/><text x="700" y="55" text-anchor="middle" class="t">Linux</text><path d="M630,50 L648,50" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="95" width="100" height="40" rx="4" class="rom"/><text x="220" y="120" text-anchor="middle" class="t">BootROM</text><rect x="290" y="95" width="100" height="40" rx="4" class="ub"/><text x="340" y="120" text-anchor="middle" class="t">SPL</text><rect x="530" y="95" width="100" height="40" rx="4" class="ub"/><text x="580" y="120" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="95" width="100" height="40" rx="4" class="os"/><text x="700" y="120" text-anchor="middle" class="t">Linux</text><path d="M270,115 L288,115" class="ln" marker-end="url(#ah-three)"/><path d="M390,115 L528,115" class="ln" marker-end="url(#ah-three)"/><path d="M630,115 L648,115" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="160" width="100" height="40" rx="4" class="rom"/><text x="220" y="185" text-anchor="middle" class="t">BootROM</text><rect x="290" y="160" width="100" height="40" rx="4" class="ub"/><text x="340" y="185" text-anchor="middle" class="t">SPL</text><path d="M270,180 L288,180" class="ln" marker-end="url(#ah-three)"/><rect x="410" y="160" width="100" height="40" rx="4" class="fw"/><text x="460" y="185" text-anchor="middle" class="t">TF-A BL31</text><path d="M390,180 L408,180" class="ln" marker-end="url(#ah-three)"/><rect x="530" y="160" width="100" height="40" rx="4" class="ub"/><text x="580" y="185" text-anchor="middle" class="t">U-Boot</text><path d="M510,180 L528,180" class="ln" marker-end="url(#ah-three)"/><rect x="650" y="160" width="100" height="40" rx="4" class="os"/><text x="700" y="185" text-anchor="middle" class="t">Linux</text><path d="M630,180 L648,180" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="222" width="14" height="14" rx="3" class="rom"/><text x="190" y="233" class="ts">chip vendor ROM</text><rect x="303" y="222" width="14" height="14" rx="3" class="ub"/><text x="323" y="233" class="ts">built from U-Boot source</text><rect x="495.4" y="222" width="14" height="14" rx="3" class="fw"/><text x="515.4" y="233" class="ts">other firmware</text><rect x="621.8" y="222" width="14" height="14" rx="3" class="os"/><text x="641.8" y="233" class="ts">operating system</text></svg><figcaption><span class="fig-num">Figure 1.1-10.</span> Three boot chains. Columns line up by role. Only the blue boxes come from the U-Boot tree.</figcaption></figure>

`qemu_arm64` is the simple case, the Orange Pi PC has the stages above, and the 64-bit Allwinner
chips add TF-A, described at the end of this section. The lab runs the first two in QEMU, which
can also emulate the Orange Pi PC. For that board QEMU does the BootROM's step itself. The 64-bit
Allwinner chain is not in the lab.

SPL is not the only extra stage U-Boot can be built as. [Figure 1.1-11](#fig-phases) lists all of them.

<figure class="figure" id="fig-phases" data-fig="phases"><svg viewBox="0 0 770 145" role="img" aria-label="The phases U-Boot can be built as"><defs><marker id="ah-phases" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="6" y="10" width="170" height="50" rx="4" class="note"/><text x="91" y="33" text-anchor="middle" class="t">TPL</text><text x="91" y="49" text-anchor="middle" class="ts">Tertiary Program Loader</text><rect x="202" y="10" width="170" height="50" rx="4" class="note"/><text x="287" y="33" text-anchor="middle" class="t">VPL</text><text x="287" y="49" text-anchor="middle" class="ts">Verifying Program Loader</text><path d="M176,35 L200,35" class="ln" marker-end="url(#ah-phases)"/><rect x="398" y="10" width="170" height="50" rx="4" class="ub"/><text x="483" y="33" text-anchor="middle" class="t">SPL</text><text x="483" y="49" text-anchor="middle" class="ts">Secondary Program Loader</text><path d="M372,35 L396,35" class="ln" marker-end="url(#ah-phases)"/><rect x="594" y="10" width="170" height="50" rx="4" class="ub"/><text x="679" y="33" text-anchor="middle" class="t">U-Boot proper</text><text x="679" y="49" text-anchor="middle" class="ts">the full U-Boot</text><path d="M568,35 L592,35" class="ln" marker-end="url(#ah-phases)"/><text x="91" y="82" text-anchor="middle" class="ts">very early init,</text><text x="91" y="98" text-anchor="middle" class="ts">loads SPL</text><text x="287" y="82" text-anchor="middle" class="ts">picks one of</text><text x="287" y="98" text-anchor="middle" class="ts">several SPLs (A/B)</text><text x="483" y="82" text-anchor="middle" class="ts">sets up DRAM,</text><text x="483" y="98" text-anchor="middle" class="ts">loads U-Boot</text><text x="679" y="82" text-anchor="middle" class="ts">command line,</text><text x="679" y="98" text-anchor="middle" class="ts">boot logic</text><rect x="6" y="122" width="14" height="14" rx="3" class="note"/><text x="26" y="133" class="ts">optional, few boards</text><rect x="184" y="122" width="14" height="14" rx="3" class="ub"/><text x="204" y="133" class="ts">built from U-Boot source</text></svg><figcaption><span class="fig-num">Figure 1.1-11.</span> The phases U-Boot can be built as. From doc/usage/spl_boot.rst. The Orange Pi PC uses SPL and U-Boot proper.</figcaption></figure>

SPL is one of several phases U-Boot can be built as
([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L9-L27)). TPL (Tertiary Program Loader) and VPL
(Verifying Program Loader) are optional and few boards use them. VPL is for A/B verified boot, where
two copies of the software are kept so that a bad update can fall back to the other.

On the 64-bit Allwinner chips, SPL also loads BL31 from Trusted Firmware-A (TF-A), the reference
secure software for Armv8-A. TF-A names its images after boot loader stages, so BL31 is "Boot
Loader stage 3-1"
([TF-A firmware design](https://tf-a.docs.trustedfirmware.org/en/latest/design/firmware-design.html)).
BL31 runs first and then starts U-Boot, which TF-A calls BL33
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L38-L41),
[`spl.rst`](uboot:doc/develop/spl.rst#L114-L116)). It stays in memory after boot and provides PSCI
(Power State Coordination Interface, the calls an OS makes to turn CPU cores on and off). SPL finds
BL31 and U-Boot in one FIT (Flattened Image Tree) image, a U-Boot format that packs several images
into one file. Some SoCs add SCP firmware there, for the System Control Processor, a small
management core ([`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L65-L96)). Post 8.4
covers the hand-over to TF-A.

On RISC-V, SPL can start OpenSBI instead, which implements the SBI (Supervisor Binary Interface,
the firmware calls a RISC-V OS makes) and then starts U-Boot
([`spl.rst`](uboot:doc/develop/spl.rst#L114-L119)).

## What U-Boot proper does

Once it runs from DRAM, U-Boot proper is a full program of its own. [Figure 1.1-12](#fig-proper) shows
its parts and the ways it starts an OS.

<figure class="figure" id="fig-proper" data-fig="proper"><svg viewBox="0 0 770 265" role="img" aria-label="What U-Boot proper is made of"><defs><marker id="ah-proper" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="430" height="235" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot proper</text><rect x="25" y="50" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="73" text-anchor="middle" class="t">shell</text><text x="122.5" y="89" text-anchor="middle" class="ts">commands you type</text><rect x="235" y="50" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="73" text-anchor="middle" class="t">environment</text><text x="332.5" y="89" text-anchor="middle" class="ts">variables, boot config</text><rect x="25" y="115" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="138" text-anchor="middle" class="t">driver model</text><text x="122.5" y="154" text-anchor="middle" class="ts">storage, net, USB, video</text><rect x="235" y="115" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="138" text-anchor="middle" class="t">device tree</text><text x="332.5" y="154" text-anchor="middle" class="ts">what hardware exists</text><rect x="25" y="185" width="405" height="50" rx="4" class="ub"/><text x="227.5" y="208" text-anchor="middle" class="t">autoboot</text><text x="227.5" y="224" text-anchor="middle" class="ts">countdown, then the boot command</text><path d="M430,210 L480,210" class="ln"/><path d="M480,60 L480,210" class="ln"/><rect x="520" y="35" width="240" height="50" rx="4" class="os"/><text x="640" y="58" text-anchor="middle" class="t">FIT or legacy image</text><text x="640" y="74" text-anchor="middle" class="ts">bootm</text><path d="M480,60 L518,60" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="110" width="240" height="50" rx="4" class="os"/><text x="640" y="133" text-anchor="middle" class="t">Linux kernel Image</text><text x="640" y="149" text-anchor="middle" class="ts">booti, bootz</text><path d="M480,135 L518,135" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="185" width="240" height="50" rx="4" class="os"/><text x="640" y="208" text-anchor="middle" class="t">UEFI application</text><text x="640" y="224" text-anchor="middle" class="ts">bootefi: GRUB, Linux</text><path d="M480,210 L518,210" class="ln" marker-end="url(#ah-proper)"/></svg><figcaption><span class="fig-num">Figure 1.1-12.</span> What U-Boot proper is made of. The parts of U-Boot proper, and the three ways it starts an OS.</figcaption></figure>

U-Boot proper runs from DRAM with no OS under it. The driver model runs the hardware, the device
tree says what hardware there is, the environment holds the boot configuration, and the shell is
the prompt you type at. If you type nothing, autoboot counts down and runs the boot command.

For UEFI (Unified Extensible Firmware Interface, the firmware interface PCs use), U-Boot implements
the part that the Embedded Base Boot Requirements (EBBR) ask for
([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L16-L23)). That is enough to run GRUB (the GRand
Unified Bootloader) or the Linux kernel as UEFI applications
([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L7-L11)). All the U-Boot builds in
the lab have this turned on. Part 3 follows U-Boot from reset to the prompt, and Part 7 covers starting an
OS.

## What is left after the OS starts

Most of U-Boot is gone once Linux runs, but not all of it. [Figure 1.1-13](#fig-after) compares memory
before and after the jump to the kernel.

<figure class="figure" id="fig-after" data-fig="after"><svg viewBox="0 0 770 300" role="img" aria-label="Orange Pi PC before and after Linux starts"><defs><marker id="ah-after" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="210" y="22" text-anchor="middle" class="tb">while U-Boot runs</text><rect x="110" y="40" width="200" height="150" rx="4" class="mem"/><text x="120" y="58" class="ts">DRAM</text><rect x="110" y="220" width="200" height="60" rx="4" class="mem"/><text x="120" y="238" class="ts">SRAM A2</text><rect x="122" y="244" width="176" height="28" rx="4" class="ub"/><text x="210" y="263" text-anchor="middle" class="ts">PSCI code</text><text x="600" y="22" text-anchor="middle" class="tb">after Linux starts</text><rect x="500" y="40" width="200" height="150" rx="4" class="mem"/><text x="510" y="58" class="ts">DRAM</text><rect x="500" y="220" width="200" height="60" rx="4" class="mem"/><text x="510" y="238" class="ts">SRAM A2</text><rect x="512" y="244" width="176" height="28" rx="4" class="ub"/><text x="600" y="263" text-anchor="middle" class="ts">PSCI code</text><rect x="122" y="64" width="176" height="34" rx="4" class="ub"/><text x="210" y="86" text-anchor="middle" class="ts">U-Boot</text><rect x="122" y="146" width="176" height="34" rx="4" class="os"/><text x="210" y="168" text-anchor="middle" class="ts">kernel, DTB</text><rect x="512" y="64" width="176" height="116" rx="4" class="os"/><text x="600" y="120" text-anchor="middle" class="t">Linux</text><text x="600" y="136" text-anchor="middle" class="ts">uses all of DRAM</text><text x="10" y="48" class="ts mono">0x7fffffff</text><text x="10" y="190" class="ts mono">0x40000000</text><text x="10" y="228" class="ts mono">0x00044000</text><path d="M312,115 L498,115" class="ln" marker-end="url(#ah-after)"/><text x="405" y="105" text-anchor="middle" class="ts">jump to</text><text x="405" y="133" text-anchor="middle" class="ts">the kernel</text><path d="M688,150 L745,150 L745,258 L690,258" class="ln dash" marker-end="url(#ah-after)"/><text x="738" y="203" text-anchor="end" class="ts">calls it to start</text><text x="738" y="216" text-anchor="end" class="ts">CPU cores</text></svg><figcaption><span class="fig-num">Figure 1.1-13.</span> Orange Pi PC before and after Linux starts. The PSCI code in SRAM is the part of U-Boot that stays. Not to scale.</figcaption></figure>

When U-Boot jumps to the kernel, Linux takes the whole machine and reuses U-Boot's memory. Two
things can stay behind:

- **PSCI.** The kernel calls it to turn CPU cores on
  ([`psci_cpu_on()`](uboot:arch/arm/cpu/armv7/sunxi/psci.c#L297)). The 64-bit Allwinner boards get
  it from TF-A. The Orange Pi PC has no TF-A, so U-Boot provides it (`CONFIG_ARMV7_PSCI=y`) and
  leaves the code in SRAM at `CONFIG_ARMV7_SECURE_BASE=0x00044000`, where the H5 keeps its BL31 too
  ([`SUNXI_BL31_BASE`](uboot:arch/arm/mach-sunxi/Kconfig#L267-L269)). When the code has to live in
  DRAM instead, U-Boot marks it reserved in the device tree it hands to the kernel and adds the PSCI
  node ([`psci_update_dt()`](uboot:arch/arm/cpu/armv7/virt-dt.c#L56-L69)).
- **UEFI runtime services.** An OS started through UEFI calls `ExitBootServices()`. U-Boot's memory
  is then released, except for what the runtime services need, which the OS can still call
  ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L829-L836)).

## One code base, many targets

[Figure 1.1-14](#fig-tree) shows how one source tree serves every board.

<figure class="figure" id="fig-tree" data-fig="tree"><svg viewBox="0 0 770 250" role="img" aria-label="One source tree, many targets"><defs><marker id="ah-tree" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="340" height="210" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot source tree</text><rect x="25" y="50" width="310" height="56" rx="4" class="ub"/><text x="180" y="76" text-anchor="middle" class="t">shared code</text><text x="180" y="92" text-anchor="middle" class="ts">boot flow, subsystems, drivers</text><rect x="25" y="124" width="150" height="56" rx="4" class="mem"/><text x="100" y="150" text-anchor="middle" class="t">arch/</text><text x="100" y="166" text-anchor="middle" class="ts">12 architectures</text><rect x="185" y="124" width="150" height="56" rx="4" class="mem"/><text x="260" y="150" text-anchor="middle" class="t">configs/</text><text x="260" y="166" text-anchor="middle" class="ts">1534 defconfigs</text><path d="M350,125 L470,125" class="ln"/><text x="410" y="115" text-anchor="middle" class="ts">one defconfig</text><path d="M470,45 L470,205" class="ln"/><rect x="510" y="20" width="250" height="50" rx="4" class="ub"/><text x="635" y="43" text-anchor="middle" class="t">sandbox</text><text x="635" y="59" text-anchor="middle" class="ts">runs as a Linux program</text><path d="M470,45 L508,45" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="100" width="250" height="50" rx="4" class="ub"/><text x="635" y="123" text-anchor="middle" class="t">qemu_arm64</text><text x="635" y="139" text-anchor="middle" class="ts">QEMU virt, 64-bit Arm</text><path d="M470,125 L508,125" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="180" width="250" height="50" rx="4" class="ub"/><text x="635" y="203" text-anchor="middle" class="t">orangepi_pc</text><text x="635" y="219" text-anchor="middle" class="ts">SPL + U-Boot for the H3</text><path d="M470,205 L508,205" class="ln" marker-end="url(#ah-tree)"/></svg><figcaption><span class="fig-num">Figure 1.1-14.</span> One source tree, many targets. A board is mostly a configuration of shared code. Counts at v2026.10.</figcaption></figure>

The v2026.10 tree has 12 architecture directories under `arch/` (one is `sandbox`, U-Boot built as
a Linux program) and 1534 defconfigs in `configs/`, each one a board or a variant of one. A board
is mostly a configuration, chosen through Kconfig (the configuration system U-Boot shares with the
Linux kernel), while the boot flow and the subsystems are shared. That is why what you learn on
QEMU and sandbox carries over to a real board. Part 2 covers the build system.

U-Boot releases about every three months, and versions are named after the year and month
([`release_cycle.rst`](uboot:doc/develop/release_cycle.rst#L9-L12),
[version numbers](uboot:doc/develop/release_cycle.rst#L40-L45)). This handbook follows v2026.10,
released on 5 October 2026, and every source link points to that tag.

:::tip[Key points]
- The bootloader sets up the hardware, loads the kernel into RAM and jumps to it.
- On most SoCs the CPU starts in the BootROM, which can only load a small image into the on-chip
  SRAM. With U-Boot, that image is SPL.
- SPL sets up DRAM and loads U-Boot proper, which loads and starts the kernel.
- After the jump, almost nothing of U-Boot is left: PSCI code on some 32-bit boards, and the UEFI
  runtime services when the OS was started through UEFI.
:::
