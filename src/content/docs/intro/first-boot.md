---
title: "First boot: reading the log and trying commands"
description: What each line of the qemu_arm boot log means, what autoboot tries, and a first session at the U-Boot prompt.
post: "1.3"
uboot_version: v2026.10
sidebar:
  order: 3
---

This section reads the boot log of `qemu_arm` line by line, lets autoboot run once to see what it
tries, then uses the prompt to look at the environment, the devices and the memory. You need the
`qemu_arm` build from [Section 1.2](/understanding-uboot/intro/lab-setup/).

## The boot log

Start `qemu_arm` from the `u-boot/` directory as in Section 1.2, and press a key during the
countdown:

```sh
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin
```

```
U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)

DRAM:  1 GiB
using memory 0x7e686000-0x7f6c6000 for malloc()
Core:  51 devices, 14 uclasses, devicetree: board
Flash: 64 MiB
*** Warning - bad CRC, using default environment

In:    serial,usbkbd
Out:   serial,vidconsole
Err:   serial,vidconsole
No USB controllers found
Net:   eth0: virtio-net#32

Hit any key to stop autoboot: 0
=>
```

Each line is printed by one step of U-Boot's start-up. [Figure 1.3-1](#fig-log) lists the steps in
order, with the line each one prints and where U-Boot runs at the time.

<figure class="figure" id="fig-log" data-fig="log"><svg viewBox="0 0 770 518" role="img" aria-label="What U-Boot does while it prints the boot log"><defs><marker id="ah-log" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="295" y="16" text-anchor="middle" class="ts">U-Boot</text><text x="466" y="16" class="ts">the log shows</text><rect x="160" y="30" width="270" height="30" rx="4" class="ub"/><text x="295" y="50" text-anchor="middle" class="t">print the banner</text><path d="M430,45.0 L458,45.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="50" class="ts mono">U-Boot 2026.10 (...)</text><rect x="160" y="74" width="270" height="30" rx="4" class="ub"/><text x="295" y="94" text-anchor="middle" class="t">read the RAM size</text><path d="M295.0,60 L295.0,72" class="ln" marker-end="url(#ah-log)"/><path d="M430,89.0 L458,89.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="94" class="ts mono">DRAM:  1 GiB</text><rect x="160" y="118" width="270" height="30" rx="4" class="run"/><text x="295" y="138" text-anchor="middle" class="t">copy itself near the top of RAM</text><path d="M295.0,104 L295.0,116" class="ln" marker-end="url(#ah-log)"/><path d="M430,133.0 L458,133.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="138" class="ts">(nothing)</text><rect x="160" y="162" width="270" height="30" rx="4" class="ub"/><text x="295" y="182" text-anchor="middle" class="t">set up the heap</text><path d="M295.0,148 L295.0,160" class="ln" marker-end="url(#ah-log)"/><path d="M430,177.0 L458,177.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="182" class="ts mono">using memory ... for malloc()</text><rect x="160" y="206" width="270" height="30" rx="4" class="ub"/><text x="295" y="226" text-anchor="middle" class="t">start the driver model</text><path d="M295.0,192 L295.0,204" class="ln" marker-end="url(#ah-log)"/><path d="M430,221.0 L458,221.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="226" class="ts mono">Core:  51 devices, 14 uclasses</text><rect x="160" y="250" width="270" height="30" rx="4" class="ub"/><text x="295" y="270" text-anchor="middle" class="t">find the flash</text><path d="M295.0,236 L295.0,248" class="ln" marker-end="url(#ah-log)"/><path d="M430,265.0 L458,265.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="270" class="ts mono">Flash: 64 MiB</text><rect x="160" y="294" width="270" height="30" rx="4" class="ub"/><text x="295" y="314" text-anchor="middle" class="t">load the environment</text><path d="M295.0,280 L295.0,292" class="ln" marker-end="url(#ah-log)"/><path d="M430,309.0 L458,309.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="314" class="ts mono">*** Warning - bad CRC ...</text><rect x="160" y="338" width="270" height="30" rx="4" class="ub"/><text x="295" y="358" text-anchor="middle" class="t">set up the console</text><path d="M295.0,324 L295.0,336" class="ln" marker-end="url(#ah-log)"/><path d="M430,353.0 L458,353.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="358" class="ts mono">In: / Out: / Err:</text><rect x="160" y="382" width="270" height="30" rx="4" class="ub"/><text x="295" y="402" text-anchor="middle" class="t">start USB</text><path d="M295.0,368 L295.0,380" class="ln" marker-end="url(#ah-log)"/><path d="M430,397.0 L458,397.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="402" class="ts mono">No USB controllers found</text><rect x="160" y="426" width="270" height="30" rx="4" class="ub"/><text x="295" y="446" text-anchor="middle" class="t">find the network card</text><path d="M295.0,412 L295.0,424" class="ln" marker-end="url(#ah-log)"/><path d="M430,441.0 L458,441.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="446" class="ts mono">Net:   eth0: virtio-net#32</text><rect x="160" y="470" width="270" height="30" rx="4" class="ub"/><text x="295" y="490" text-anchor="middle" class="t">count down bootdelay</text><path d="M295.0,456 L295.0,468" class="ln" marker-end="url(#ah-log)"/><path d="M430,485.0 L458,485.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="490" class="ts mono">Hit any key to stop autoboot</text><path d="M148,32 L140,32 L140,102 L148,102" class="ln"/><text x="132" y="71" text-anchor="end" class="ts">runs from flash</text><text x="132" y="137" text-anchor="end" class="ta">relocation</text><path d="M148,164 L140,164 L140,498 L148,498" class="ln"/><text x="132" y="335" text-anchor="end" class="ts">runs from RAM</text></svg><figcaption><span class="fig-num">Figure 1.3-1.</span> What U-Boot does while it prints the boot log.</figcaption></figure>

The first two lines come from U-Boot running in flash. The banner gives the version and the time
your `u-boot.bin` was built. `DRAM:  1 GiB` is the size of the RAM. A real board learns it while it
sets up the DRAM controller, as SPL does on the Orange Pi PC. The `virt` machine needs no setup:
QEMU puts a device tree at the start of RAM, and the
[board code](uboot:board/emulation/qemu-arm/qemu-arm.c#L120-L153) reads the size from it. The size
is 1 GiB because the QEMU command has `-m 1G`.

U-Boot then copies itself near the top of RAM, the relocation from Section 1.1. That step prints
nothing, and every later line comes from the copy in RAM. Section 3.6 explains how the copy works.

`using memory ... for malloc()` gives the range of the heap, the memory U-Boot hands out as it
runs. It ends at `0x7f6c6000`, where U-Boot's copy starts. Most boards do not print this line.
`qemu_arm` prints it because its configuration turns on extra debug messages in
[`dlmalloc.c`](uboot:common/dlmalloc.c#L11-L13), the file that hands out the heap.

`Core:` comes from the driver model, the part of U-Boot that manages hardware. Every piece of
hardware U-Boot knows about is a device, and devices are grouped by what they do into uclasses:
serial ports in one, network cards in another. `devicetree: board` means the device tree
came from the board code, which here means from QEMU. The Orange Pi PC prints `separate`, because
its device tree is built along with U-Boot. Chapter 4 covers both.

`Flash: 64 MiB` is the NOR flash: two banks of 32 MiB. Bank 1 at `0x00000000` holds `u-boot.bin`,
and bank 2 at `0x04000000` is kept for the environment. The environment is the set of variables that
holds U-Boot's settings, which you met in Section 1.1. The next few lines of the log name some of
these variables, and [The environment](#the-environment) below shows how to read and change them at
the prompt.

The `bad CRC` line is about the environment, and Section 1.2 explained why the CRC does not match.
One thing differs from the log in Section 1.2: your screen shows only the warning, without `Loading
Environment from Flash...` in front of it. U-Boot prints that text first, moves the cursor back to
the start of the line, then prints the warning over it. A log saved to a file has nothing written
over, so it keeps both.

`In:`, `Out:` and `Err:` name the console devices for input, output and error messages. The lists
come from the environment variables `stdin`, `stdout` and `stderr`. `usbkbd` is a USB keyboard and
`vidconsole` a screen. With `-nographic` and no USB, only `serial` is there.

`No USB controllers found` comes from the
[board code](uboot:board/emulation/qemu-arm/qemu-arm.c#L105-L118), which starts USB so that a USB
keyboard can be used. The QEMU command adds no USB controller.

`Net:` lists the network card. QEMU's `virt` machine has a virtio network card by default (virtio
is a family of simple devices made for virtual machines), connected to a small network that QEMU
runs inside itself.

The countdown waits `bootdelay` seconds, two on this board, for you to press a key. If you do,
U-Boot stops at the prompt. If not, it runs the command stored in the variable `bootcmd`.

## What autoboot does

[Figure 1.3-2](#fig-autoboot) shows what happens when the countdown ends.

<figure class="figure" id="fig-autoboot" data-fig="autoboot"><svg viewBox="0 0 700 466" role="img" aria-label="What happens when the countdown ends"><defs><marker id="ah-autoboot" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="160" y="10" width="200" height="50" rx="4" class="ub"/><text x="260" y="33" text-anchor="middle" class="t">count down</text><text x="260" y="49" text-anchor="middle" class="ts">bootdelay = 2</text><path d="M260.0,60 L260.0,88" class="ln" marker-end="url(#ah-autoboot)"/><polygon points="160,115 185,90 335,90 360,115 335,140 185,140" class="mem"/><text x="260" y="120" text-anchor="middle" class="t">key pressed?</text><path d="M360,115 L468,115" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="108" text-anchor="middle" class="ts">yes</text><rect x="470" y="90" width="170" height="50" rx="4" class="ub"/><text x="555" y="120" text-anchor="middle" class="t">prompt =&gt;</text><path d="M260.0,140 L260.0,168" class="ln" marker-end="url(#ah-autoboot)"/><text x="268" y="158" class="ts">no</text><rect x="160" y="170" width="200" height="50" rx="4" class="ub"/><text x="260" y="193" text-anchor="middle" class="t">run bootcmd</text><text x="260" y="209" text-anchor="middle" class="ts">bootflow scan -lb</text><path d="M260.0,220 L260.0,248" class="ln" marker-end="url(#ah-autoboot)"/><rect x="160" y="250" width="200" height="50" rx="4" class="ub"/><text x="260" y="273" text-anchor="middle" class="t">try the next bootdev</text><text x="260" y="289" text-anchor="middle" class="ts">from boot_targets</text><text x="374" y="280" class="ts mono">qfw, usb, scsi, virtio, nvme, dhcp</text><path d="M260.0,300 L260.0,328" class="ln" marker-end="url(#ah-autoboot)"/><polygon points="160,355 185,330 335,330 360,355 335,380 185,380" class="mem"/><text x="260" y="360" text-anchor="middle" class="t">OS found?</text><path d="M360,355 L468,355" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="348" text-anchor="middle" class="ts">yes</text><rect x="470" y="330" width="170" height="50" rx="4" class="os"/><text x="555" y="360" text-anchor="middle" class="t">boot the OS</text><path d="M260.0,380 L260.0,408" class="ln" marker-end="url(#ah-autoboot)"/><text x="268" y="398" class="ts">no</text><polygon points="160,435 185,410 335,410 360,435 335,460 185,460" class="mem"/><text x="260" y="440" text-anchor="middle" class="t">bootdevs left?</text><path d="M160,435 L110,435 L110,275 L158,275" class="ln" marker-end="url(#ah-autoboot)"/><text x="102" y="360" text-anchor="end" class="ts">yes</text><path d="M360,435 L468,435" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="428" text-anchor="middle" class="ts">no</text><rect x="470" y="410" width="170" height="50" rx="4" class="ub"/><text x="555" y="440" text-anchor="middle" class="t">prompt =&gt;</text></svg><figcaption><span class="fig-num">Figure 1.3-2.</span> What happens when the countdown ends.</figcaption></figure>

On this build `bootcmd` is `bootflow scan -lb`, the
[default](uboot:boot/Kconfig#L2011-L2016) for boards that use standard boot. `bootflow scan` looks for an operating system
it can boot, `-l` lists what it finds and `-b` boots the first one that works
([`bootflow.rst`](uboot:doc/usage/cmd/bootflow.rst#L53-L68)).

Standard boot calls each place an OS can come from a bootdev: a disk, a network card, QEMU's
firmware interface. A way of booting from it, such as a boot script or an EFI program, is a
bootmeth. The variable `boot_targets` sets the order of the bootdevs
([`overview.rst`](uboot:doc/develop/bootstd/overview.rst#L149-L159)):

```
=> printenv bootcmd boot_targets
bootcmd=bootflow scan -lb
boot_targets=qfw usb scsi virtio nvme dhcp
```

Start QEMU again and let the countdown run out:

```
Hit any key to stop autoboot: 0
Scanning for bootflows in all bootdevs
Seq  Method       State   Uclass    Part  Name                      Filename
---  -----------  ------  --------  ----  ------------------------  ----------------
Scanning global bootmeth 'efi_mgr':
Cannot persist EFI variables without system partition
Missing TPMv2 device for EFI_TCG_PROTOCOL
Missing RNG device for EFI_RNG_PROTOCOL
Scanning bootdev 'fw-cfg@9020000.bootdev':
fatal: no kernel available
scanning bus for devices...
Scanning bootdev 'virtio-net#32.bootdev':
BOOTP broadcast 1
DHCP client bound to address 10.0.2.15 (2 ms)
*** Warning: no boot file name; using '0A00020F.img'
Using virtio-net#32 device
TFTP from server 10.0.2.2; our IP address is 10.0.2.15
Filename '0A00020F.img'.
Load address: 0x40400000
Loading: *
TFTP error: 'Access violation' (2)
Not retrying...
No more bootdevs
---  -----------  ------  --------  ----  ------------------------  ----------------
(0 bootflows, 0 valid)
=>
```

The scan follows `boot_targets`:

1. Before the bootdevs, the EFI boot manager looks for boot entries saved in UEFI variables and
   finds none. The three lines under it name UEFI features this machine lacks, and do no harm.
2. `qfw`: QEMU's firmware interface has no kernel, because the QEMU command has no `-kernel`.
3. `usb`, `scsi`, `virtio` and `nvme` find no disks. Only the SCSI scan prints a line.
4. `dhcp`: U-Boot gets the address `10.0.2.15` from QEMU's network over DHCP (Dynamic Host
   Configuration Protocol). The DHCP reply names no file to boot, so U-Boot makes up a name from
   the address in hex (`0A00020F` is 10.0.2.15) and asks for it over TFTP (Trivial File Transfer
   Protocol). QEMU has no files to serve, so the request is refused.

With every bootdev tried and no OS found, U-Boot goes back to the prompt. In Section 7.5 the same
scan finds a kernel.

## The command line

`=>` is the prompt. The shell behind it is hush, which works like a small Bourne shell, with
variables, `if`, `for` and `while`
([`cmdline.rst`](uboot:doc/usage/cmdline.rst#L29-L42)). This build also keeps a command history
(up and down arrows) and completes command names with Tab. Ctrl-C stops a running command.

`help` lists all 115 commands of this build, aliases included, and `help` with a command name
explains that command:

```
=> help md
md - memory display

Usage:
md [.b, .w, .l] address [# of objects]
=> version
U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)

arm-linux-gnueabihf-gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0
GNU ld (GNU Binutils for Ubuntu) 2.46
```

Numbers are hexadecimal by default, with or without `0x`, so `md 1000` reads address `0x1000`
([`cmdline.rst`](uboot:doc/usage/cmdline.rst#L64-L80)). A few commands take decimal, and their
help says so.

## The environment

[Figure 1.3-3](#fig-env) shows the three places the environment lives.

<figure class="figure" id="fig-env" data-fig="env"><svg viewBox="0 0 770 270" role="img" aria-label="Where the environment lives"><defs><marker id="ah-env" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="110" width="190" height="56" rx="4" class="memry"/><text x="95" y="136" text-anchor="middle" class="t">flash bank 2, 0x04000000</text><text x="95" y="152" text-anchor="middle" class="ts">saved copy and its CRC</text><path d="M190,138 L278,138" class="ln" marker-end="url(#ah-env)"/><text x="234" y="130" text-anchor="middle" class="ts">at start-up</text><polygon points="280,138 305,113 405,113 430,138 405,163 305,163" class="mem"/><text x="355" y="143" text-anchor="middle" class="t">CRC good?</text><path d="M430,138 L518,138" class="ln" marker-end="url(#ah-env)"/><text x="474" y="131" text-anchor="middle" class="ts">yes</text><rect x="520" y="100" width="240" height="76" rx="4" class="ub"/><text x="640" y="136" text-anchor="middle" class="t">RAM</text><text x="640" y="152" text-anchor="middle" class="ts">the copy commands use</text><text x="700" y="196" text-anchor="middle" class="ts mono">printenv, setenv, $name</text><path d="M355,113 L355,72" class="ln" marker-end="url(#ah-env)"/><text x="363" y="96" class="ts">no</text><rect x="275" y="14" width="160" height="56" rx="4" class="ub"/><text x="355" y="40" text-anchor="middle" class="t">u-boot.bin</text><text x="355" y="56" text-anchor="middle" class="ts">default environment</text><path d="M435,42 L640,42 L640,98" class="ln" marker-end="url(#ah-env)"/><path d="M560,176 L560,240 L95,240 L95,168" class="ln" marker-end="url(#ah-env)"/><text x="330" y="258" text-anchor="middle" class="tb">saveenv</text></svg><figcaption><span class="fig-num">Figure 1.3-3.</span> Where the environment lives.</figcaption></figure>

The environment U-Boot works with is a copy in RAM. At start-up U-Boot fills that copy from flash
bank 2 if the CRC there is good, and from the default environment built into `u-boot.bin` if it is
not. `printenv`, `setenv` and every other command read and change the copy in RAM. Only `saveenv`
writes it back to flash ([`environment.rst`](uboot:doc/usage/environment.rst#L6-L16)).

`printenv` prints every variable:

```
=> printenv
arch=arm
baudrate=115200
board=qemu-arm
board_name=qemu-arm
boot_targets=qfw usb scsi virtio nvme dhcp
bootcmd=bootflow scan -lb
bootdelay=2
cpu=armv7
ethaddr=52:54:00:12:34:56
fdt_addr=0x40000000
fdtcontroladdr=7e585e80
kernel_addr_r=0x40400000
loadaddr=0x40200000
preboot=usb start
pxefile_addr_r=0x40300000
ramdisk_addr_r=0x44000000
scriptaddr=0x40200000
stderr=serial,vidconsole
stdin=serial,usbkbd
stdout=serial,vidconsole
usb_ignorelist=0x1050:*,
vendor=emulation

Environment size: 471/262140 bytes
```

The variables come from three sources. The board's
[`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L13) gives the console devices,
the load addresses and `boot_targets`. The build configuration gives `bootcmd`, `bootdelay` and
`preboot`. U-Boot sets a few itself while it starts, such as `ethaddr`, the network card's MAC
address, and `fdtcontroladdr`, the address of the device tree it uses.

`setenv` changes a variable and `$name` reads one. Change the countdown to five seconds, save, and
restart U-Boot with `reset`:

```
=> echo $bootdelay
2
=> setenv bootdelay 5
=> saveenv
Saving Environment to Flash... Un-Protected 2 sectors
Erasing Flash...
.. done
Erased 2 sectors
Writing to Flash... done
Protected 2 sectors
OK
=> reset
resetting ...

U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)
...
Loading Environment from Flash... OK
...
Hit any key to stop autoboot: 5
```

The warning is gone, and the countdown starts at 5. `reset` restarts U-Boot inside the same QEMU,
so the flash keeps what `saveenv` wrote. When QEMU exits, the flash contents are lost, and the
next start shows `bad CRC` again. The 1.2 command gives flash bank 2 no file to keep its contents
in.

## The devices

`dm tree` prints every device the driver model knows, as a tree of parents and children
(trimmed here):

```
=> dm tree
 Class     Seq    Probed  Driver                Name
-----------------------------------------------------------
 root          0  [ + ]   root_driver           root_driver
 ...
 qfw           0  [ + ]   qfw_mmio              |-- fw-cfg@9020000
 bootdev       0  [   ]   qfw_bootdev           |   `-- fw-cfg@9020000.bootdev
 virtio        0  [   ]   virtio-mmio           |-- virtio_mmio@a000000
 ...
 virtio       31  [   ]   virtio-mmio           |-- virtio_mmio@a003e00
 pci           0  [ + ]   pci_generic_ecam      |-- pcie@10000000
 pci_generi    0  [   ]   pci_generic_drv       |   |-- pci_0:0.0
 virtio       32  [ + ]   virtio-pci.l          |   `-- virtio-pci.l#0
 ethernet      0  [ + ]   virtio-net            |       `-- virtio-net#32
 bootdev       1  [   ]   eth_bootdev           |           `-- virtio-net#32.bootdev
 rtc           0  [   ]   rtc-pl031             |-- pl031@9010000
 serial        0  [ + ]   serial_pl01x          |-- pl011@9000000
 mtd           0  [ + ]   cfi_flash             |-- flash@0
 bootstd       0  [   ]   bootstd_drv           |-- bootstd
 bootmeth      0  [   ]   bootmeth_extlinux     |   |-- extlinux
 ...
```

Each row is one device: its uclass, its number within the uclass, the driver that runs it and its
name ([`dm.rst`](uboot:doc/usage/cmd/dm.rst#L107-L126)). Names such as `pl011@9000000` carry the
address of the device's registers. The devices from the boot log are all here: `pl011@9000000` is
the serial port, `flash@0` the flash and `virtio-net#32` the network card, found on the PCI bus.
The bootdevs and bootmeths that autoboot went through are devices too.

`[ + ]` marks a device that has been started. U-Boot starts a device only when something uses it, so the serial port, the flash and the
network card are started and the real-time clock (`pl031`) is not.

`coninfo` shows which console devices exist:

```
=> coninfo
List of available devices
|-- pl011@9000000 (IO)
|-- serial (IO)
|   |-- stdin
|   |-- stdout
|   |-- stderr
|-- nulldev (IO)
```

There is no `usbkbd` and no `vidconsole`, so input, output and errors all go through `serial`.

## Memory

[Figure 1.3-4](#fig-map) shows the address range of the `virt` machine, laid out like the Allwinner H3
map in [Section 1.1](/understanding-uboot/intro/what-is-uboot/#fig-addrmap).

<figure class="figure" id="fig-map" data-fig="map"><svg viewBox="0 0 770 476" role="img" aria-label="The address range of the virt machine"><defs><marker id="ah-map" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="250" y="10" width="270" height="206" rx="4" class="memry"/><text x="260" y="28" class="ts">RAM, 1 GiB</text><rect x="262" y="32" width="246" height="26" rx="4" class="ub"/><text x="385" y="50" text-anchor="middle" class="ts">U-Boot (the copy)</text><rect x="262" y="60" width="246" height="26" rx="4" class="ub"/><text x="385" y="78" text-anchor="middle" class="ts">heap</text><rect x="262" y="88" width="246" height="84" rx="4" class="mem"/><text x="385" y="135" text-anchor="middle" class="ts">free RAM</text><rect x="262" y="176" width="246" height="30" rx="4" class="mem"/><text x="385" y="196" text-anchor="middle" class="ts">device tree from QEMU</text><text x="530" y="18" class="ts mono">0x7fffffff</text><text x="530" y="58" class="ts mono">0x7f6c6000</text><text x="530" y="86" class="ts mono">0x7e686000</text><text x="530" y="142" class="ts mono">0x42000000</text><text x="530" y="214" class="ts mono">0x40000000</text><path d="M262,138 L508,138" class="ln dash"/><text x="385" y="234" text-anchor="middle" class="ts">⋮</text><rect x="250" y="242" width="270" height="142" rx="4" class="ctrl"/><text x="260" y="260" class="ts">device registers</text><rect x="262" y="266" width="246" height="21" rx="4" class="mem"/><text x="385" y="281.5" text-anchor="middle" class="ts">PCIe</text><text x="530" y="287" class="ts mono">0x10000000</text><rect x="262" y="289" width="246" height="21" rx="4" class="mem"/><text x="385" y="304.5" text-anchor="middle" class="ts">virtio</text><text x="530" y="310" class="ts mono">0x0a000000</text><rect x="262" y="312" width="246" height="21" rx="4" class="mem"/><text x="385" y="327.5" text-anchor="middle" class="ts">fw-cfg</text><text x="530" y="333" class="ts mono">0x09020000</text><rect x="262" y="335" width="246" height="21" rx="4" class="mem"/><text x="385" y="350.5" text-anchor="middle" class="ts">RTC (pl031)</text><text x="530" y="356" class="ts mono">0x09010000</text><rect x="262" y="358" width="246" height="21" rx="4" class="mem"/><text x="385" y="373.5" text-anchor="middle" class="ts">UART (pl011)</text><text x="530" y="379" class="ts mono">0x09000000</text><text x="385" y="400" text-anchor="middle" class="ts">⋮</text><rect x="250" y="406" width="270" height="32" rx="4" class="memry"/><text x="385" y="427" text-anchor="middle" class="ts">flash bank 2: environment</text><text x="530" y="438" class="ts mono">0x04000000</text><rect x="250" y="440" width="270" height="32" rx="4" class="memry"/><text x="385" y="461" text-anchor="middle" class="ts">flash bank 1: u-boot.bin</text><text x="530" y="472" class="ts mono">0x00000000</text><text x="10" y="134" class="t mono">mw.l 0x42000000</text><text x="10" y="152" class="ts">the value stays</text><path d="M150,138 L260,138" class="ln" marker-end="url(#ah-map)"/><text x="10" y="452" class="t mono">mw.l 0</text><text x="10" y="470" class="ts">nothing changes</text><path d="M80,456 L248,456" class="ln" marker-end="url(#ah-map)"/></svg><figcaption><span class="fig-num">Figure 1.3-4.</span> The address range of the virt machine.</figcaption></figure>

`md` (memory display) reads memory and `mw` (memory write) writes it. The suffix sets the width:
`.b` for bytes, `.w` for 16 bits, `.l` for 32 bits. Start at the beginning of RAM, where QEMU put
its device tree, and read the first eight bytes twice, once byte by byte and once as two 32-bit
words:

```
=> md.b 0x40000000 8
40000000: d0 0d fe ed 00 10 00 00                          ........
=> md.l 0x40000000 2
40000000: edfe0dd0 00001000                    ........
```

`md.b` shows the bytes in the order they sit in memory. A device tree starts with two 4-byte
numbers, the magic number and the size of the tree, each stored with its most significant byte
first (big-endian). Read that way, `d0 0d fe ed` is `0xd00dfeed` and `00 10 00 00` is
`0x00100000`, a 1 MiB tree.

`md.l` reads the same bytes four at a time, the way the CPU does. This Arm CPU is little-endian: the
byte at the lowest address is the least significant one. So `d0`, at `0x40000000`, ends up at the
right of the word and `ed`, at `0x40000003`, at the left, giving `edfe0dd0`. Both lines read the
same memory. Only the way the bytes are put together into a number differs. To read a big-endian
number from `md.l` output, reverse the order of the four bytes in the word.

Now write a word, once to RAM and once to flash. The write to RAM is the one from Figure 1.1-4 in
Section 1.1:

```
=> mw.l 0x42000000 0x12345678
=> md.l 0x42000000 1
42000000: 12345678                             xV4.
=> md.b 0x42000000 4
42000000: 78 56 34 12                                      xV4.
=> md.l 0 4
00000000: ea0000b8 e59ff014 e59ff014 e59ff014  ................
=> mw.l 0 0x12345678
=> md.l 0 4
00000000: ea0000b8 e59ff014 e59ff014 e59ff014  ................
```

`md.b` shows how the CPU stored the word: `78 56 34 12`, least significant byte first. The device
tree above is big-endian because the device tree format says so and QEMU wrote it that way, not
because of the CPU. The byte order belongs to whoever wrote the data. Words the CPU writes itself
are little-endian, and `md.l` puts them back together into the number that was written.

The value written to RAM is there, and the flash is unchanged. Flash is written by sending commands
to the flash chip, the way `saveenv` did above, and a plain write does not change it. The four words
at `0x00000000` are the first four instructions the CPU runs after reset. Section 3.2 reads them.

`flinfo` shows the two flash banks, sector by sector (trimmed):

```
=> flinfo

Bank # 1: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
  ...
  Sector Start Addresses:
  00000000   RO   00020000   RO   00040000   RO   00060000   RO   00080000   RO
  000A0000   RO   000C0000   RO   000E0000   RO   00100000   RO   00120000   RO
  00140000        00160000        00180000        001A0000        001C0000
  ...
Bank # 2: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
  ...
  04000000   RO   04020000   RO   04040000        04060000        04080000
  ...
```

`RO` marks a write-protected sector. At start-up the
[flash driver](uboot:drivers/mtd/cfi_flash.c#L2357-L2383) protects the sectors that hold U-Boot,
at the start of bank 1, and the two sectors of the environment, at the start of bank 2. This is why `saveenv`
printed `Un-Protected 2 sectors` before it erased them and `Protected 2 sectors` after.

To leave, type `poweroff` or press Ctrl-A, then X. Both stop QEMU, and the saved environment goes
with it.

## On a real board

The Orange Pi PC from Section 1.2 runs the same U-Boot code with its own configuration. Here is its
log from that section again, trimmed:

```
U-Boot SPL 2026.10 (Dec 13 2026 - 21:38:50 +0700)
DRAM: 1024 MiB
Failed to set core voltage! Can't set CPU frequency
Trying to boot from MMC1


U-Boot 2026.10 (Dec 13 2026 - 21:38:50 +0700) Allwinner Technology

CPU:   Allwinner H3 (SUN8I 0000)
Model: Xunlong Orange Pi PC
DRAM:  1 GiB
Core:  72 devices, 21 uclasses, devicetree: separate
WDT:   Not starting watchdog@1c20ca0
MMC:   mmc@1c0f000: 0
Loading Environment from FAT...Unable to use mmc 0:0...
Warning: HDMI PHY init timeout!
...
In:    serial,usbkbd
Out:   serial,vidconsole
Err:   serial,vidconsole
Net:   eth0: ethernet@1c30000

starting USB...
...
Bus usb@1c1a000: 1 USB Device(s) found
...
       scanning usb for storage devices... 0 Storage Device(s) found
Hit any key to stop autoboot: 0
```

Most of it you can read already. The banner, `DRAM:`, `Core:`, the console lines, `Net:` and the
countdown mean what they mean on `qemu_arm`. The first four lines come from SPL, as Section 1.1
showed, and Section 1.2 explained the lines that appear only because QEMU lacks some of the board's
hardware. That leaves a few lines that `qemu_arm` does not print:

- The banner ends with ` Allwinner Technology`, a text that the configuration of Allwinner boards
  adds to it ([`Kconfig`](uboot:arch/arm/mach-sunxi/Kconfig#L3-L4)).
- `CPU:` names the SoC. The number in brackets is an ID that U-Boot reads from the chip
  ([the SoC code](uboot:arch/arm/mach-sunxi/cpu_info.c#L89-L90)), and QEMU gives `0000`.
- `Model:` is the board's name, taken from the `model` entry of the device tree
  ([the board information code](uboot:common/board_info.c#L68-L75)).
- `WDT:` is the watchdog, a timer that resets the board unless software keeps restarting it. U-Boot
  finds it but does not start it, which is the default on Allwinner boards
  ([`Kconfig`](uboot:drivers/watchdog/Kconfig#L14-L18)).
- `MMC:` lists the SD card controller, named after the address of its registers, with its number,
  0. Commands such as `mmc info` from Section 1.1 use that number.
- `Loading Environment from FAT...` means the environment lives in a file on the SD card instead
  of in flash, and `starting USB...` is the `preboot` variable at work. The board's `.config`
  shows both:

```
$ grep -E '^CONFIG_(ENV_IS_IN_FAT|ENV_FAT_FILE|PREBOOT)=' build-orangepi_pc/.config
CONFIG_PREBOOT="usb start"
CONFIG_ENV_IS_IN_FAT=y
CONFIG_ENV_FAT_FILE="uboot.env"
```

U-Boot looks for `uboot.env` on a FAT partition of the card. `sd.img` holds only U-Boot and has no
partitions, so U-Boot uses the default environment, and `saveenv` has nowhere to write:

```
=> setenv bootdelay 5
=> saveenv
Saving Environment to FAT... Unable to use mmc 0:0...
Failed (1)
```

The `usb start` in `preboot` finds eight USB controllers on the Allwinner H3, one per `Bus` line,
and no USB storage plugged in. On `qemu_arm` the board code had already tried to start USB, so its
`preboot` printed nothing.

Other boards print their own mix of these lines. For a line you do not know, `dm tree` shows the
device it names, `printenv` the variable, and [Section 1.4](/understanding-uboot/intro/reading-the-source/) shows how to find the code that printed
it.

:::tip[Key points]
- U-Boot prints the banner and the RAM size while it runs from flash. Every later line comes from
  its copy near the top of RAM.
- When nobody presses a key, autoboot runs `bootcmd`. Here that is `bootflow scan -lb`, which tries
  the bootdevs in `boot_targets` one by one and goes back to the prompt when it finds no OS.
- Commands work on the environment's copy in RAM. `saveenv` writes that copy to flash bank 2.
- `dm tree` lists the devices from the boot log, and `md` and `mw` read and write any address. RAM
  takes plain writes, flash does not.
- A real board such as the Orange Pi PC prints the same kinds of lines, plus a few for its SoC,
  board name, watchdog and SD card.
:::
