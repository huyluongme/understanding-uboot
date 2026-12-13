---
draft: true
title: "Dựng môi trường lab: sandbox và QEMU"
description: Build U-Boot cho sandbox, QEMU virt arm64 và QEMU Orange Pi PC, chạy thử và gắn GDB vào.
post: "1.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

Bài này dựng lab mà cả handbook dùng: build U-Boot cho ba target, chạy từng target trên một máy
Linux, và gắn GDB (GNU debugger) vào. Bạn cần một máy Debian hoặc Ubuntu, và
[bài 1.1](/understanding-uboot/vi/intro/what-is-uboot/) để biết các stage boot.

## Ba target

Lab chạy U-Boot theo ba cách, tất cả trên máy của bạn. [Hình 1.2-1](#fig-lab) đặt chúng cạnh nhau.

<figure class="figure" id="fig-lab" data-fig="lab"><svg viewBox="0 0 770 300" role="img" aria-label="Ba target của lab"><defs><marker id="ah-lab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="292" rx="4" class="note"/><text x="12" y="20" class="ts">máy Linux của bạn (host)</text><text x="260" y="50" text-anchor="middle" class="ts">bắt đầu từ</text><text x="540" y="50" text-anchor="middle" class="ts">chạy</text><text x="16" y="76" class="tb">sandbox</text><text x="16" y="93" class="ts">một chương trình Linux</text><text x="16" y="109" class="ts">driver model, command</text><text x="16" y="156" class="tb">qemu_arm64</text><text x="16" y="173" class="ts">QEMU virt, Cortex-A57</text><text x="16" y="189" class="ts">quy trình boot từ reset</text><text x="16" y="236" class="tb">orangepi_pc</text><text x="16" y="253" class="ts">QEMU orangepi-pc, H3</text><text x="16" y="269" class="ts">SPL và khởi tạo DRAM</text><rect x="200" y="64" width="120" height="46" rx="4" class="mem"/><text x="260" y="85" text-anchor="middle" class="t">u-boot.dtb</text><text x="260" y="101" text-anchor="middle" class="ts">các device test</text><rect x="480" y="64" width="120" height="46" rx="4" class="ub"/><text x="540" y="85" text-anchor="middle" class="t">U-Boot</text><text x="540" y="101" text-anchor="middle" class="ts">process Linux</text><path d="M320,87 L478,87" class="ln" marker-end="url(#ah-lab)"/><rect x="200" y="144" width="120" height="46" rx="4" class="mem"/><text x="260" y="165" text-anchor="middle" class="t">flash</text><text x="260" y="181" text-anchor="middle" class="ts">u-boot.bin ở 0</text><rect x="480" y="144" width="120" height="46" rx="4" class="ub"/><text x="540" y="165" text-anchor="middle" class="t">U-Boot</text><text x="540" y="181" text-anchor="middle" class="ts">flash, rồi RAM</text><path d="M320,167 L478,167" class="ln" marker-end="url(#ah-lab)"/><rect x="630" y="144" width="120" height="46" rx="4" class="note"/><text x="690" y="165" text-anchor="middle" class="t">GDB</text><text x="690" y="181" text-anchor="middle" class="ts">cổng TCP 1234</text><path d="M630,167 L602,167" class="ln dash" marker-end="url(#ah-lab)"/><rect x="200" y="224" width="120" height="46" rx="4" class="mem"/><text x="260" y="245" text-anchor="middle" class="t">Thẻ SD</text><text x="260" y="261" text-anchor="middle" class="ts">sd.img</text><rect x="340" y="224" width="120" height="46" rx="4" class="ub"/><text x="400" y="245" text-anchor="middle" class="t">SPL</text><text x="400" y="261" text-anchor="middle" class="ts">trong SRAM</text><rect x="480" y="224" width="120" height="46" rx="4" class="ub"/><text x="540" y="245" text-anchor="middle" class="t">U-Boot</text><text x="540" y="261" text-anchor="middle" class="ts">trong DRAM</text><path d="M320,247 L338,247" class="ln" marker-end="url(#ah-lab)"/><path d="M460,247 L478,247" class="ln" marker-end="url(#ah-lab)"/></svg><figcaption><span class="fig-num">Hình 1.2-1.</span> Ba target của lab. Mỗi bản U-Boot in ra terminal của bạn. GDB gắn vào qemu_arm64.</figcaption></figure>

**Sandbox** là U-Boot được build thành một chương trình Linux bình thường. Nó không cần trình giả
lập, và bộ test của chính U-Boot chạy trên nó, nên đây là chỗ để thử driver model, command và
environment. **`qemu_arm64`** là một bản U-Boot Arm 64-bit thật chạy trên máy `virt` của QEMU. Nó
bắt đầu ở reset vector giống một board, nên các bài về quy trình boot dùng nó, và GDB gắn vào nó.
**`orangepi_pc`** chạy trên mô hình Orange Pi PC của QEMU, target duy nhất ở đây boot qua SPL, nên
Phần 8 dùng nó.

Phiên bản dùng trong bài: U-Boot v2026.10, GCC (GNU Compiler Collection) 15.2 cho host,
`aarch64-linux-gnu` và `arm-linux-gnueabihf`, QEMU 10.2.1 và GDB 17.1, trên Ubuntu. Các phiên bản
mới khác chắc cũng chạy giống vậy, nhưng các địa chỉ bên dưới là lấy từ setup này.

## Mã nguồn và các gói trên máy host

Clone repo chính thức rồi checkout tag của bản release:

```sh
git clone https://git.u-boot-project.org/u-boot/u-boot.git
cd u-boot
git checkout v2026.10
```

Các gói host cần để build nằm ngay trong cây mã nguồn, ở
[`doc/build/gcc.rst`](uboot:doc/build/gcc.rst#L24-L34). Cài hết danh sách đó: sandbox bật nhiều tính
năng hơn bất kỳ board nào và cần gần như tất cả. Một gói dễ bị sót là `efitools`. Thiếu nó thì build
sandbox hỏng ở `lib/efi_loader`, vì chỗ đó
[chạy `cert-to-efi-sig-list`](uboot:lib/efi_loader/Makefile#L87) thuộc gói này. Ngoài danh sách đó,
cài thêm hai cross compiler, QEMU và một bản GDB hiểu Arm:

```sh
sudo apt install gcc-aarch64-linux-gnu gcc-arm-linux-gnueabihf qemu-system-arm gdb-multiarch
```

Gói `qemu-system-arm` chứa cả `qemu-system-arm` lẫn `qemu-system-aarch64`.

## Một cây mã nguồn, ba bản build

Mọi bản build trong lab đều bắt đầu từ cùng một thư mục `u-boot/`. [Hình 1.2-2](#fig-builds) cho thấy ba
bản build và thứ gì chạy kết quả của từng bản.

<figure class="figure" id="fig-builds" data-fig="builds"><svg viewBox="0 0 770 270" role="img" aria-label="Một cây mã nguồn, ba thư mục build"><defs><marker id="ah-builds" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="112" width="110" height="56" rx="4" class="mem"/><text x="55" y="138" text-anchor="middle" class="t">u-boot/</text><text x="55" y="154" text-anchor="middle" class="ts">v2026.10</text><text x="240" y="18" text-anchor="middle" class="ts">cấu hình</text><text x="450" y="18" text-anchor="middle" class="ts">build</text><text x="674" y="18" text-anchor="middle" class="ts">chạy</text><path d="M110,140 L130,140" class="ln"/><path d="M130,65 L130,225" class="ln"/><path d="M130,65 L148,65" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="40" width="180" height="50" rx="4" class="mem"/><text x="240" y="70" text-anchor="middle" class="ts">sandbox_defconfig</text><path d="M330,65 L348,65" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="40" width="200" height="50" rx="4" class="ub"/><text x="450" y="63" text-anchor="middle" class="t">build-sandbox/</text><text x="450" y="79" text-anchor="middle" class="ts">u-boot, u-boot.dtb</text><path d="M550,65 L578,65" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="40" width="188" height="50" rx="4" class="note"/><text x="674" y="63" text-anchor="middle" class="t">./u-boot -D</text><text x="674" y="79" text-anchor="middle" class="ts">một chương trình Linux</text><path d="M130,145 L148,145" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="120" width="180" height="50" rx="4" class="mem"/><text x="240" y="150" text-anchor="middle" class="ts">qemu_arm64_defconfig</text><path d="M330,145 L348,145" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="120" width="200" height="50" rx="4" class="ub"/><text x="450" y="143" text-anchor="middle" class="t">build-qemu_arm64/</text><text x="450" y="159" text-anchor="middle" class="ts">u-boot.bin, u-boot</text><path d="M550,145 L578,145" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="120" width="188" height="50" rx="4" class="note"/><text x="674" y="143" text-anchor="middle" class="t">qemu-system-aarch64</text><text x="674" y="159" text-anchor="middle" class="ts">-bios u-boot.bin</text><path d="M130,225 L148,225" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="200" width="180" height="50" rx="4" class="mem"/><text x="240" y="230" text-anchor="middle" class="ts">orangepi_pc_defconfig</text><path d="M330,225 L348,225" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="200" width="200" height="50" rx="4" class="ub"/><text x="450" y="223" text-anchor="middle" class="t">build-orangepi_pc/</text><text x="450" y="239" text-anchor="middle" class="ts">u-boot-sunxi-with-spl.bin</text><path d="M550,225 L578,225" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="200" width="188" height="50" rx="4" class="note"/><text x="674" y="223" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="239" text-anchor="middle" class="ts">từ sd.img</text></svg><figcaption><span class="fig-num">Hình 1.2-2.</span> Một cây mã nguồn, ba thư mục build. Mỗi thư mục giữ .config và kết quả build riêng, nên ba bản build không bao giờ lẫn vào nhau.</figcaption></figure>

Một lần build có hai bước. `make <board>_defconfig` ghi cấu hình của một board vào `.config`, sau đó
`make` build nó. Với `O=build-<tên>`, cả hai bước đặt kết quả vào thư mục đó thay vì vào cây mã
nguồn, nên ba cấu hình không giẫm lên nhau và cây mã nguồn luôn sạch. Hai target Arm còn cần
`CROSS_COMPILE`, tiền tố tên của cross compiler. Phần 2 nói về hệ thống build.

## Sandbox

```sh
make O=build-sandbox sandbox_defconfig
make O=build-sandbox -j$(nproc)
./build-sandbox/u-boot -D
```

Bản build tạo ra `build-sandbox/u-boot`, một file chạy Linux bình thường, và `u-boot.dtb` nằm cạnh
nó. `-D` rất quan trọng, và [Hình 1.2-3](#fig-dt) cho thấy vì sao.

<figure class="figure" id="fig-dt" data-fig="dt"><svg viewBox="0 0 770 190" role="img" aria-label="Sandbox khởi động với device tree nào"><defs><marker id="ah-dt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="20" width="170" height="50" rx="4" class="mem"/><text x="85" y="50" text-anchor="middle" class="ts">./build-sandbox/u-boot</text><path d="M170,45 L198,45" class="ln" marker-end="url(#ah-dt)"/><polygon points="200,45 225,20 335,20 360,45 335,70 225,70" class="mem"/><text x="280" y="50" text-anchor="middle" class="t">có -d hoặc -D?</text><path d="M360,45 L408,45" class="ln" marker-end="url(#ah-dt)"/><text x="384" y="38" text-anchor="middle" class="ts">Có</text><rect x="410" y="20" width="200" height="50" rx="4" class="ub"/><text x="510" y="43" text-anchor="middle" class="t">đọc file</text><text x="510" y="59" text-anchor="middle" class="ts">-D: build-sandbox/u-boot.dtb</text><path d="M610,45 L638,45" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="20" width="128" height="50" rx="4" class="ub"/><text x="704" y="43" text-anchor="middle" class="t">116 device</text><text x="704" y="59" text-anchor="middle" class="ts">các device test</text><path d="M280,70 L280,145 L408,145" class="ln" marker-end="url(#ah-dt)"/><text x="290" y="110" class="ts">Không</text><rect x="410" y="120" width="200" height="50" rx="4" class="ub"/><text x="510" y="143" text-anchor="middle" class="t">tạo một tree gần như rỗng</text><text x="510" y="159" text-anchor="middle" class="ts">chỉ có node /binman</text><path d="M610,145 L638,145" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="120" width="128" height="50" rx="4" class="ub"/><text x="704" y="150" text-anchor="middle" class="t">30 device</text></svg><figcaption><span class="fig-num">Hình 1.2-3.</span> Sandbox khởi động với device tree nào. Theo arch/sandbox/cpu/start.c và board_fdt_blob_setup() trong arch/sandbox/cpu/cpu.c. Số device lấy từ lần chạy lab với u-boot.dtb.</figcaption></figure>

U-Boot biết mình có phần cứng gì nhờ một device tree, và sandbox đọc nó từ file. `-D`
[ghép tên file](uboot:arch/sandbox/cpu/start.c#L182-L199) từ đường dẫn của chương trình cộng thêm
`.dtb`, còn `-d FILE` chỉ thẳng một file. Không có cả hai,
[`board_fdt_blob_setup()`](uboot:arch/sandbox/cpu/cpu.c#L388-L410) tạo một tree gần như rỗng và bạn
nhận được một U-Boot nhỏ hơn hẳn. Hãy dùng `-D`, trừ khi bài nào đó nói khác.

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

Các warning và dòng `ERROR` đến từ device tree dùng để test, không phải do bạn cài sai: nó reserve
một vùng ở đỉnh RAM giả lập mà U-Boot đã giữ sẵn, nên lần reserve thứ hai thất bại với `-EEXIST`
(-17).

Gõ `poweroff` hoặc bấm Ctrl-C để thoát. `-c` chạy một danh sách lệnh rồi thoát. Output trong các bài
sau đều được lấy theo cách này:

```sh
./build-sandbox/u-boot -D -c "version; bdinfo"
```

`-h` liệt kê các option khác, và
[`doc/arch/sandbox/sandbox.rst`](uboot:doc/arch/sandbox/sandbox.rst#L95) giải thích chúng.

## QEMU arm64

```sh
make O=build-qemu_arm64 CROSS_COMPILE=aarch64-linux-gnu- qemu_arm64_defconfig
make O=build-qemu_arm64 CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc)
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin
```

Bản build cho ra `u-boot.bin`, image thô mà QEMU nạp, và `u-boot`, file ELF (Executable and Linkable
Format) có symbol, để GDB đọc. Lệnh QEMU là lệnh trong
[`doc/board/emulation/qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L129-L135), thêm RAM.
Bắt buộc phải có `-cpu cortex-a57`: không có CPU 64-bit thì máy khởi động ở chế độ 32-bit. `-m 1G`
thay cho mặc định 128 MiB của QEMU. Thoát bằng Ctrl-A X.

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

Bấm một phím trong lúc đếm ngược để vào prompt. [Bài 1.3](/understanding-uboot/vi/intro/first-boot/) đọc
log này từng dòng.

### U-Boot chạy ở đâu

[Hình 1.2-4](#fig-qmap) theo U-Boot đi qua bộ nhớ của máy này, từ lúc QEMU nạp nó.

<figure class="figure" id="fig-qmap" data-fig="qmap"><svg viewBox="0 0 770 400" role="img" aria-label="qemu_arm64: U-Boot chạy ở đâu"><defs><marker id="ah-qmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="330" y="20" width="200" height="220" rx="4" class="mem"/><text x="340" y="38" class="ts">RAM (-m 1G)</text><rect x="342" y="40" width="176" height="44" rx="4" class="ub"/><text x="430" y="60" text-anchor="middle" class="t">U-Boot</text><text x="430" y="76" text-anchor="middle" class="ts">sau relocation</text><rect x="342" y="176" width="176" height="44" rx="4" class="mem"/><text x="430" y="196" text-anchor="middle" class="t">stack đầu tiên, gd</text><text x="430" y="212" text-anchor="middle" class="ts">dưới 0x40200000</text><text x="430" y="262" text-anchor="middle" class="ts">⋮</text><rect x="330" y="276" width="200" height="50" rx="4" class="mem"/><text x="340" y="290" class="ts">flash bank 2</text><text x="430" y="306" text-anchor="middle" class="ts">environment</text><text x="430" y="320" text-anchor="middle" class="ts">rỗng: bad CRC</text><rect x="330" y="330" width="200" height="62" rx="4" class="mem"/><text x="340" y="344" class="ts">flash bank 1</text><rect x="342" y="350" width="176" height="36" rx="4" class="ub"/><text x="430" y="373" text-anchor="middle" class="ts">U-Boot</text><text x="540" y="28" class="ts mono">0x7fffffff</text><text x="540" y="84" class="ts mono">0x7f48f000</text><text x="540" y="184" class="ts mono">0x40200000</text><text x="540" y="240" class="ts mono">0x40000000</text><text x="540" y="326" class="ts mono">0x04000000</text><text x="540" y="392" class="ts mono">0x00000000</text><text x="20" y="374" class="t">QEMU:</text><text x="20" y="390" class="ts mono">-bios u-boot.bin</text><path d="M150,380 L340,380" class="ln" marker-end="url(#ah-qmap)"/><circle cx="200" cy="380" r="9" class="step"/><text x="200" y="384" text-anchor="middle" class="stept">1</text><path d="M342,356 L300,356 L300,198 L340,198" class="ln" marker-end="url(#ah-qmap)"/><circle cx="300" cy="280" r="9" class="step"/><text x="300" y="284" text-anchor="middle" class="stept">2</text><path d="M342,368 L250,368 L250,62 L340,62" class="ln" marker-end="url(#ah-qmap)"/><circle cx="250" cy="200" r="9" class="step"/><text x="250" y="204" text-anchor="middle" class="stept">3</text><text x="238" y="140" text-anchor="end" class="t">relocate_code</text><text x="238" y="157" text-anchor="end" class="ts">copy U-Boot</text><circle cx="506" cy="40" r="9" class="step"/><text x="506" y="44" text-anchor="middle" class="stept">4</text></svg><figcaption><span class="fig-num">Hình 1.2-4.</span> qemu_arm64: U-Boot chạy ở đâu. Địa chỉ lấy từ memory map của QEMU, bdinfo và GDB trong lab. Hình không theo tỉ lệ.<ol><li>QEMU nạp u-boot.bin vào flash ở địa chỉ 0, nơi CPU bắt đầu chạy.</li><li>U-Boot chạy từ flash. Stack đầu tiên và gd nằm trong RAM, dưới 0x40200000.</li><li>relocate_code copy U-Boot lên đỉnh RAM, 0x7f48f000.</li><li>U-Boot chạy tiếp từ RAM cho tới prompt.</li></ol></figcaption></figure>

`-bios` đặt `u-boot.bin` vào flash ở địa chỉ 0, nơi CPU bắt đầu chạy. U-Boot cũng được link để chạy
ở đó: board đặt [`TEXT_BASE` bằng 0](uboot:board/emulation/qemu-arm/Kconfig#L3-L4). Hàm C
`board_init_f()` chạy từ flash với một stack nhỏ trong RAM, và tính xem mọi thứ sẽ đặt ở đâu. Sau đó
`relocate_code` copy U-Boot lên gần đỉnh RAM và U-Boot chạy tiếp ở đó. Bài 3.5 nói về bước này.
Environment được lưu ở flash bank thứ hai, tại `0x4000000` (`CONFIG_ENV_ADDR`), và vùng này trống
cho tới khi bạn `saveenv`, nên mới có warning "bad CRC" (cyclic redundancy check).

`bdinfo` ở prompt cho biết U-Boot đã chuyển đi đâu:

```
=> bdinfo
...
relocaddr   = 0x000000007f48f000
reloc off   = 0x000000007f48f000
...
```

`relocaddr` là nơi bản copy bắt đầu, còn `reloc off` là khoảng nó đã dịch đi. Hai giá trị bằng nhau
ở đây chỉ vì địa chỉ link là 0. Nhớ lấy `reloc off`: GDB cần nó.

## Orange Pi PC trên QEMU

Orange Pi PC là board 32-bit dùng Allwinner H3. U-Boot của nó không thể bắt đầu từ flash ở địa chỉ 0
như `qemu_arm64`: nó boot từ thẻ SD qua SPL, như trong bài 1.1.

```sh
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- orangepi_pc_defconfig
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
truncate -s 64M sd.img
dd if=build-orangepi_pc/u-boot-sunxi-with-spl.bin of=sd.img bs=1k seek=8 conv=notrunc
qemu-system-arm -M orangepi-pc -nographic -drive if=sd,format=raw,file=sd.img
```

[Hình 1.2-5](#fig-sd) cho thấy những gì được ghi vào image thẻ SD.

<figure class="figure" id="fig-sd" data-fig="sd"><svg viewBox="0 0 770 300" role="img" aria-label="Build và ghi image thẻ SD cho Orange Pi PC"><defs><marker id="ah-sd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="230" y="14" width="150" height="36" rx="4" class="ub"/><text x="305" y="37" text-anchor="middle" class="ts">spl/sunxi-spl.bin</text><rect x="400" y="14" width="230" height="36" rx="4" class="ub"/><text x="515" y="37" text-anchor="middle" class="ts">u-boot.img</text><path d="M275.0,50 L275.0,86" class="ln" marker-end="url(#ah-sd)"/><path d="M515.0,50 L515.0,86" class="ln" marker-end="url(#ah-sd)"/><text x="386" y="72" class="ts">binman</text><text x="220" y="106" text-anchor="end" class="ts mono">u-boot-sunxi-with-spl.bin</text><rect x="230" y="88" width="90" height="32" rx="4" class="ub"/><text x="275" y="109" text-anchor="middle" class="ts">SPL</text><rect x="320" y="88" width="60" height="32" rx="4" class="note"/><text x="350" y="109" text-anchor="middle" class="ts">đệm</text><rect x="380" y="88" width="250" height="32" rx="4" class="ub"/><text x="505" y="109" text-anchor="middle" class="ts">u-boot.img</text><text x="230" y="136" text-anchor="middle" class="ts mono">0</text><text x="320" y="136" text-anchor="middle" class="ts mono">24 KiB</text><text x="380" y="136" text-anchor="middle" class="ts mono">32 KiB</text><text x="630" y="136" text-anchor="middle" class="ts mono">559 KiB</text><path d="M380,142 L380,180" class="ln" marker-end="url(#ah-sd)"/><text x="390" y="166" class="ts mono">dd … bs=1k seek=8</text><text x="160" y="206" text-anchor="end" class="ts">sd.img, 64 MiB</text><rect x="170" y="188" width="60" height="32" rx="4" class="note"/><text x="200" y="209" text-anchor="middle" class="ts">trống</text><rect x="230" y="188" width="90" height="32" rx="4" class="ub"/><text x="275" y="209" text-anchor="middle" class="ts">SPL</text><rect x="320" y="188" width="60" height="32" rx="4" class="note"/><text x="350" y="209" text-anchor="middle" class="ts">đệm</text><rect x="380" y="188" width="250" height="32" rx="4" class="ub"/><text x="505" y="209" text-anchor="middle" class="ts">u-boot.img</text><rect x="630" y="188" width="135" height="32" rx="4" class="note"/><text x="697.5" y="209" text-anchor="middle" class="ts">trống</text><text x="170" y="236" text-anchor="middle" class="ts mono">0</text><text x="230" y="236" text-anchor="middle" class="ts mono">8 KiB</text><text x="380" y="236" text-anchor="middle" class="ts mono">40 KiB</text><text x="765" y="236" text-anchor="end" class="ts mono">64 MiB</text><path d="M275,282 L275,224" class="ln" marker-end="url(#ah-sd)"/><text x="285" y="280" class="ts">BootROM tìm ở đây</text></svg><figcaption><span class="fig-num">Hình 1.2-5.</span> Build và ghi image thẻ SD cho Orange Pi PC. Binman đệm SPL cho đủ 32 KiB (sunxi-u-boot.dtsi), nên u-boot.img nằm ở 40 KiB của thẻ. Kích thước lấy từ bản build v2026.10. Hình không theo tỉ lệ.</figcaption></figure>

Binman, công cụ ghép image của U-Boot, tạo `u-boot-sunxi-with-spl.bin` theo
[`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L30-L41): SPL được đệm cho đủ 32 KiB, tiếp
theo là U-Boot proper dưới dạng `u-boot.img`. BootROM của H3 tìm SPL ở vị trí 8 KiB tính từ đầu thẻ,
nên `dd` ghi file vào đúng chỗ đó, theo cách
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L122) hướng dẫn cho thẻ thật. QEMU yêu cầu
kích thước image là lũy thừa của 2, nên chọn 64 MiB, và `conv=notrunc` giữ nguyên kích thước đó.

:::note[QEMU và BootROM thật]
Máy `orangepi-pc` của QEMU không có code BootROM. QEMU tự làm việc của BootROM: trước khi CPU chạy,
nó copy SPL từ image thẻ SD vào SRAM, và CPU bắt đầu ngay trong SPL. Trên board thật, BootROM trong
chip làm việc copy đó.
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

Có hai banner. Banner đầu là của SPL: nó khởi tạo DRAM, rồi nạp U-Boot proper từ thẻ SD ("MMC1" là
tên SPL đặt cho boot device MMC đầu tiên). Banner thứ hai là U-Boot proper, cùng một chương trình như
trên các target khác. Thoát bằng Ctrl-A X.

Ba dòng trong log là do phần cứng QEMU không mô phỏng. SPL cố tăng điện áp nhân CPU qua chip ổn áp
SY8106A của board ([`sunxi_board_init()`](uboot:board/sunxi/board.c#L581-L583)) và, khi thất bại,
[để nguyên xung nhịp CPU](uboot:board/sunxi/board.c#L664-L670). Environment được lưu trên một phân
vùng FAT (File Allocation Table) (`CONFIG_ENV_IS_IN_FAT`), mà image trống thì không có phân vùng
nào. Warning HDMI đến từ phần cứng hiển thị mà máy này không giả lập.

`bdinfo` cho `relocaddr = 0x7df88000` và `reloc off = 0x33f88000`. Bản U-Boot này link ở
`CONFIG_TEXT_BASE=0x4a000000`, và `0x7df88000 - 0x4a000000 = 0x33f88000`: trên hầu hết các board,
hai giá trị này khác nhau.

:::note[Chạy file ELF bằng -kernel]
Tài liệu QEMU cho máy này còn chạy thẳng file ELF `u-boot` bằng `-kernel`. Cách đó bỏ qua BootROM và
SPL, và với `orangepi_pc_defconfig` mặc định thì nó không in ra gì. Tài liệu QEMU chuyển bản build
sang device tree nhúng sẵn để dùng cách này. Thẻ SD không cần đổi cấu hình, và Phần 8 dùng nó.
:::

## GDB trên QEMU

Chạy `qemu_arm64` với thêm hai option: `-s` mở một GDB server ở cổng TCP 1234, còn `-S` giữ CPU ở
lệnh đầu tiên cho tới khi GDB cho chạy. Ở một terminal thứ hai, chạy GDB với file ELF:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin -s -S
gdb-multiarch build-qemu_arm64/u-boot        # ở terminal khác
```

Phiên GDB bên dưới dừng trước, trong và sau relocation. [Hình 1.2-6](#fig-gdb) cho thấy bốn bước của nó.

<figure class="figure" id="fig-gdb" data-fig="gdb"><svg viewBox="0 0 770 200" role="img" aria-label="Symbol của GDB trước và sau relocation"><defs><marker id="ah-gdb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="10" width="176" height="78" rx="8" class="ub"/><text x="90" y="35" text-anchor="middle" class="tb">board_init_f</text><text x="90" y="55" text-anchor="middle" class="ts">breakpoint 0x31180</text><text x="90" y="71" text-anchor="middle" class="ts">chạy từ flash</text><rect x="199" y="10" width="176" height="78" rx="8" class="ub"/><text x="287" y="35" text-anchor="middle" class="tb">relocate_code</text><text x="287" y="55" text-anchor="middle" class="ts">breakpoint 0x33b4</text><text x="287" y="71" text-anchor="middle" class="ts">x0 = 0x7f48f000</text><path d="M178,49 L197,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="396" y="10" width="176" height="78" rx="8" class="note"/><text x="484" y="35" text-anchor="middle" class="tb">nạp lại symbol</text><text x="484" y="55" text-anchor="middle" class="ts">add-symbol-file</text><text x="484" y="71" text-anchor="middle" class="ts">-o 0x7f48f000</text><path d="M375,49 L394,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="593" y="10" width="176" height="78" rx="8" class="ub"/><text x="681" y="35" text-anchor="middle" class="tb">board_init_r</text><text x="681" y="55" text-anchor="middle" class="ts">breakpoint 0x7f4c0768</text><text x="681" y="71" text-anchor="middle" class="ts">= 0x31768 + 0x7f48f000</text><path d="M572,49 L591,49" class="ln" marker-end="url(#ah-gdb)"/><rect x="2" y="104" width="373" height="30" rx="4" class="os"/><text x="188.5" y="124" text-anchor="middle" class="ts">symbol từ file ELF khớp</text><rect x="396" y="104" width="176" height="30" rx="4" class="note"/><text x="484" y="124" text-anchor="middle" class="ts">đã chuyển: symbol cũ sai</text><rect x="593" y="104" width="176" height="30" rx="4" class="os"/><text x="681" y="124" text-anchor="middle" class="ts">symbol đã dời khớp</text><rect x="2" y="160" width="14" height="14" rx="3" class="ub"/><text x="22" y="171" class="ts">U-Boot dừng ở breakpoint</text><rect x="206.4" y="160" width="14" height="14" rx="3" class="note"/><text x="226.4" y="171" class="ts">gõ trong GDB</text></svg><figcaption><span class="fig-num">Hình 1.2-6.</span> Symbol của GDB trước và sau relocation. Phiên GDB trong mục này, trên qemu_arm64. 0x7f48f000 là reloc off.</figcaption></figure>

GDB lấy symbol từ file ELF, nơi chứa địa chỉ link. Trước relocation, U-Boot chạy đúng ở các địa chỉ
đó, nên breakpoint và tên hàm đều đúng. Sau `relocate_code`, code chạy ở địa chỉ cao hơn `reloc off`,
và phải nạp lại symbol, dời đi đúng khoảng đó. Các dòng bắt đầu bằng `+` là lệnh:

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

Trên arm64, `x18` giữ con trỏ tới global data (`gd`), struct mà U-Boot dùng để giữ trạng thái của nó
([`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst#L129-L145) liệt kê thanh ghi cho từng kiến trúc).
Trước relocation, nó nằm ngay dưới `0x40200000`, địa chỉ stack đầu tiên do
`CONFIG_CUSTOM_SYS_INIT_SP_ADDR` đặt trong
[`qemu_arm64_defconfig`](uboot:configs/qemu_arm64_defconfig#L5).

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

[`_main`](uboot:arch/arm/lib/crt0_64.S#L128-L132) truyền địa chỉ đích qua `x0`, và `gd` đã giữ sẵn
các giá trị đó, nên bạn đọc được offset ngay ở đây mà không cần tới prompt. Giờ bỏ các breakpoint và
symbol, rồi nạp lại symbol với offset:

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

`board_init_r` giờ ở `0x7f4c0768`, tức địa chỉ link `0x31768` cộng `reloc off`. Dùng `-o`, option dời
mọi section, thay vì dạng cũ `add-symbol-file u-boot 0x...`, dạng chỉ cho biết `.text` bắt đầu ở
đâu. Lệnh `delete` cũng quan trọng: các breakpoint đặt trước relocation vẫn nằm ở địa chỉ cũ trong
flash.

:::note[Hai chỗ trông như sai nhưng không sai]
**Số dòng.** Điểm dừng trong `board_init_r` báo `board_r.c:100`, nằm trong `initr_reloc()`, chứ
không phải [chính hàm đó](uboot:common/board_r.c#L779). Bản build mặc định dùng `-Os`, và compiler
đã inline rồi gộp mấy lần ghi đầu tiên vào `gd->flags`. Muốn step qua code C từng dòng, build với
`CONFIG_CC_OPTIMIZE_FOR_DEBUG=y` và không dùng LTO (link-time optimization), như
[`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst#L16-L20) khuyên. Handbook dùng bản build mặc định
trừ khi bài nào đó nói khác, vì đó là thứ chạy trên board.

**Backtrace.** `_main` không gọi `board_init_r`. Nó
[nhảy tới đó bằng `b`](uboot:arch/arm/lib/crt0_64.S#L170-L173), vì không có chỗ nào để quay về. GDB
tìm thấy địa chỉ trả về của lần gọi cuối cùng mà `_main` thực hiện, tới `c_runtime_cpu_setup` ở dòng
139, hiện ra một caller không thật, rồi dừng.
:::

Breakpoint và backtrace không giúp được nhiều ở những lệnh đầu tiên sau reset, khi chưa có stack
hay console. Bài 1.6 nói về phần còn lại của bộ công cụ: step qua assembly, log của chính QEMU và
debug UART (universal asynchronous receiver-transmitter, cổng serial).

:::tip[Điểm chính]
- Sandbox chạy U-Boot như một chương trình Linux. Chạy với `-D` để có đầy đủ device tree test.
- `qemu_arm64` bắt đầu từ flash ở địa chỉ 0, rồi tự copy lên gần đỉnh RAM. `bdinfo` cho biết chỗ đó
  (`reloc off`).
- `orangepi_pc` boot từ image thẻ SD qua SPL, được ghi ở vị trí 8 KiB của thẻ.
- Trong GDB, sau relocation hãy nạp lại symbol bằng `add-symbol-file … -o <reloc off>`.
:::
