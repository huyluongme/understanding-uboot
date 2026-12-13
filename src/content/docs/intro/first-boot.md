---
draft: true
title: "First boot: reading the log and trying commands"
description: What each line of the qemu_arm64 boot log means, what autoboot tries, and a first session at the U-Boot prompt.
post: "1.3"
uboot_version: v2026.10
sidebar:
  order: 3
---

[Post 1.2](/understanding-uboot/intro/lab-setup/) ended when the three lab targets booted. This post
stays with one of them, `qemu_arm64`, and reads what it prints, line by line, then uses the command
line to look at the same things from the inside. Each line introduces something the rest of the
handbook comes back to; the point here is to know what it is and where it is covered, not yet how
it works.

Start it the same way as in post 1.2, from the `u-boot/` directory:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin
```

## The boot log

```
U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)

DRAM:  1 GiB
using memory 0x7e44f000-0x7f48f000 for malloc()
Core:  51 devices, 14 uclasses, devicetree: board
Flash: 64 MiB
Loading Environment from Flash...*** Warning - bad CRC, using default environment

In:    serial,usbkbd
Out:   serial,vidconsole
Err:   serial,vidconsole
No USB controllers found
Net:   eth0: virtio-net#32

Hit any key to stop autoboot: 2
```

**`U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)`** is the banner: the version and the time your
binary was built. Everything before it ran without a console. On boards with SPL (the Orange Pi PC
in post 1.2) you see two banners, one per stage.

**`DRAM:  1 GiB`** is the RAM U-Boot found. On a real board this comes after a driver has set up
the memory controller. On `qemu_arm64` there is nothing to set up: the board code reads the size
from the device tree ([`dram_init()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L120-L138)). A
**device tree** is a data structure that describes the hardware: how much memory there is and at
which address, which devices exist, where their registers are. It is the same format Linux uses.
QEMU builds one for its `virt` machine and places it at the start of RAM, and the board code tells
U-Boot to use it ([`board_fdt_blob_setup()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L147-L153)).
Part 4 starts with the device tree.

**`using memory 0x7e44f000-0x7f48f000 for malloc()`** is the heap, 16 MiB plus 256 KiB for the
environment, near the top of the 1 GiB of RAM. It is up there because U-Boot has already copied
itself to the top of RAM before this line is printed; that move, relocation, is the core of Part 3.
This line is also an accident of configuration. It is a
[`debug()`](uboot:common/dlmalloc.c#L611-L612) message, normally compiled out, but
[`dlmalloc.c`](uboot:common/dlmalloc.c#L11-L13) turns debug output on when `CONFIG_UNIT_TEST` is
set, and [`qemu_arm64_defconfig`](uboot:configs/qemu_arm64_defconfig#L81) sets it. The Orange Pi PC
log has no such line. What a boot log shows depends on the configuration as much as on the board.

**`Core:  51 devices, 14 uclasses, devicetree: board`** comes from the **driver model**, the
framework that manages every piece of hardware U-Boot knows about. Each one is a *device*, and
devices are grouped into *uclasses* by what they do: serial ports in one, Ethernet controllers in
another, and so on ([`dm_announce()`](uboot:common/board_r.c#L545-L561)). `devicetree: board`
says where the device tree came from: from the board code, which here means from QEMU. The Orange
Pi PC prints `devicetree: separate` instead, because its tree is built with U-Boot and appended to
the image. Part 4 covers the driver model.

**`Flash: 64 MiB`** is NOR flash, two banks of 32 MiB. The first bank, at address 0, is where
`-bios` put U-Boot and where the CPU started.

**`Loading Environment from Flash...*** Warning - bad CRC, using default environment`** is about
the **environment**: a set of named text variables that hold U-Boot's settings, such as the boot
delay, the boot command and the addresses to load a kernel to
([`doc/usage/environment.rst`](uboot:doc/usage/environment.rst#L6-L16)). U-Boot keeps it in
storage with a CRC; on this board, in the second flash bank at `CONFIG_ENV_ADDR=0x4000000`
([defconfig](uboot:configs/qemu_arm64_defconfig#L14)). At every fresh QEMU start that area holds
nothing valid, the CRC check fails, and U-Boot falls back to the default environment built into
the binary ([`env_set_default()`](uboot:env/common.c#L388-L396)). On a new board this warning is
normal, and it goes away once the environment is saved, which you will do below. Post 7.4 covers the
environment.

**`In:`, `Out:`, `Err:`** name the console devices for input, output and errors. `serial` is the
UART that QEMU connects to your terminal; `usbkbd` and `vidconsole` are a USB keyboard and a screen.
The lists come from the `stdin`, `stdout` and `stderr` variables in the board's default
environment ([`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L7)). With
`-nographic` and no USB controller, only `serial` is actually there. Post 5.3 covers the console.

**`No USB controllers found`** is the output of `usb start`, which runs because the environment
variable `preboot` is set to it (from `CONFIG_PREBOOT`). The QEMU command line above adds no USB
controller, so the USB subsystem finds none
([usb-uclass.c](uboot:drivers/usb/host/usb-uclass.c#L465-L467)).

**`Net:   eth0: virtio-net#32`** is the network device: a virtio network card that QEMU adds to the
`virt` machine by default, connected to QEMU's built-in user-mode network.

**`Hit any key to stop autoboot: 2`** counts down `bootdelay` seconds
([autoboot.c](uboot:common/autoboot.c#L371-L390)). A key press drops you at the prompt. Without one,
U-Boot runs the command stored in the variable `bootcmd`.

## What autoboot tries

Let the countdown run out once. On this build `bootcmd` is `bootflow scan -lb`, the default for
boards that use standard boot ([`BOOTCOMMAND`](uboot:boot/Kconfig#L2011-L2014)). It means "scan
everything that could hold an OS, list what you find, and boot what you find"
([`doc/usage/cmd/bootflow.rst`](uboot:doc/usage/cmd/bootflow.rst#L53-L67)):

```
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

Standard boot splits the search in two. A **bootdev** is a place an OS can come from: a disk, a
network interface, QEMU's firmware interface (`fw-cfg`). A **bootmeth** is a way of booting
from it: an `extlinux.conf` file, a boot script, an EFI application. The variable `boot_targets`
sets the order of the bootdevs
([`doc/develop/bootstd/overview.rst`](uboot:doc/develop/bootstd/overview.rst#L149-L159)); here it
is `qfw usb scsi virtio nvme dhcp`. The log follows that order. The EFI boot manager finds nothing
to boot. QEMU's `fw-cfg` has no kernel because none was given with `-kernel`. The SCSI (Small Computer System Interface) scan
finds
no disks. Last, the network: QEMU's user-mode network hands out an address by DHCP (Dynamic Host
Configuration Protocol), and the TFTP (Trivial File Transfer Protocol) request for a boot file is refused. Nothing is left, and U-Boot drops to the prompt. Post 7.5 is
about standard boot, and makes this scan find a kernel.

## The command line

`=>` is U-Boot's prompt. The shell is `hush`, which is similar to the Bourne shell: it has
variables, `if`, `for` and `while`
([`doc/usage/cmdline.rst`](uboot:doc/usage/cmdline.rst#L29-L43)). This build also has line editing,
command history and Tab completion. Ctrl-C interrupts a running command. Two habits save time from the start:

- `help` lists every command in the build (124 entries here, aliases included), and
  `help <command>` prints its usage.
- Numbers are hexadecimal by default, with or without `0x`: `md 1000` reads address `0x1000`
  ([`doc/usage/cmdline.rst`](uboot:doc/usage/cmdline.rst#L64-L75)). A few commands, such as
  `i2c speed`, take decimal; their help says so.

```
=> help md
md - memory display

Usage:
md [.b, .w, .l, .q] address [# of objects]
=> version
U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)

aarch64-linux-gnu-gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0
GNU ld (GNU Binutils for Ubuntu) 2.46
```

`bdinfo`, shown in post 1.2, prints the memory layout U-Boot settled on. The sections below look
at three other things the boot log mentioned: the environment, the devices and the memory.

### The environment

`printenv` prints every variable. Most of them come from the board's
[`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L13); a few, such as `bootcmd`,
`bootdelay` and `preboot`, come from Kconfig options:

```
=> printenv
arch=arm
baudrate=115200
board=qemu-arm
board_name=qemu-arm
boot_targets=qfw usb scsi virtio nvme dhcp
bootcmd=bootflow scan -lb
bootdelay=2
cpu=armv8
ethaddr=52:54:00:12:34:56
fdt_addr=0x40000000
fdtcontroladdr=7e34ed80
kernel_addr_r=0x40400000
loadaddr=0x40200000
preboot=usb start
...
stdin=serial,usbkbd
stdout=serial,vidconsole
...

Environment size: 471/262140 bytes
```

`setenv` changes a variable, `$name` reads one, and `saveenv` writes the whole environment to its
storage. Until `saveenv`, changes live only in RAM. Change the boot delay, save, and reset:

```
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

U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)
...
Loading Environment from Flash... OK
...
Hit any key to stop autoboot: 5
```

The warning from the first boot is gone and the countdown starts at 5. The saved copy lasts until
QEMU exits; the next QEMU start shows the warning again, because this lab gives the second flash
bank no backing file.

### The devices

`dm tree` prints every device the driver model knows about, as a tree that mostly follows the
device tree (trimmed here; the full output has 32 `virtio_mmio` entries):

```
=> dm tree
 Class     Seq    Probed  Driver                Name
-----------------------------------------------------------
 root          0  [ + ]   root_driver           root_driver
 firmware      0  [   ]   psci                  |-- psci
 sysreset      0  [   ]   psci-sysreset         |   `-- psci-sysreset
 qfw           0  [   ]   qfw_mmio              |-- fw-cfg@9020000
 bootdev       0  [   ]   qfw_bootdev           |   `-- fw-cfg@9020000.bootdev
 virtio        0  [   ]   virtio-mmio           |-- virtio_mmio@a000000
 ...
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

Each row is one device: its uclass, the driver bound to it and its name. The names you have seen
before are here: `pl011@9000000` is the serial console, `virtio-net#32` the network card from the
`Net:` line, `flash@0` the flash from the `Flash:` line, and the bootdevs and bootmeths that
autoboot went through. `[ + ]` in the Probed column means the device is active
([`doc/usage/cmd/dm.rst`](uboot:doc/usage/cmd/dm.rst#L110-L125)). Most rows are not: U-Boot
starts a device only when something needs it
([driver model design](uboot:doc/develop/driver-model/design.rst#L703-L706)). The serial port, the
network card and the flash were used during boot; the real-time clock never was.

The tree itself can be read too. `fdtcontroladdr` holds the address of the device tree U-Boot is
using, and the `fdt` command reads it:

```
=> fdt addr $fdtcontroladdr
Working FDT set to 7e34ed80
=> fdt print / compatible
compatible = "linux,dummy-virt"
```

`linux,dummy-virt` is the name QEMU gives its `virt` machine. Part 4 explains what `compatible` is
for.

### Memory

`md` displays memory and `mw` writes it; the suffix sets the width (`.b`, `.w`, `.l` for 32 bits,
`.q` for 64). Start at the beginning of RAM, where QEMU put its device tree:

```
=> md.l 0x40000000 2
40000000: edfe0dd0 00001000                    ........
```

A device tree blob starts with the magic number `0xd00dfeed`, stored big-endian. `md.l` reads
32-bit words in the CPU's little-endian order, so the bytes `d0 0d fe ed` come out as `edfe0dd0`.
The second word is the size of the tree, `0x00100000` (1 MiB), byte-swapped the same way.

Now try writing, once to RAM and once to address `0x100`, which is in flash:

```
=> mw.l 0x40000100 0x12345678
=> md.l 0x40000100 1
40000100: 12345678                             xV4.
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
=> mw.l 0x100 0x12345678
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
```

The write to RAM sticks, the write to flash does not: flash is programmed by sending it commands,
which is what `saveenv` did above, not by plain stores. The bytes at `0x100` are U-Boot's own
instructions. `flinfo` shows the layout of both banks and marks some sectors `RO`:

```
=> flinfo

Bank # 1: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
  ...
  Sector Start Addresses:
  00000000   RO   00020000   RO   00040000   RO   00060000   RO   00080000   RO
  000A0000   RO   000C0000   RO   000E0000   RO   00100000   RO   00120000   RO
  00140000   RO   00160000   RO   00180000        001A0000        001C0000
  ...
Bank # 2: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
  ...
  04000000   RO   04020000   RO   04040000        04060000        04080000
  ...
```

The flash driver protects two ranges at start-up
([cfi_flash.c](uboot:drivers/mtd/cfi_flash.c#L2368-L2383)): the sectors that hold U-Boot itself,
at the start of bank 1, and the sectors of the environment, at `0x4000000` in bank 2. That is why
`saveenv` printed "Un-Protected 2 sectors" before erasing and "Protected 2 sectors" after.

## Leaving

`poweroff` stops QEMU, and so does Ctrl-A X. `reset` restarts U-Boot inside the same QEMU,
which keeps whatever was saved to flash.

Every line of the boot log came from some file in the U-Boot tree, and most of them have been
linked above. Post 1.4 starts from those files and shows how the tree is organised, so that you can
find the code behind any line or command yourself.
