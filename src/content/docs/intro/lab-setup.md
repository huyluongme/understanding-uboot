---
title: "Setting up the lab: sandbox and QEMU"
description: Build U-Boot for sandbox, QEMU virt and the QEMU Orange Pi PC, run each one, and attach GDB.
post: "1.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

This section builds U-Boot for three targets from one source tree and runs all three on your PC:
one as a Linux program, two in QEMU. At the end you use GDB (the GNU debugger) to stop U-Boot
partway and see which function it is in. You need a Debian or Ubuntu PC, and [Section 1.1](/understanding-uboot/intro/what-is-uboot/) first, for
what the BootROM, SPL and U-Boot proper are.

## Three targets

The lab has three targets, all running on your Linux PC, which this book calls the host.
[Figure 1.2-1](#fig-lab) shows what each one starts from and where U-Boot runs.

<figure class="figure" id="fig-lab" data-fig="lab"><svg viewBox="0 0 770 300" role="img" aria-label="The three lab targets"><defs><marker id="ah-lab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="292" rx="4" class="note"/><text x="12" y="20" class="ts">your Linux PC (the host)</text><text x="260" y="50" text-anchor="middle" class="ts">starts from</text><text x="540" y="50" text-anchor="middle" class="ts">runs</text><text x="16" y="76" class="tb">sandbox</text><text x="16" y="93" class="ts">a Linux program</text><text x="16" y="109" class="ts">commands, driver model</text><text x="16" y="156" class="tb">qemu_arm</text><text x="16" y="173" class="ts">QEMU virt, 32-bit Arm</text><text x="16" y="189" class="ts">boot flow from reset</text><text x="16" y="236" class="tb">orangepi_pc</text><text x="16" y="253" class="ts">QEMU orangepi-pc</text><text x="16" y="269" class="ts">SPL, then U-Boot</text><rect x="200" y="64" width="120" height="46" rx="4" class="mem"/><text x="260" y="85" text-anchor="middle" class="t">u-boot.dtb</text><text x="260" y="101" text-anchor="middle" class="ts">test devices</text><rect x="480" y="64" width="120" height="46" rx="4" class="ub"/><text x="540" y="85" text-anchor="middle" class="t">U-Boot</text><text x="540" y="101" text-anchor="middle" class="ts">Linux process</text><path d="M320,87 L478,87" class="ln" marker-end="url(#ah-lab)"/><rect x="200" y="144" width="120" height="46" rx="4" class="mem"/><text x="260" y="165" text-anchor="middle" class="t">flash</text><text x="260" y="181" text-anchor="middle" class="ts">u-boot.bin at 0</text><rect x="480" y="144" width="120" height="46" rx="4" class="ub"/><text x="540" y="165" text-anchor="middle" class="t">U-Boot</text><text x="540" y="181" text-anchor="middle" class="ts">flash, then RAM</text><path d="M320,167 L478,167" class="ln" marker-end="url(#ah-lab)"/><rect x="630" y="144" width="120" height="46" rx="4" class="note"/><text x="690" y="165" text-anchor="middle" class="t">GDB</text><text x="690" y="181" text-anchor="middle" class="ts">TCP port 1234</text><path d="M630,167 L602,167" class="ln dash" marker-end="url(#ah-lab)"/><rect x="200" y="224" width="120" height="46" rx="4" class="mem"/><text x="260" y="245" text-anchor="middle" class="t">SD card</text><text x="260" y="261" text-anchor="middle" class="ts">sd.img</text><rect x="340" y="224" width="120" height="46" rx="4" class="ub"/><text x="400" y="245" text-anchor="middle" class="t">SPL</text><text x="400" y="261" text-anchor="middle" class="ts">in SRAM</text><rect x="480" y="224" width="120" height="46" rx="4" class="ub"/><text x="540" y="245" text-anchor="middle" class="t">U-Boot</text><text x="540" y="261" text-anchor="middle" class="ts">in DRAM</text><path d="M320,247 L338,247" class="ln" marker-end="url(#ah-lab)"/><path d="M460,247 L478,247" class="ln" marker-end="url(#ah-lab)"/></svg><figcaption><span class="fig-num">Figure 1.2-1.</span> The three lab targets.</figcaption></figure>

- **sandbox** is U-Boot compiled for your PC's x86 CPU, running like any other Linux program, with
  no QEMU. U-Boot's tests run on it, so it is the quickest place to try commands, the
  environment and the driver model.
- **qemu_arm** is U-Boot for QEMU's `virt` machine. `virt` is a virtual 32-bit Arm board that QEMU
  defines itself, unlike any real board, with an Armv7 CPU. U-Boot runs from flash at the reset
  vector, the simple case at the end of Section 1.1. Chapter 3 uses this target to follow the boot
  flow.
- **orangepi_pc** runs on QEMU's `orangepi-pc` machine, which emulates the real Orange Pi PC board.
  It is the one target that boots through SPL from an SD card, as in Section 1.1, and Chapter 8
  uses it.

The book uses U-Boot v2026.10, GCC (the GNU Compiler Collection) 15.2 for both the host and Arm,
QEMU 10.2.1 and GDB 17.1, on Ubuntu 26.04. The dates in your logs will differ from the ones in the
book, and with other versions some addresses will differ too.

## Getting the source and the tools

Download the U-Boot source and switch to v2026.10, the release this book uses:

```sh
git clone https://git.u-boot-project.org/u-boot/u-boot.git
cd u-boot
git checkout v2026.10
```

Next, install the packages needed to build U-Boot. The list comes from
[`doc/build/gcc.rst`](uboot:doc/build/gcc.rst#L26-L34). Sandbox turns on far more features than
any board, and it needs most of these packages, so install the whole list:

```sh
sudo apt-get install bc bison build-essential coccinelle \
  device-tree-compiler dfu-util efitools flex gdisk graphviz imagemagick \
  libgnutls28-dev libguestfs-tools libncurses-dev \
  libpython3-dev libsdl2-dev libssl-dev lz4 lzma lzma-alone openssl \
  pkg-config python3 python3-asteval python3-coverage python3-filelock \
  python3-pkg-resources python3-pycryptodome python3-pyelftools \
  python3-pytest python3-pytest-xdist python3-sphinxcontrib.apidoc \
  python3-sphinx-rtd-theme python3-subunit python3-testtools \
  python3-venv swig uuid-dev
```

The one that is easy to miss is `efitools`. Without it the sandbox build stops in the directory
`lib/efi_loader`, because the [Makefile](uboot:lib/efi_loader/Makefile#L87) there runs
`cert-to-efi-sig-list`, a tool from `efitools`.

The two Arm targets need three more packages:

```sh
sudo apt install gcc-arm-linux-gnueabihf qemu-system-arm gdb-multiarch
```

- `gcc-arm-linux-gnueabihf` is the cross compiler, a compiler that runs on your x86 PC but makes
  code for an Arm CPU.
- `qemu-system-arm` is QEMU for 32-bit Arm machines. It runs both the `virt` and the `orangepi-pc`
  machines.
- `gdb-multiarch` is a GDB that can read Arm programs. The plain `gdb` only reads x86 programs.

## One tree, three builds

All three builds start from the same `u-boot/` directory. [Figure 1.2-2](#fig-builds) shows
which files each build makes and which command runs them.

<figure class="figure" id="fig-builds" data-fig="builds"><svg viewBox="0 0 770 270" role="img" aria-label="One source tree, three builds"><defs><marker id="ah-builds" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="112" width="110" height="56" rx="4" class="mem"/><text x="55" y="138" text-anchor="middle" class="t">u-boot/</text><text x="55" y="154" text-anchor="middle" class="ts">v2026.10</text><text x="240" y="18" text-anchor="middle" class="ts">configure</text><text x="450" y="18" text-anchor="middle" class="ts">build</text><text x="674" y="18" text-anchor="middle" class="ts">run</text><path d="M110,140 L130,140" class="ln"/><path d="M130,65 L130,225" class="ln"/><path d="M130,65 L148,65" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="40" width="180" height="50" rx="4" class="mem"/><text x="240" y="70" text-anchor="middle" class="ts">sandbox_defconfig</text><path d="M330,65 L348,65" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="40" width="200" height="50" rx="4" class="ub"/><text x="450" y="63" text-anchor="middle" class="t">build-sandbox/</text><text x="450" y="79" text-anchor="middle" class="ts">u-boot, u-boot.dtb</text><path d="M550,65 L578,65" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="40" width="188" height="50" rx="4" class="note"/><text x="674" y="63" text-anchor="middle" class="t">./u-boot -D</text><text x="674" y="79" text-anchor="middle" class="ts">a Linux program</text><path d="M130,145 L148,145" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="120" width="180" height="50" rx="4" class="mem"/><text x="240" y="150" text-anchor="middle" class="ts">qemu_arm_defconfig</text><path d="M330,145 L348,145" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="120" width="200" height="50" rx="4" class="ub"/><text x="450" y="143" text-anchor="middle" class="t">build-qemu_arm/</text><text x="450" y="159" text-anchor="middle" class="ts">u-boot.bin, u-boot</text><path d="M550,145 L578,145" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="120" width="188" height="50" rx="4" class="note"/><text x="674" y="143" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="159" text-anchor="middle" class="ts">-bios u-boot.bin</text><path d="M130,225 L148,225" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="200" width="180" height="50" rx="4" class="mem"/><text x="240" y="230" text-anchor="middle" class="ts">orangepi_pc_defconfig</text><path d="M330,225 L348,225" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="200" width="200" height="50" rx="4" class="ub"/><text x="450" y="223" text-anchor="middle" class="t">build-orangepi_pc/</text><text x="450" y="239" text-anchor="middle" class="ts">u-boot-sunxi-with-spl.bin</text><path d="M550,225 L578,225" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="200" width="188" height="50" rx="4" class="note"/><text x="674" y="223" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="239" text-anchor="middle" class="ts">from sd.img</text></svg><figcaption><span class="fig-num">Figure 1.2-2.</span> One source tree, three builds.</figcaption></figure>

Each build takes two `make` commands. For sandbox:

```sh
make O=build-sandbox sandbox_defconfig   # step 1: write build-sandbox/.config
make O=build-sandbox -j$(nproc)          # step 2: build from build-sandbox/.config
```

The first command picks the board. It reads the board's ready-made configuration,
`configs/sandbox_defconfig`, and writes the full list of settings to a file called `.config`. The
second command compiles U-Boot with those settings. `-j$(nproc)` lets `make` run on every CPU core
of the PC at once.

`O=build-sandbox` (O for output) tells `make` to put every file it creates, `.config` included,
into the directory `u-boot/build-sandbox/`. Without it the files would land among the source
files. Each target gets its own directory, `build-sandbox/`, `build-qemu_arm/` and
`build-orangepi_pc/`, so the three builds sit side by side and none overwrites another.

The two Arm builds add `CROSS_COMPILE=arm-linux-gnueabihf-`, so that `make` runs the cross
compiler (`arm-linux-gnueabihf-gcc` and the rest) instead of the PC's `gcc`. Chapter 2 explains
what happens inside `make`.

## Sandbox

The two `make` commands above build sandbox. They leave `build-sandbox/u-boot`, a normal Linux
program, and the file `build-sandbox/u-boot.dtb` next to it. Run sandbox:

```sh
./build-sandbox/u-boot -D
```

U-Boot learns what hardware it has from a device tree.
Sandbox loads the device tree from a file when it starts, and the `-D` option chooses that file.
[Figure 1.2-3](#fig-dt) shows how sandbox picks its device tree.

<figure class="figure" id="fig-dt" data-fig="dt"><svg viewBox="0 0 770 190" role="img" aria-label="Which device tree sandbox starts with"><defs><marker id="ah-dt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="20" width="170" height="50" rx="4" class="mem"/><text x="85" y="50" text-anchor="middle" class="ts">./build-sandbox/u-boot</text><path d="M170,45 L198,45" class="ln" marker-end="url(#ah-dt)"/><polygon points="200,45 225,20 335,20 360,45 335,70 225,70" class="mem"/><text x="280" y="50" text-anchor="middle" class="t">-d or -D?</text><path d="M360,45 L408,45" class="ln" marker-end="url(#ah-dt)"/><text x="384" y="38" text-anchor="middle" class="ts">yes</text><rect x="410" y="20" width="200" height="50" rx="4" class="ub"/><text x="510" y="43" text-anchor="middle" class="t">read the file</text><text x="510" y="59" text-anchor="middle" class="ts">-D: build-sandbox/u-boot.dtb</text><path d="M610,45 L638,45" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="20" width="128" height="50" rx="4" class="ub"/><text x="704" y="43" text-anchor="middle" class="t">116 devices</text><text x="704" y="59" text-anchor="middle" class="ts">the test devices</text><path d="M280,70 L280,145 L408,145" class="ln" marker-end="url(#ah-dt)"/><text x="290" y="110" class="ts">no</text><rect x="410" y="120" width="200" height="50" rx="4" class="ub"/><text x="510" y="143" text-anchor="middle" class="t">build an almost empty tree</text><text x="510" y="159" text-anchor="middle" class="ts">in board_fdt_blob_setup()</text><path d="M610,145 L638,145" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="120" width="128" height="50" rx="4" class="ub"/><text x="704" y="150" text-anchor="middle" class="t">30 devices</text></svg><figcaption><span class="fig-num">Figure 1.2-3.</span> Which device tree sandbox starts with.</figcaption></figure>

With `-D`, sandbox takes its own path, `./build-sandbox/u-boot`, adds `.dtb` to get
`./build-sandbox/u-boot.dtb`, and reads that file
([`start.c`](uboot:arch/sandbox/cpu/start.c#L182-L199)). `-d` takes the name of any device tree
file instead. With neither, sandbox makes an almost empty tree
([`board_fdt_blob_setup()`](uboot:arch/sandbox/cpu/cpu.c#L400-L410)). The `Core:` line in the log
below counts the devices U-Boot found: 116 with `-D`, only 30 without it. In this book sandbox
always runs with `-D` unless a note says otherwise.

```
U-Boot 2026.10 (Dec 13 2026 - 21:37:47 +0700)

Reset Status: COLD
Model: sandbox
DRAM:  256 MiB
...
ERROR: reserving fdt memory region failed (addr=fffe000 size=2000 flags=2): -17
Core:  116 devices, 62 uclasses, devicetree: board, universal payload active
...
Net:   eth0: host_lo, eth1: host_enp3s0, eth2: host_wlo1
Error: eth@10002000 No valid MAC address found.
=>
```

The `ERROR` line in the log does no harm. `u-boot.dtb` asks to reserve the last 8 KiB of the 256 MiB
of emulated RAM ([`sandbox.dtsi`](uboot:arch/sandbox/dts/sandbox.dtsi#L18-L21)), but U-Boot has
already set the top of RAM aside for itself. The request is refused with
[`-EEXIST`](uboot:lib/lmb.c#L525-L526) (-17), the number at the end of the `ERROR` line. The `Net:`
line lists your PC's network interfaces (`host_lo`, `host_enp3s0`, ...), so that line will differ
on your PC.

Type `poweroff` or press Ctrl-C to quit. The `-c` option runs one or more U-Boot commands,
separated by `;`, and then quits:

```sh
./build-sandbox/u-boot -D -c "version; bdinfo"
```

`-h` lists all the options. These three are the ones this book uses:

```
$ ./build-sandbox/u-boot -h
...
  -c, --command          <arg>   Execute U-Boot command
  -d, --fdt              <arg>   Specify U-Boot's control FDT
  -D, --default_fdt              Use the default u-boot.dtb control FDT in U-Boot directory
...
```

[`sandbox.rst`](uboot:doc/arch/sandbox/sandbox.rst#L117-L131) explains the rest.

## QEMU virt: qemu_arm

Build U-Boot for the `virt` machine and run it in QEMU:

```sh
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin
```

Two files in `build-qemu_arm/` matter:

- `u-boot.bin` is U-Boot's code, byte for byte as it will sit in flash. QEMU loads this file.
- `u-boot` is the same program, but as an ELF (Executable and Linkable Format) file. It adds symbols
  and debug information, which tell GDB the function and source line of each address.

The QEMU command comes from [`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L121-L127),
with `-m 1G` added to give the machine 1 GiB of RAM instead of QEMU's default 128 MiB.
`-nographic` connects the virtual machine's serial port to your terminal. Quit with Ctrl-A, then X.

```
U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)

DRAM:  1 GiB
using memory 0x7e686000-0x7f6c6000 for malloc()
Core:  51 devices, 14 uclasses, devicetree: board
Flash: 64 MiB
Loading Environment from Flash...*** Warning - bad CRC, using default environment
...
Net:   eth0: virtio-net#32

Hit any key to stop autoboot: 0
=>
```

Press a key during the countdown to get the prompt. [Section 1.3](/understanding-uboot/intro/first-boot/) reads this log line by line.

[Figure 1.2-4](#fig-qmap) shows where U-Boot sits in the memory of the `virt` machine, from the
moment QEMU loads it to the prompt.

<figure class="figure" id="fig-qmap" data-fig="qmap"><svg viewBox="0 0 770 400" role="img" aria-label="qemu_arm: where U-Boot runs"><defs><marker id="ah-qmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="330" y="20" width="200" height="220" rx="4" class="mem"/><text x="340" y="38" class="ts">RAM, 1 GiB</text><rect x="342" y="40" width="176" height="44" rx="4" class="ub"/><text x="430" y="60" text-anchor="middle" class="t">U-Boot</text><text x="430" y="76" text-anchor="middle" class="ts">after relocation</text><rect x="342" y="176" width="176" height="44" rx="4" class="mem"/><text x="430" y="196" text-anchor="middle" class="t">first stack</text><text x="430" y="212" text-anchor="middle" class="ts">below 0x40200000</text><text x="430" y="262" text-anchor="middle" class="ts">⋮</text><rect x="330" y="276" width="200" height="50" rx="4" class="mem"/><text x="340" y="290" class="ts">flash bank 2</text><text x="430" y="306" text-anchor="middle" class="ts">environment</text><text x="430" y="320" text-anchor="middle" class="ts">empty: bad CRC</text><rect x="330" y="330" width="200" height="62" rx="4" class="mem"/><text x="340" y="344" class="ts">flash bank 1</text><rect x="342" y="350" width="176" height="36" rx="4" class="ub"/><text x="430" y="373" text-anchor="middle" class="ts">U-Boot</text><text x="540" y="28" class="ts mono">0x7fffffff</text><text x="540" y="84" class="ts mono">0x7f6c6000</text><text x="540" y="184" class="ts mono">0x40200000</text><text x="540" y="240" class="ts mono">0x40000000</text><text x="540" y="326" class="ts mono">0x04000000</text><text x="540" y="392" class="ts mono">0x00000000</text><text x="20" y="374" class="t">QEMU:</text><text x="20" y="390" class="ts mono">-bios u-boot.bin</text><path d="M150,380 L340,380" class="ln" marker-end="url(#ah-qmap)"/><circle cx="200" cy="380" r="9" class="step"/><text x="200" y="384" text-anchor="middle" class="stept">1</text><path d="M342,356 L300,356 L300,198 L340,198" class="ln" marker-end="url(#ah-qmap)"/><circle cx="300" cy="280" r="9" class="step"/><text x="300" y="284" text-anchor="middle" class="stept">2</text><path d="M342,368 L250,368 L250,62 L340,62" class="ln" marker-end="url(#ah-qmap)"/><circle cx="250" cy="200" r="9" class="step"/><text x="250" y="204" text-anchor="middle" class="stept">3</text><text x="238" y="140" text-anchor="end" class="t">relocation</text><text x="238" y="157" text-anchor="end" class="ts">U-Boot copies itself</text><circle cx="506" cy="40" r="9" class="step"/><text x="506" y="44" text-anchor="middle" class="stept">4</text></svg><figcaption><span class="fig-num">Figure 1.2-4.</span> qemu_arm: where U-Boot runs.<ol><li>QEMU loads u-boot.bin into flash at 0, where the CPU starts.</li><li>U-Boot runs from flash, with its first stack in RAM below 0x40200000.</li><li>U-Boot copies itself near the top of RAM, to 0x7f6c6000.</li><li>U-Boot carries on from RAM to the prompt.</li></ol></figcaption></figure>

`-bios` puts `u-boot.bin` into the first flash bank, at address 0, where the CPU starts. The other
addresses U-Boot uses are in the build's `.config`:

```
$ grep -E '^CONFIG_(TEXT_BASE|CUSTOM_SYS_INIT_SP_ADDR|ENV_ADDR|ENV_IS_IN_FLASH)=' build-qemu_arm/.config
CONFIG_TEXT_BASE=0x00000000
CONFIG_CUSTOM_SYS_INIT_SP_ADDR=0x40200000
CONFIG_ENV_ADDR=0x4000000
CONFIG_ENV_IS_IN_FLASH=y
```

- `TEXT_BASE` is the address U-Boot is built to run at. The board's
  [Kconfig](uboot:board/emulation/qemu-arm/Kconfig#L3-L4) sets it to 0, the start of flash, so
  U-Boot can run where QEMU puts it.
- `CUSTOM_SYS_INIT_SP_ADDR` is the top of the first stack. U-Boot runs from flash with this stack
  in RAM, then copies itself near the top of RAM and carries on from the copy. That is the
  relocation from Section 1.1.
- `ENV_ADDR` and `ENV_IS_IN_FLASH` say the environment is kept in flash at `0x4000000`, the start
  of the second flash bank.

The second flash bank is empty until you save the environment with the `saveenv` command. At
start-up, U-Boot computes a CRC (cyclic redundancy check) over that area and compares it with the
CRC stored there. In an empty area the two do not match, so U-Boot reports `bad CRC` and uses the
default environment ([`env_import()`](uboot:env/common.c#L443-L455)).

The `bdinfo` command at the prompt shows where U-Boot copied itself to:

```
=> bdinfo
...
relocaddr   = 0x7f6c6000
reloc off   = 0x7f6c6000
...
```

`relocaddr` is the start of U-Boot's copy in RAM. `reloc off` is the distance from the old place
to the copy, `relocaddr - TEXT_BASE`. Here `TEXT_BASE` is 0, so the two numbers are equal. The GDB
part at the end of this section uses `reloc off`.

## Orange Pi PC on QEMU

On the Orange Pi PC the CPU does not run U-Boot from flash at address 0. The chip's BootROM loads
SPL from an SD card, as Section 1.1 showed. So instead of `-bios`, as for `qemu_arm`, you make a
file `sd.img` to serve as the SD card, write U-Boot into it, and attach it to the virtual machine:

```sh
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- orangepi_pc_defconfig
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
truncate -s 64M sd.img                    # an empty 64 MiB file as the SD card
dd if=build-orangepi_pc/u-boot-sunxi-with-spl.bin of=sd.img bs=1k seek=8 conv=notrunc
qemu-system-arm -M orangepi-pc -nographic -drive if=sd,format=raw,file=sd.img
```

[Figure 1.2-5](#fig-sd) shows how `u-boot-sunxi-with-spl.bin` is put together and where it lands in
`sd.img`.

<figure class="figure" id="fig-sd" data-fig="sd"><svg viewBox="0 0 770 300" role="img" aria-label="Building the Orange Pi PC SD card image"><defs><marker id="ah-sd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="230" y="14" width="150" height="36" rx="4" class="ub"/><text x="305" y="37" text-anchor="middle" class="ts">spl/sunxi-spl.bin</text><rect x="400" y="14" width="230" height="36" rx="4" class="ub"/><text x="515" y="37" text-anchor="middle" class="ts">u-boot.img</text><path d="M275.0,50 L275.0,86" class="ln" marker-end="url(#ah-sd)"/><path d="M515.0,50 L515.0,86" class="ln" marker-end="url(#ah-sd)"/><text x="386" y="72" class="ts">binman</text><text x="220" y="106" text-anchor="end" class="ts mono">u-boot-sunxi-with-spl.bin</text><rect x="230" y="88" width="90" height="32" rx="4" class="ub"/><text x="275" y="109" text-anchor="middle" class="ts">SPL</text><rect x="320" y="88" width="60" height="32" rx="4" class="note"/><text x="350" y="109" text-anchor="middle" class="ts">padding</text><rect x="380" y="88" width="250" height="32" rx="4" class="ub"/><text x="505" y="109" text-anchor="middle" class="ts">u-boot.img</text><text x="230" y="136" text-anchor="middle" class="ts mono">0</text><text x="320" y="136" text-anchor="middle" class="ts mono">24 KiB</text><text x="380" y="136" text-anchor="middle" class="ts mono">32 KiB</text><text x="630" y="136" text-anchor="middle" class="ts mono">559 KiB</text><path d="M380,142 L380,180" class="ln" marker-end="url(#ah-sd)"/><text x="390" y="166" class="ts mono">dd … bs=1k seek=8</text><text x="160" y="206" text-anchor="end" class="ts">sd.img, 64 MiB</text><rect x="170" y="188" width="60" height="32" rx="4" class="note"/><text x="200" y="209" text-anchor="middle" class="ts">empty</text><rect x="230" y="188" width="90" height="32" rx="4" class="ub"/><text x="275" y="209" text-anchor="middle" class="ts">SPL</text><rect x="320" y="188" width="60" height="32" rx="4" class="note"/><text x="350" y="209" text-anchor="middle" class="ts">padding</text><rect x="380" y="188" width="250" height="32" rx="4" class="ub"/><text x="505" y="209" text-anchor="middle" class="ts">u-boot.img</text><rect x="630" y="188" width="135" height="32" rx="4" class="note"/><text x="697.5" y="209" text-anchor="middle" class="ts">empty</text><text x="170" y="236" text-anchor="middle" class="ts mono">0</text><text x="230" y="236" text-anchor="middle" class="ts mono">8 KiB</text><text x="380" y="236" text-anchor="middle" class="ts mono">40 KiB</text><text x="765" y="236" text-anchor="end" class="ts mono">64 MiB</text><path d="M275,282 L275,224" class="ln" marker-end="url(#ah-sd)"/><text x="285" y="280" class="ts">the BootROM looks here</text></svg><figcaption><span class="fig-num">Figure 1.2-5.</span> Building the Orange Pi PC SD card image.</figcaption></figure>

The build makes SPL (`spl/sunxi-spl.bin`) and U-Boot proper (`u-boot.img`) as two separate files.
Binman, U-Boot's tool for putting images together, joins them into `u-boot-sunxi-with-spl.bin`:
SPL first, padded with `0xff` bytes to 32 KiB, then `u-boot.img`
([`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L29-L41)).

The BootROM of the Allwinner H3 looks for SPL at byte 8 KiB of the SD card, so `dd` writes the file
from there: `bs=1k seek=8` means skip the first eight 1 KiB blocks of `sd.img`. It is the same
command [`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L122) gives for a real card. QEMU
only takes an SD image whose size is a power of two, so `sd.img` is made 64 MiB. Without
`conv=notrunc`, `dd` cuts `sd.img` short where its write ends (580,688 bytes), and QEMU refuses the
file.

:::note[QEMU and the BootROM]
QEMU's `orangepi-pc` machine has no BootROM code. QEMU does the BootROM's job itself: before the
CPU starts, it copies SPL from `sd.img` into SRAM, and the CPU starts in SPL. On the real board
the BootROM in the chip makes that copy.
:::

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
Hit any key to stop autoboot: 0
=>
```

This is the log from Section 1.1. SPL prints the first four lines: it sets up
the DRAM, then loads U-Boot proper from the SD card (`Trying to boot from MMC1`, where MMC1 is
SPL's name for the SD card). Everything from the second banner on comes from U-Boot proper.

Three lines are about hardware that QEMU does not emulate:

- `Failed to set core voltage!`: SPL tries to raise the CPU core voltage through the board's
  SY8106A regulator chip. QEMU has no such chip, so SPL cannot write to it and leaves the CPU
  clock as it is ([`sunxi_board_init()`](uboot:board/sunxi/board.c#L664-L670)).
- `Unable to use mmc 0:0`: this build keeps the environment in a file on a FAT (File Allocation
  Table) partition of the SD card. `sd.img` holds only U-Boot and has no partitions, so U-Boot uses
  the default environment.
- `HDMI PHY init timeout`: QEMU does not emulate the HDMI block, so U-Boot waits for it and gets
  no reply.

The build's `.config` shows the first two settings, and the address U-Boot proper is built to run
at:

```
$ grep -E '^CONFIG_(TEXT_BASE|ENV_IS_IN_FAT|SY8106A_POWER)=' build-orangepi_pc/.config
CONFIG_TEXT_BASE=0x4a000000
CONFIG_ENV_IS_IN_FAT=y
CONFIG_SY8106A_POWER=y
```

`bdinfo` at the Orange Pi PC prompt shows `relocaddr = 0x7df88000` and `reloc off = 0x33f88000`.
This time U-Boot proper does not start at 0 but at `TEXT_BASE`, `0x4a000000`, where SPL loads it
into DRAM. So `reloc off` is `0x7df88000 - 0x4a000000 = 0x33f88000`, different from `relocaddr`.
On most boards the two numbers differ like this.

## Attaching GDB

GDB can stop U-Boot in a function, the way it stops a Linux program. With QEMU this takes two
terminals.

In the first terminal, start `qemu_arm` with two more options. `-s` opens a GDB server on TCP port
1234, and `-S` holds the CPU before its first instruction to wait for GDB:

```sh
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin -s -S
```

In the second terminal, start GDB with the ELF file, so that it knows the function name at each
address, and connect to QEMU. Lines starting with `$` and `(gdb)` are what you type:

```
$ gdb-multiarch build-qemu_arm/u-boot
...
(gdb) target remote :1234
...
0x00000000 in pgprot_set_attrs (...
```

The CPU is stopped at address 0, where U-Boot starts. The function name on the last line is
wrong, and the note below explains why.

Set a breakpoint on `board_init_f()`, the function that starts setting up the board (Section 3.5
covers it), and let the CPU run:

```
(gdb) break board_init_f
Breakpoint 1 at 0x2ab2c: file ../common/board_f.c, line 1078.
(gdb) continue

Breakpoint 1, board_init_f (boot_flags=0) at ../common/board_f.c:1078
1078		gd->flags &= ~GD_FLG_HAVE_CONSOLE;
```

U-Boot stops at line 1078 of `common/board_f.c`. The `bt` (backtrace) command shows which function
called it:

```
(gdb) bt
#0  board_init_f (boot_flags=0) at ../common/board_f.c:1078
#1  0x00001d2c in _main () at ../arch/arm/lib/crt0.S:125
```

`board_init_f()` was called from `_main`, at line 125 of
[`crt0.S`](uboot:arch/arm/lib/crt0.S#L124-L125), the assembly code that runs before it. Type
`continue` again and U-Boot runs on to the prompt in the QEMU terminal.

:::note[A wrong name at address 0]
When it connects, GDB prints a few warnings and says the CPU is in `pgprot_set_attrs`. The code at
address 0 is `_start`. `pgprot_set_attrs` is a function the linker dropped because nothing uses
it, but the debug information in the ELF file still places it at address 0. The warnings do no
harm.
:::

Not every function stops like this. Start QEMU and GDB again as above, and this time set the
breakpoint on `board_init_r()`, a function that runs after U-Boot has copied itself to RAM:

```
(gdb) break board_init_r
Breakpoint 1 at 0x2b150: file ../common/board_r.c, line 100.
(gdb) continue
```

GDB does not stop, and U-Boot runs on to the prompt in the QEMU terminal. The address `0x2b150`
comes from the ELF file and is where `board_init_r()` sits in flash. By the time the function runs,
U-Boot has moved to its copy in RAM, `reloc off` bytes higher (`0x7f6c6000`, the number `bdinfo`
printed above). The CPU never reaches `0x2b150`, so the breakpoint never hits.
[Section 1.5](/understanding-uboot/intro/debug-toolkit/#gdb-after-relocation) shows how to tell GDB the
new addresses.

:::tip[Key points]
- One source tree gives all three builds, each in its own directory through `O=build-<name>`.
- Sandbox runs U-Boot as a Linux program. Start it with `-D` so that it reads `u-boot.dtb`.
- `qemu_arm` starts from flash at address 0 and copies itself near the top of RAM. `bdinfo` shows
  where.
- `orangepi_pc` boots from `sd.img` through SPL. U-Boot is written into `sd.img` from byte 8 KiB,
  where the BootROM looks for SPL.
- GDB attaches to QEMU with `-s -S`. The function addresses GDB knows are right only until
  relocation.
:::
