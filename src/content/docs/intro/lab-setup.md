---
draft: true
title: "Setting up the lab: sandbox and QEMU"
description: Build U-Boot for sandbox, QEMU virt arm64 and QEMU Orange Pi PC, run them, and attach GDB.
post: "1.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

This post sets up the lab that the rest of the handbook uses: how to build U-Boot for three targets,
run each one on a Linux PC, and attach GDB (the GNU debugger) to it. It needs a Debian or Ubuntu
machine and [post 1.1](/understanding-uboot/intro/what-is-uboot/) for the boot stages.

## Three targets

The lab runs U-Boot in three ways, all on your own PC. [Figure 1.2-1](#fig-lab) shows them side by side.

<figure class="figure" id="fig-lab" data-fig="lab"><svg viewBox="0 0 770 300" role="img" aria-label="The three lab targets"><defs><marker id="ah-lab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="292" rx="4" class="note"/><text x="12" y="20" class="ts">your Linux PC (the host)</text><text x="260" y="50" text-anchor="middle" class="ts">starts from</text><text x="540" y="50" text-anchor="middle" class="ts">runs</text><text x="16" y="76" class="tb">sandbox</text><text x="16" y="93" class="ts">a Linux program</text><text x="16" y="109" class="ts">driver model, commands</text><text x="16" y="156" class="tb">qemu_arm64</text><text x="16" y="173" class="ts">QEMU virt, Cortex-A57</text><text x="16" y="189" class="ts">boot flow from reset</text><text x="16" y="236" class="tb">orangepi_pc</text><text x="16" y="253" class="ts">QEMU orangepi-pc, H3</text><text x="16" y="269" class="ts">SPL and DRAM setup</text><rect x="200" y="64" width="120" height="46" rx="4" class="mem"/><text x="260" y="85" text-anchor="middle" class="t">u-boot.dtb</text><text x="260" y="101" text-anchor="middle" class="ts">test devices</text><rect x="480" y="64" width="120" height="46" rx="4" class="ub"/><text x="540" y="85" text-anchor="middle" class="t">U-Boot</text><text x="540" y="101" text-anchor="middle" class="ts">Linux process</text><path d="M320,87 L478,87" class="ln" marker-end="url(#ah-lab)"/><rect x="200" y="144" width="120" height="46" rx="4" class="mem"/><text x="260" y="165" text-anchor="middle" class="t">flash</text><text x="260" y="181" text-anchor="middle" class="ts">u-boot.bin at 0</text><rect x="480" y="144" width="120" height="46" rx="4" class="ub"/><text x="540" y="165" text-anchor="middle" class="t">U-Boot</text><text x="540" y="181" text-anchor="middle" class="ts">flash, then RAM</text><path d="M320,167 L478,167" class="ln" marker-end="url(#ah-lab)"/><rect x="630" y="144" width="120" height="46" rx="4" class="note"/><text x="690" y="165" text-anchor="middle" class="t">GDB</text><text x="690" y="181" text-anchor="middle" class="ts">TCP port 1234</text><path d="M630,167 L602,167" class="ln dash" marker-end="url(#ah-lab)"/><rect x="200" y="224" width="120" height="46" rx="4" class="mem"/><text x="260" y="245" text-anchor="middle" class="t">SD card</text><text x="260" y="261" text-anchor="middle" class="ts">sd.img</text><rect x="340" y="224" width="120" height="46" rx="4" class="ub"/><text x="400" y="245" text-anchor="middle" class="t">SPL</text><text x="400" y="261" text-anchor="middle" class="ts">in SRAM</text><rect x="480" y="224" width="120" height="46" rx="4" class="ub"/><text x="540" y="245" text-anchor="middle" class="t">U-Boot</text><text x="540" y="261" text-anchor="middle" class="ts">in DRAM</text><path d="M320,247 L338,247" class="ln" marker-end="url(#ah-lab)"/><path d="M460,247 L478,247" class="ln" marker-end="url(#ah-lab)"/></svg><figcaption><span class="fig-num">Figure 1.2-1.</span> The three lab targets. Each U-Boot prints to your terminal. GDB attaches to qemu_arm64.</figcaption></figure>

**Sandbox** is U-Boot built as an ordinary Linux program. It needs no emulator, and U-Boot's own
test suite runs against it, so it is the place to try the driver model, commands and the
environment. **`qemu_arm64`** is a real 64-bit Arm U-Boot on QEMU's `virt` machine. It starts at
the reset vector like a board, so the boot-flow posts use it, and GDB attaches to it.
**`orangepi_pc`** runs on QEMU's model of the Orange Pi PC, the only target here that boots through
SPL, so Part 8 uses it.

The versions in this post: U-Boot v2026.10, GCC (the GNU Compiler Collection) 15.2 for the host,
`aarch64-linux-gnu` and `arm-linux-gnueabihf`, QEMU 10.2.1 and GDB 17.1, on Ubuntu. Other recent
versions should behave the same, but the addresses below come from this setup.

## Source and host packages

Clone the official repository and check out the release tag:

```sh
git clone https://git.u-boot-project.org/u-boot/u-boot.git
cd u-boot
git checkout v2026.10
```

The host packages a build needs are listed in the tree, in
[`doc/build/gcc.rst`](uboot:doc/build/gcc.rst#L24-L34). Install the whole list: sandbox enables far
more features than any board and needs most of them. One that is easy to miss is `efitools`.
Without it the sandbox build fails in `lib/efi_loader`, which
[runs `cert-to-efi-sig-list`](uboot:lib/efi_loader/Makefile#L87) from that package. On top of the
list, install the two cross compilers, QEMU and a GDB that knows Arm:

```sh
sudo apt install gcc-aarch64-linux-gnu gcc-arm-linux-gnueabihf qemu-system-arm gdb-multiarch
```

The `qemu-system-arm` package ships both `qemu-system-arm` and `qemu-system-aarch64`.

## One tree, three builds

Every build in the lab starts from the same `u-boot/` directory. [Figure 1.2-2](#fig-builds) shows the
three builds and what runs each result.

<figure class="figure" id="fig-builds" data-fig="builds"><svg viewBox="0 0 770 270" role="img" aria-label="One source tree, three build directories"><defs><marker id="ah-builds" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="112" width="110" height="56" rx="4" class="mem"/><text x="55" y="138" text-anchor="middle" class="t">u-boot/</text><text x="55" y="154" text-anchor="middle" class="ts">v2026.10</text><text x="240" y="18" text-anchor="middle" class="ts">configure</text><text x="450" y="18" text-anchor="middle" class="ts">build</text><text x="674" y="18" text-anchor="middle" class="ts">run</text><path d="M110,140 L130,140" class="ln"/><path d="M130,65 L130,225" class="ln"/><path d="M130,65 L148,65" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="40" width="180" height="50" rx="4" class="mem"/><text x="240" y="70" text-anchor="middle" class="ts">sandbox_defconfig</text><path d="M330,65 L348,65" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="40" width="200" height="50" rx="4" class="ub"/><text x="450" y="63" text-anchor="middle" class="t">build-sandbox/</text><text x="450" y="79" text-anchor="middle" class="ts">u-boot, u-boot.dtb</text><path d="M550,65 L578,65" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="40" width="188" height="50" rx="4" class="note"/><text x="674" y="63" text-anchor="middle" class="t">./u-boot -D</text><text x="674" y="79" text-anchor="middle" class="ts">a Linux program</text><path d="M130,145 L148,145" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="120" width="180" height="50" rx="4" class="mem"/><text x="240" y="150" text-anchor="middle" class="ts">qemu_arm64_defconfig</text><path d="M330,145 L348,145" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="120" width="200" height="50" rx="4" class="ub"/><text x="450" y="143" text-anchor="middle" class="t">build-qemu_arm64/</text><text x="450" y="159" text-anchor="middle" class="ts">u-boot.bin, u-boot</text><path d="M550,145 L578,145" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="120" width="188" height="50" rx="4" class="note"/><text x="674" y="143" text-anchor="middle" class="t">qemu-system-aarch64</text><text x="674" y="159" text-anchor="middle" class="ts">-bios u-boot.bin</text><path d="M130,225 L148,225" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="200" width="180" height="50" rx="4" class="mem"/><text x="240" y="230" text-anchor="middle" class="ts">orangepi_pc_defconfig</text><path d="M330,225 L348,225" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="200" width="200" height="50" rx="4" class="ub"/><text x="450" y="223" text-anchor="middle" class="t">build-orangepi_pc/</text><text x="450" y="239" text-anchor="middle" class="ts">u-boot-sunxi-with-spl.bin</text><path d="M550,225 L578,225" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="200" width="188" height="50" rx="4" class="note"/><text x="674" y="223" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="239" text-anchor="middle" class="ts">from sd.img</text></svg><figcaption><span class="fig-num">Figure 1.2-2.</span> One source tree, three build directories. Each directory holds its own .config and build output, so the three builds never mix.</figcaption></figure>

A build has two steps. `make <board>_defconfig` writes the configuration for one board into
`.config`, and `make` then builds it. With `O=build-<name>` both steps put their output in that
directory instead of the source tree, so the three configurations never step on each other and
the source stays clean. The two Arm targets also need `CROSS_COMPILE`, the prefix of the cross
compiler. Part 2 covers the build system.

## Sandbox

```sh
make O=build-sandbox sandbox_defconfig
make O=build-sandbox -j$(nproc)
./build-sandbox/u-boot -D
```

The build produces `build-sandbox/u-boot`, a normal Linux executable, and `u-boot.dtb` next to it.
The `-D` matters, and [Figure 1.2-3](#fig-dt) shows why.

<figure class="figure" id="fig-dt" data-fig="dt"><svg viewBox="0 0 770 190" role="img" aria-label="Which device tree sandbox starts with"><defs><marker id="ah-dt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="20" width="170" height="50" rx="4" class="mem"/><text x="85" y="50" text-anchor="middle" class="ts">./build-sandbox/u-boot</text><path d="M170,45 L198,45" class="ln" marker-end="url(#ah-dt)"/><polygon points="200,45 225,20 335,20 360,45 335,70 225,70" class="mem"/><text x="280" y="50" text-anchor="middle" class="t">-d or -D?</text><path d="M360,45 L408,45" class="ln" marker-end="url(#ah-dt)"/><text x="384" y="38" text-anchor="middle" class="ts">Yes</text><rect x="410" y="20" width="200" height="50" rx="4" class="ub"/><text x="510" y="43" text-anchor="middle" class="t">read the file</text><text x="510" y="59" text-anchor="middle" class="ts">-D: build-sandbox/u-boot.dtb</text><path d="M610,45 L638,45" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="20" width="128" height="50" rx="4" class="ub"/><text x="704" y="43" text-anchor="middle" class="t">116 devices</text><text x="704" y="59" text-anchor="middle" class="ts">the test devices</text><path d="M280,70 L280,145 L408,145" class="ln" marker-end="url(#ah-dt)"/><text x="290" y="110" class="ts">No</text><rect x="410" y="120" width="200" height="50" rx="4" class="ub"/><text x="510" y="143" text-anchor="middle" class="t">make a nearly empty tree</text><text x="510" y="159" text-anchor="middle" class="ts">only a /binman node</text><path d="M610,145 L638,145" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="120" width="128" height="50" rx="4" class="ub"/><text x="704" y="150" text-anchor="middle" class="t">30 devices</text></svg><figcaption><span class="fig-num">Figure 1.2-3.</span> Which device tree sandbox starts with. From arch/sandbox/cpu/start.c and board_fdt_blob_setup() in arch/sandbox/cpu/cpu.c. Device counts from the lab run with u-boot.dtb.</figcaption></figure>

U-Boot learns what hardware it has from a device tree, and sandbox reads it from a file. `-D`
[builds the name](uboot:arch/sandbox/cpu/start.c#L182-L199) from the program's path plus `.dtb`,
and `-d FILE` names a file. With neither,
[`board_fdt_blob_setup()`](uboot:arch/sandbox/cpu/cpu.c#L388-L410) makes a nearly empty tree and you
get a much smaller U-Boot. Use `-D` unless a post says otherwise.

```
U-Boot 2026.10 (Dec 06 2026 - 16:52:45 +0700)

Reset Status: COLD
Model: sandbox
DRAM:  256 MiB
...
ERROR: reserving fdt memory region failed (addr=fffe000 size=2000 flags=2): -17
Core:  116 devices, 62 uclasses, devicetree: board, universal payload active
...
Net:   eth0: host_lo, eth1: host_enp3s0, eth2: host_wlo1
=>
```

The warnings and the `ERROR` come from the test device tree, not from your setup: it reserves a
region at the top of the emulated RAM that U-Boot has already taken, so the second reservation fails
with `-EEXIST` (-17).

Type `poweroff` or press Ctrl-C to quit. `-c` runs a list of commands and exits, which is how the
outputs in later posts were captured:

```sh
./build-sandbox/u-boot -D -c "version; bdinfo"
```

`-h` lists the other options, and
[`doc/arch/sandbox/sandbox.rst`](uboot:doc/arch/sandbox/sandbox.rst#L95) explains them.

## QEMU arm64

```sh
make O=build-qemu_arm64 CROSS_COMPILE=aarch64-linux-gnu- qemu_arm64_defconfig
make O=build-qemu_arm64 CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc)
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin
```

The build gives `u-boot.bin`, the raw image QEMU loads, and `u-boot`, the ELF (Executable and
Linkable Format) file with symbols, which GDB reads. The QEMU command is the one in
[`doc/board/emulation/qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L129-L135) with more
RAM. `-cpu cortex-a57` is required: without a 64-bit CPU the machine starts in 32-bit mode. `-m 1G`
replaces QEMU's default of 128 MiB. Quit with Ctrl-A X.

```
U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)

DRAM:  1 GiB
using memory 0x7e44f000-0x7f48f000 for malloc()
Core:  51 devices, 14 uclasses, devicetree: board
Flash: 64 MiB
Loading Environment from Flash...*** Warning - bad CRC, using default environment
...
Net:   eth0: virtio-net#32
Hit any key to stop autoboot:  0
=>
```

Press a key during the countdown to get the prompt. [Post 1.3](/understanding-uboot/intro/first-boot/)
reads this log line by line.

### Where U-Boot runs

[Figure 1.2-4](#fig-qmap) follows U-Boot through the memory of this machine, from the moment QEMU loads it.

<figure class="figure" id="fig-qmap" data-fig="qmap"><svg viewBox="0 0 770 400" role="img" aria-label="qemu_arm64: where U-Boot runs"><defs><marker id="ah-qmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="330" y="20" width="200" height="220" rx="4" class="mem"/><text x="340" y="38" class="ts">RAM (-m 1G)</text><rect x="342" y="40" width="176" height="44" rx="4" class="ub"/><text x="430" y="60" text-anchor="middle" class="t">U-Boot</text><text x="430" y="76" text-anchor="middle" class="ts">after relocation</text><rect x="342" y="176" width="176" height="44" rx="4" class="mem"/><text x="430" y="196" text-anchor="middle" class="t">early stack, gd</text><text x="430" y="212" text-anchor="middle" class="ts">below 0x40200000</text><text x="430" y="262" text-anchor="middle" class="ts">⋮</text><rect x="330" y="276" width="200" height="50" rx="4" class="mem"/><text x="340" y="290" class="ts">flash bank 2</text><text x="430" y="306" text-anchor="middle" class="ts">environment</text><text x="430" y="320" text-anchor="middle" class="ts">empty: bad CRC</text><rect x="330" y="330" width="200" height="62" rx="4" class="mem"/><text x="340" y="344" class="ts">flash bank 1</text><rect x="342" y="350" width="176" height="36" rx="4" class="ub"/><text x="430" y="373" text-anchor="middle" class="ts">U-Boot</text><text x="540" y="28" class="ts mono">0x7fffffff</text><text x="540" y="84" class="ts mono">0x7f48f000</text><text x="540" y="184" class="ts mono">0x40200000</text><text x="540" y="240" class="ts mono">0x40000000</text><text x="540" y="326" class="ts mono">0x04000000</text><text x="540" y="392" class="ts mono">0x00000000</text><text x="20" y="374" class="t">QEMU:</text><text x="20" y="390" class="ts mono">-bios u-boot.bin</text><path d="M150,380 L340,380" class="ln" marker-end="url(#ah-qmap)"/><circle cx="200" cy="380" r="9" class="step"/><text x="200" y="384" text-anchor="middle" class="stept">1</text><path d="M342,356 L300,356 L300,198 L340,198" class="ln" marker-end="url(#ah-qmap)"/><circle cx="300" cy="280" r="9" class="step"/><text x="300" y="284" text-anchor="middle" class="stept">2</text><path d="M342,368 L250,368 L250,62 L340,62" class="ln" marker-end="url(#ah-qmap)"/><circle cx="250" cy="200" r="9" class="step"/><text x="250" y="204" text-anchor="middle" class="stept">3</text><text x="238" y="140" text-anchor="end" class="t">relocate_code</text><text x="238" y="157" text-anchor="end" class="ts">copies U-Boot</text><circle cx="506" cy="40" r="9" class="step"/><text x="506" y="44" text-anchor="middle" class="stept">4</text></svg><figcaption><span class="fig-num">Figure 1.2-4.</span> qemu_arm64: where U-Boot runs. Addresses from QEMU's memory map, bdinfo and GDB in the lab. Not to scale.<ol><li>QEMU loads u-boot.bin into flash at 0, where the CPU starts.</li><li>U-Boot runs from flash. Its first stack and gd are in RAM, below 0x40200000.</li><li>relocate_code copies U-Boot to the top of RAM, 0x7f48f000.</li><li>U-Boot continues from RAM to the prompt.</li></ol></figcaption></figure>

`-bios` puts `u-boot.bin` into flash at address 0, where the CPU starts. U-Boot is also linked to
run there: the board sets [`TEXT_BASE` to 0](uboot:board/emulation/qemu-arm/Kconfig#L3-L4). The C
function `board_init_f()` runs from flash with a small stack in RAM, and works out where everything
will go. Then `relocate_code` copies U-Boot near the top of RAM and U-Boot continues there. Post
3.5 covers this step. The environment is kept in the second flash bank at `0x4000000`
(`CONFIG_ENV_ADDR`), which is empty until you `saveenv`, hence the "bad CRC" (cyclic redundancy
check) warning.

`bdinfo` at the prompt shows where U-Boot went:

```
=> bdinfo
...
relocaddr   = 0x000000007f48f000
reloc off   = 0x000000007f48f000
...
```

`relocaddr` is where the copy starts and `reloc off` is how far it moved. They are equal here only
because the link address is 0. Remember `reloc off`: GDB needs it.

## Orange Pi PC on QEMU

The Orange Pi PC is a 32-bit board with an Allwinner H3. Its U-Boot cannot start from flash at
address 0 like `qemu_arm64`: it boots from an SD card through SPL, as in post 1.1.

```sh
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- orangepi_pc_defconfig
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
truncate -s 64M sd.img
dd if=build-orangepi_pc/u-boot-sunxi-with-spl.bin of=sd.img bs=1k seek=8 conv=notrunc
qemu-system-arm -M orangepi-pc -nographic -drive if=sd,format=raw,file=sd.img
```

[Figure 1.2-5](#fig-sd) shows what goes into the SD card image.

<figure class="figure" id="fig-sd" data-fig="sd"><svg viewBox="0 0 770 300" role="img" aria-label="Building and writing the Orange Pi PC SD image"><defs><marker id="ah-sd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="230" y="14" width="150" height="36" rx="4" class="ub"/><text x="305" y="37" text-anchor="middle" class="ts">spl/sunxi-spl.bin</text><rect x="400" y="14" width="230" height="36" rx="4" class="ub"/><text x="515" y="37" text-anchor="middle" class="ts">u-boot.img</text><path d="M275.0,50 L275.0,86" class="ln" marker-end="url(#ah-sd)"/><path d="M515.0,50 L515.0,86" class="ln" marker-end="url(#ah-sd)"/><text x="386" y="72" class="ts">binman</text><text x="220" y="106" text-anchor="end" class="ts mono">u-boot-sunxi-with-spl.bin</text><rect x="230" y="88" width="90" height="32" rx="4" class="ub"/><text x="275" y="109" text-anchor="middle" class="ts">SPL</text><rect x="320" y="88" width="60" height="32" rx="4" class="note"/><text x="350" y="109" text-anchor="middle" class="ts">padding</text><rect x="380" y="88" width="250" height="32" rx="4" class="ub"/><text x="505" y="109" text-anchor="middle" class="ts">u-boot.img</text><text x="230" y="136" text-anchor="middle" class="ts mono">0</text><text x="320" y="136" text-anchor="middle" class="ts mono">24 KiB</text><text x="380" y="136" text-anchor="middle" class="ts mono">32 KiB</text><text x="630" y="136" text-anchor="middle" class="ts mono">559 KiB</text><path d="M380,142 L380,180" class="ln" marker-end="url(#ah-sd)"/><text x="390" y="166" class="ts mono">dd … bs=1k seek=8</text><text x="160" y="206" text-anchor="end" class="ts">sd.img, 64 MiB</text><rect x="170" y="188" width="60" height="32" rx="4" class="note"/><text x="200" y="209" text-anchor="middle" class="ts">empty</text><rect x="230" y="188" width="90" height="32" rx="4" class="ub"/><text x="275" y="209" text-anchor="middle" class="ts">SPL</text><rect x="320" y="188" width="60" height="32" rx="4" class="note"/><text x="350" y="209" text-anchor="middle" class="ts">padding</text><rect x="380" y="188" width="250" height="32" rx="4" class="ub"/><text x="505" y="209" text-anchor="middle" class="ts">u-boot.img</text><rect x="630" y="188" width="135" height="32" rx="4" class="note"/><text x="697.5" y="209" text-anchor="middle" class="ts">empty</text><text x="170" y="236" text-anchor="middle" class="ts mono">0</text><text x="230" y="236" text-anchor="middle" class="ts mono">8 KiB</text><text x="380" y="236" text-anchor="middle" class="ts mono">40 KiB</text><text x="765" y="236" text-anchor="end" class="ts mono">64 MiB</text><path d="M275,282 L275,224" class="ln" marker-end="url(#ah-sd)"/><text x="285" y="280" class="ts">the BootROM looks here</text></svg><figcaption><span class="fig-num">Figure 1.2-5.</span> Building and writing the Orange Pi PC SD image. Binman pads SPL to 32 KiB (sunxi-u-boot.dtsi), so u-boot.img lands at 40 KiB of the card. Sizes from the v2026.10 build. Not to scale.</figcaption></figure>

Binman, U-Boot's tool for putting images together, builds `u-boot-sunxi-with-spl.bin` as
[`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L30-L41) describes: SPL padded to 32 KiB,
then U-Boot proper as `u-boot.img`. The H3's BootROM looks for SPL 8 KiB into the card, so `dd`
writes the file there, as [`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L122) describes for
a real card. QEMU wants a power-of-two image size, hence 64 MiB, and `conv=notrunc` keeps that size.

:::note[QEMU and the real BootROM]
QEMU's `orangepi-pc` machine has no BootROM code. It does the BootROM's job itself: before the
CPU starts, it copies SPL from the SD image into SRAM, and the CPU starts in SPL. On the real
board, the BootROM in the chip does that copy.
:::

```
U-Boot SPL 2026.10 (Dec 06 2026 - 17:03:27 +0700)
DRAM: 1024 MiB
Failed to set core voltage! Can't set CPU frequency
Trying to boot from MMC1


U-Boot 2026.10 (Dec 06 2026 - 17:03:27 +0700) Allwinner Technology

CPU:   Allwinner H3 (SUN8I 0000)
Model: Xunlong Orange Pi PC
DRAM:  1 GiB
Core:  72 devices, 21 uclasses, devicetree: separate
WDT:   Not starting watchdog@1c20ca0
MMC:   mmc@1c0f000: 0
Loading Environment from FAT...Unable to use mmc 0:0...
Warning: HDMI PHY init timeout!
...
Hit any key to stop autoboot:  0
=>
```

There are two banners. The first is SPL: it sets up DRAM, then loads U-Boot proper from the SD card
("MMC1" is SPL's name for the first MMC boot device). The second is U-Boot proper, the same program
as on the other targets. Quit with Ctrl-A X.

Three lines are about hardware QEMU does not model. SPL tries to raise the core voltage through the
board's SY8106A regulator ([`sunxi_board_init()`](uboot:board/sunxi/board.c#L581-L583)) and, when
that fails, [leaves the CPU clock alone](uboot:board/sunxi/board.c#L664-L670). The environment is
kept on a FAT (File Allocation Table) partition (`CONFIG_ENV_IS_IN_FAT`), and the blank image has
none. The HDMI warning comes from display hardware this machine does not emulate.

`bdinfo` shows `relocaddr = 0x7df88000` and `reloc off = 0x33f88000`. This U-Boot is linked at
`CONFIG_TEXT_BASE=0x4a000000`, and `0x7df88000 - 0x4a000000 = 0x33f88000`: on most boards the two
values differ.

:::note[Starting the ELF with -kernel]
QEMU's documentation for this machine also starts the `u-boot` ELF with `-kernel`. That skips the
BootROM and SPL, and with the default `orangepi_pc_defconfig` it prints nothing. QEMU's
documentation switches the build to an embedded device tree for it. The SD card needs no change to
the configuration, and Part 8 uses it.
:::

## GDB on QEMU

Start `qemu_arm64` with two more options: `-s` opens a GDB server on TCP port 1234, and `-S` holds
the CPU at its first instruction until GDB lets it run. In a second terminal, start GDB with the ELF:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin -s -S
gdb-multiarch build-qemu_arm64/u-boot        # in another terminal
```

The session below stops before, during and after relocation. [Figure 1.2-6](#fig-gdb) shows its four
steps.

<figure class="figure" id="fig-gdb" data-fig="gdb"><svg viewBox="0 0 770 200" role="img" aria-label="GDB symbols before and after relocation"><defs><marker id="ah-gdb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="10" width="176" height="78" rx="8" class="ub"/><text x="90" y="35" text-anchor="middle" class="tb">board_init_f</text><text x="90" y="55" text-anchor="middle" class="ts">breakpoint 0x31180</text><text x="90" y="71" text-anchor="middle" class="ts">runs from flash</text><rect x="199" y="10" width="176" height="78" rx="8" class="ub"/><text x="287" y="35" text-anchor="middle" class="tb">relocate_code</text><text x="287" y="55" text-anchor="middle" class="ts">breakpoint 0x33b4</text><text x="287" y="71" text-anchor="middle" class="ts">x0 = 0x7f48f000</text><path d="M178,49 L197,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="396" y="10" width="176" height="78" rx="8" class="note"/><text x="484" y="35" text-anchor="middle" class="tb">reload symbols</text><text x="484" y="55" text-anchor="middle" class="ts">add-symbol-file</text><text x="484" y="71" text-anchor="middle" class="ts">-o 0x7f48f000</text><path d="M375,49 L394,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="593" y="10" width="176" height="78" rx="8" class="ub"/><text x="681" y="35" text-anchor="middle" class="tb">board_init_r</text><text x="681" y="55" text-anchor="middle" class="ts">breakpoint 0x7f4c0768</text><text x="681" y="71" text-anchor="middle" class="ts">= 0x31768 + 0x7f48f000</text><path d="M572,49 L591,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="2" y="104" width="373" height="30" rx="4" class="os"/><text x="188.5" y="124" text-anchor="middle" class="ts">symbols from the ELF match</text><rect x="396" y="104" width="176" height="30" rx="4" class="note"/><text x="484" y="124" text-anchor="middle" class="ts">moved: old symbols wrong</text><rect x="593" y="104" width="176" height="30" rx="4" class="os"/><text x="681" y="124" text-anchor="middle" class="ts">shifted symbols match</text><rect x="2" y="160" width="14" height="14" rx="3" class="ub"/><text x="22" y="171" class="ts">U-Boot stopped at a breakpoint</text><rect x="246" y="160" width="14" height="14" rx="3" class="note"/><text x="266" y="171" class="ts">typed in GDB</text></svg><figcaption><span class="fig-num">Figure 1.2-6.</span> GDB symbols before and after relocation. The session in this section, on qemu_arm64. 0x7f48f000 is reloc off.</figcaption></figure>

GDB takes its symbols from the ELF, which holds link addresses. Before relocation U-Boot runs at
those addresses, so breakpoints and names are right. After `relocate_code` the code runs
`reloc off` higher, and the symbols have to be loaded again, shifted by that amount. Lines starting
with `+` are the commands:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+break board_init_f
Breakpoint 1 at 0x31180: file ../common/board_f.c, line 1078.
+continue

Breakpoint 1, board_init_f (boot_flags=0) at ../common/board_f.c:1078
1078		gd->flags &= ~GD_FLG_HAVE_CONSOLE;
+p/x $x18
$1 = 0x401fddf0
```

On arm64, `x18` holds the pointer to global data (`gd`), the structure U-Boot keeps its state in
([`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst#L129-L145) lists the register for each
architecture). Before relocation it sits just below `0x40200000`, the first stack address set by
`CONFIG_CUSTOM_SYS_INIT_SP_ADDR` in [`qemu_arm64_defconfig`](uboot:configs/qemu_arm64_defconfig#L5).

```
+break relocate_code
Breakpoint 2 at 0x33b4: file ../arch/arm/lib/relocate_64.S, line 23.
+continue

Breakpoint 2, relocate_code () at ../arch/arm/lib/relocate_64.S:23
23		stp	x29, x30, [sp, #-32]!	/* create a stack frame */
+p/x $x0
$2 = 0x7f48f000
+p/x ((gd_t *)$x18)->relocaddr
$3 = 0x7f48f000
+p/x ((gd_t *)$x18)->reloc_off
$4 = 0x7f48f000
```

[`_main`](uboot:arch/arm/lib/crt0_64.S#L128-L132) passes the destination in `x0`, and `gd` already
holds the same values, so you can read the offset here without going to the prompt. Now drop the breakpoints and
the symbols, and load the symbols again with the offset:

```
+delete
+symbol-file
+add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
add symbol table from file "build-qemu_arm64/u-boot" with all sections offset by 0x7f48f000
+break board_init_r
Breakpoint 3 at 0x7f4c0768: file ../common/board_r.c, line 100.
+continue

Breakpoint 3, board_init_r (new_gd=0x7e44ed80, dest_addr=2135486464) at ../common/board_r.c:100
100		gd->flags |= GD_FLG_RELOC | GD_FLG_FULL_MALLOC_INIT;
+bt
#0  board_init_r (new_gd=0x7e44ed80, dest_addr=2135486464) at ../common/board_r.c:100
#1  0x000000007f492320 in _main () at ../arch/arm/lib/crt0_64.S:139
Backtrace stopped: previous frame identical to this frame (corrupt stack?)
```

`board_init_r` is now at `0x7f4c0768`, its link address `0x31768` plus `reloc off`. Use `-o`, which
shifts every section, rather than the older form `add-symbol-file u-boot 0x...`, which only says
where `.text` starts. The `delete` matters too: breakpoints set before relocation stay at the old
flash addresses.

:::note[Two things that look wrong but are not]
**Line numbers.** The stop in `board_init_r` reports `board_r.c:100`, which is inside
`initr_reloc()`, not [the function itself](uboot:common/board_r.c#L779). The default build uses
`-Os`, and the compiler has inlined and merged the first writes to `gd->flags`. For stepping through
C line by line, build with `CONFIG_CC_OPTIMIZE_FOR_DEBUG=y` and without LTO (link-time
optimization), as [`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst#L16-L20) recommends. This
handbook uses the default build unless a post says otherwise, because that is what runs on boards.

**The backtrace.** `_main` does not call `board_init_r`. It
[jumps there with `b`](uboot:arch/arm/lib/crt0_64.S#L170-L173), because there is nothing to return
to. GDB finds the return address of the last call `_main` made, to `c_runtime_cpu_setup` at line
139, shows a caller that is not one, and stops.
:::

Breakpoints and backtraces do not help much in the first instructions after reset, before there is
a stack or a console. Post 1.6 covers the rest of the toolkit: stepping through assembly, QEMU's own
logs and the debug UART (universal asynchronous receiver-transmitter, the serial port).

:::tip[Key points]
- Sandbox runs U-Boot as a Linux program. Start it with `-D` to get the full test device tree.
- `qemu_arm64` starts from flash at address 0, then copies itself near the top of RAM. `bdinfo`
  shows where (`reloc off`).
- `orangepi_pc` boots from an SD image through SPL, written 8 KiB into the card.
- In GDB, load the symbols again with `add-symbol-file … -o <reloc off>` after relocation.
:::
