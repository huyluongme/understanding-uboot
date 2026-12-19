---
title: "Dựng lab: sandbox và QEMU"
description: Build U-Boot cho sandbox, QEMU virt và Orange Pi PC trên QEMU, chạy từng bản và gắn GDB vào.
post: "1.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

Mục này build U-Boot cho ba target từ cùng một cây mã nguồn, rồi chạy cả ba trên máy của
bạn: một bản như chương trình Linux, hai bản trong QEMU. Cuối mục, bạn dùng GDB (GNU debugger)
dừng U-Boot giữa chừng và xem nó đang ở hàm nào. Bạn cần một máy Debian hoặc Ubuntu, và cần đọc
[Mục 1.1](/understanding-uboot/vi/intro/what-is-uboot/) trước để biết BootROM, SPL và U-Boot proper là gì.

## Ba target

Lab gồm ba target, cả ba chạy trên máy Linux của bạn. Sách gọi máy này là host.
[Hình 1.2-1](#fig-lab) cho thấy mỗi target bắt đầu từ đâu và U-Boot chạy ở đâu.

<figure class="figure" id="fig-lab" data-fig="lab"><svg viewBox="0 0 770 300" role="img" aria-label="Ba target của lab"><defs><marker id="ah-lab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="292" rx="4" class="note"/><text x="12" y="20" class="ts">máy Linux của bạn (host)</text><text x="260" y="50" text-anchor="middle" class="ts">bắt đầu từ</text><text x="540" y="50" text-anchor="middle" class="ts">chạy</text><text x="16" y="76" class="tb">sandbox</text><text x="16" y="93" class="ts">một chương trình Linux</text><text x="16" y="109" class="ts">command, driver model</text><text x="16" y="156" class="tb">qemu_arm</text><text x="16" y="173" class="ts">QEMU virt, Arm 32-bit</text><text x="16" y="189" class="ts">quá trình boot từ reset</text><text x="16" y="236" class="tb">orangepi_pc</text><text x="16" y="253" class="ts">QEMU orangepi-pc</text><text x="16" y="269" class="ts">SPL, rồi U-Boot</text><rect x="200" y="64" width="120" height="46" rx="4" class="mem"/><text x="260" y="85" text-anchor="middle" class="t">u-boot.dtb</text><text x="260" y="101" text-anchor="middle" class="ts">các device test</text><rect x="480" y="64" width="120" height="46" rx="4" class="ub"/><text x="540" y="85" text-anchor="middle" class="t">U-Boot</text><text x="540" y="101" text-anchor="middle" class="ts">process Linux</text><path d="M320,87 L478,87" class="ln" marker-end="url(#ah-lab)"/><rect x="200" y="144" width="120" height="46" rx="4" class="mem"/><text x="260" y="165" text-anchor="middle" class="t">flash</text><text x="260" y="181" text-anchor="middle" class="ts">u-boot.bin ở 0</text><rect x="480" y="144" width="120" height="46" rx="4" class="ub"/><text x="540" y="165" text-anchor="middle" class="t">U-Boot</text><text x="540" y="181" text-anchor="middle" class="ts">flash, rồi RAM</text><path d="M320,167 L478,167" class="ln" marker-end="url(#ah-lab)"/><rect x="630" y="144" width="120" height="46" rx="4" class="note"/><text x="690" y="165" text-anchor="middle" class="t">GDB</text><text x="690" y="181" text-anchor="middle" class="ts">cổng TCP 1234</text><path d="M630,167 L602,167" class="ln dash" marker-end="url(#ah-lab)"/><rect x="200" y="224" width="120" height="46" rx="4" class="mem"/><text x="260" y="245" text-anchor="middle" class="t">Thẻ SD</text><text x="260" y="261" text-anchor="middle" class="ts">sd.img</text><rect x="340" y="224" width="120" height="46" rx="4" class="ub"/><text x="400" y="245" text-anchor="middle" class="t">SPL</text><text x="400" y="261" text-anchor="middle" class="ts">trong SRAM</text><rect x="480" y="224" width="120" height="46" rx="4" class="ub"/><text x="540" y="245" text-anchor="middle" class="t">U-Boot</text><text x="540" y="261" text-anchor="middle" class="ts">trong DRAM</text><path d="M320,247 L338,247" class="ln" marker-end="url(#ah-lab)"/><path d="M460,247 L478,247" class="ln" marker-end="url(#ah-lab)"/></svg><figcaption><span class="fig-num">Hình 1.2-1.</span> Ba target của lab.</figcaption></figure>

- **sandbox** là U-Boot được biên dịch cho CPU x86 của máy bạn và chạy như mọi chương trình Linux
  khác, không cần QEMU. Bộ test của U-Boot chạy trên nó, nên đây là chỗ nhanh nhất để thử
  command, environment và driver model.
- **qemu_arm** là U-Boot cho máy `virt` của QEMU. `virt` là một board Arm 32-bit ảo do QEMU tự định
  nghĩa, không giống board thật nào, và dùng CPU Armv7. U-Boot chạy từ flash ở reset vector, như
  trường hợp đơn giản ở cuối Mục 1.1. Chương 3 dùng target này để đi qua quá trình boot từng bước.
- **orangepi_pc** chạy trên máy `orangepi-pc` của QEMU, máy giả lập board Orange Pi PC thật. Đây là
  target duy nhất boot qua SPL từ thẻ SD như trong Mục 1.1, và Chương 8 dùng nó.

Sách dùng U-Boot v2026.10, GCC (GNU Compiler Collection) 15.2 cho cả host và Arm, QEMU 10.2.1 và
GDB 17.1, trên Ubuntu 26.04. Ngày giờ trong log của bạn sẽ khác với log trong sách, và nếu bạn
dùng phiên bản khác thì một số địa chỉ cũng sẽ khác.

## Lấy mã nguồn và công cụ

Tải mã nguồn U-Boot về rồi chuyển sang bản v2026.10 mà sách dùng:

```sh
git clone https://git.u-boot-project.org/u-boot/u-boot.git
cd u-boot
git checkout v2026.10
```

Tiếp theo, cài các package cần để build U-Boot. Danh sách lấy từ
[`doc/build/gcc.rst`](uboot:doc/build/gcc.rst#L26-L34). Sandbox bật nhiều tính năng hơn hẳn mọi
board và cần gần hết các package này, nên hãy cài cả danh sách:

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

Package dễ sót nhất là `efitools`. Thiếu nó thì build sandbox dừng ở thư mục `lib/efi_loader`,
vì [Makefile](uboot:lib/efi_loader/Makefile#L87) trong thư mục này gọi `cert-to-efi-sig-list`, một
công cụ của `efitools`.

Hai target Arm cần thêm ba package:

```sh
sudo apt install gcc-arm-linux-gnueabihf qemu-system-arm gdb-multiarch
```

- `gcc-arm-linux-gnueabihf` là cross compiler, bộ biên dịch chạy trên máy x86 của bạn nhưng tạo ra
  code cho CPU Arm.
- `qemu-system-arm` là QEMU cho các máy Arm 32-bit, chạy được cả máy `virt` lẫn máy `orangepi-pc`.
- `gdb-multiarch` là bản GDB đọc được chương trình Arm. `gdb` thông thường chỉ đọc được chương
  trình x86.

## Một cây mã nguồn, ba bản build

Cả ba bản build đều đi từ cùng thư mục `u-boot/`. [Hình 1.2-2](#fig-builds) cho thấy mỗi
bản build tạo ra file nào và file đó được chạy bằng lệnh gì.

<figure class="figure" id="fig-builds" data-fig="builds"><svg viewBox="0 0 770 270" role="img" aria-label="Một cây mã nguồn, ba bản build"><defs><marker id="ah-builds" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="112" width="110" height="56" rx="4" class="mem"/><text x="55" y="138" text-anchor="middle" class="t">u-boot/</text><text x="55" y="154" text-anchor="middle" class="ts">v2026.10</text><text x="240" y="18" text-anchor="middle" class="ts">cấu hình</text><text x="450" y="18" text-anchor="middle" class="ts">build</text><text x="674" y="18" text-anchor="middle" class="ts">chạy</text><path d="M110,140 L130,140" class="ln"/><path d="M130,65 L130,225" class="ln"/><path d="M130,65 L148,65" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="40" width="180" height="50" rx="4" class="mem"/><text x="240" y="70" text-anchor="middle" class="ts">sandbox_defconfig</text><path d="M330,65 L348,65" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="40" width="200" height="50" rx="4" class="ub"/><text x="450" y="63" text-anchor="middle" class="t">build-sandbox/</text><text x="450" y="79" text-anchor="middle" class="ts">u-boot, u-boot.dtb</text><path d="M550,65 L578,65" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="40" width="188" height="50" rx="4" class="note"/><text x="674" y="63" text-anchor="middle" class="t">./u-boot -D</text><text x="674" y="79" text-anchor="middle" class="ts">một chương trình Linux</text><path d="M130,145 L148,145" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="120" width="180" height="50" rx="4" class="mem"/><text x="240" y="150" text-anchor="middle" class="ts">qemu_arm_defconfig</text><path d="M330,145 L348,145" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="120" width="200" height="50" rx="4" class="ub"/><text x="450" y="143" text-anchor="middle" class="t">build-qemu_arm/</text><text x="450" y="159" text-anchor="middle" class="ts">u-boot.bin, u-boot</text><path d="M550,145 L578,145" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="120" width="188" height="50" rx="4" class="note"/><text x="674" y="143" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="159" text-anchor="middle" class="ts">-bios u-boot.bin</text><path d="M130,225 L148,225" class="ln" marker-end="url(#ah-builds)"/><rect x="150" y="200" width="180" height="50" rx="4" class="mem"/><text x="240" y="230" text-anchor="middle" class="ts">orangepi_pc_defconfig</text><path d="M330,225 L348,225" class="ln" marker-end="url(#ah-builds)"/><rect x="350" y="200" width="200" height="50" rx="4" class="ub"/><text x="450" y="223" text-anchor="middle" class="t">build-orangepi_pc/</text><text x="450" y="239" text-anchor="middle" class="ts">u-boot-sunxi-with-spl.bin</text><path d="M550,225 L578,225" class="ln" marker-end="url(#ah-builds)"/><rect x="580" y="200" width="188" height="50" rx="4" class="note"/><text x="674" y="223" text-anchor="middle" class="t">qemu-system-arm</text><text x="674" y="239" text-anchor="middle" class="ts">từ sd.img</text></svg><figcaption><span class="fig-num">Hình 1.2-2.</span> Một cây mã nguồn, ba bản build.</figcaption></figure>

Mỗi bản build gồm hai lệnh `make`. Với sandbox:

```sh
make O=build-sandbox sandbox_defconfig   # bước 1: tạo build-sandbox/.config
make O=build-sandbox -j$(nproc)          # bước 2: build theo build-sandbox/.config
```

Lệnh thứ nhất chọn board. Nó đọc file cấu hình có sẵn của board, `configs/sandbox_defconfig`, rồi
ghi toàn bộ các thiết lập ra một file tên là `.config`. Lệnh thứ hai biên dịch U-Boot theo các
thiết lập đó. `-j$(nproc)` cho `make` chạy song song trên mọi nhân CPU của máy.

`O=build-sandbox` (O là output) yêu cầu `make` đặt mọi file nó tạo ra, kể cả `.config`, vào thư mục
`u-boot/build-sandbox/`. Không có `O=` thì các file này nằm lẫn vào giữa các file mã nguồn. Mỗi
target có một thư mục riêng, `build-sandbox/`, `build-qemu_arm/` và `build-orangepi_pc/`, nên ba
bản build nằm cạnh nhau và không bản nào ghi đè lên bản nào.

Hai bản build cho Arm thêm `CROSS_COMPILE=arm-linux-gnueabihf-` để `make` gọi cross compiler
(`arm-linux-gnueabihf-gcc`, ...) thay cho `gcc` của máy. Chương 2 giải thích những gì diễn ra bên
trong `make`.

## Sandbox

Hai lệnh `make` ở trên build sandbox. Kết quả là `build-sandbox/u-boot`, một chương trình Linux
bình thường, và file `build-sandbox/u-boot.dtb` nằm cạnh nó. Chạy sandbox:

```sh
./build-sandbox/u-boot -D
```

U-Boot biết mình có phần cứng gì nhờ device tree. Sandbox
nạp device tree từ một file khi khởi động, và option `-D` chọn file đó. [Hình 1.2-3](#fig-dt) cho
thấy sandbox chọn device tree thế nào.

<figure class="figure" id="fig-dt" data-fig="dt"><svg viewBox="0 0 770 190" role="img" aria-label="Sandbox khởi động với device tree nào"><defs><marker id="ah-dt" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="20" width="170" height="50" rx="4" class="mem"/><text x="85" y="50" text-anchor="middle" class="ts">./build-sandbox/u-boot</text><path d="M170,45 L198,45" class="ln" marker-end="url(#ah-dt)"/><polygon points="200,45 225,20 335,20 360,45 335,70 225,70" class="mem"/><text x="280" y="50" text-anchor="middle" class="t">có -d hoặc -D?</text><path d="M360,45 L408,45" class="ln" marker-end="url(#ah-dt)"/><text x="384" y="38" text-anchor="middle" class="ts">có</text><rect x="410" y="20" width="200" height="50" rx="4" class="ub"/><text x="510" y="43" text-anchor="middle" class="t">đọc file</text><text x="510" y="59" text-anchor="middle" class="ts">-D: build-sandbox/u-boot.dtb</text><path d="M610,45 L638,45" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="20" width="128" height="50" rx="4" class="ub"/><text x="704" y="43" text-anchor="middle" class="t">116 device</text><text x="704" y="59" text-anchor="middle" class="ts">các device test</text><path d="M280,70 L280,145 L408,145" class="ln" marker-end="url(#ah-dt)"/><text x="290" y="110" class="ts">không</text><rect x="410" y="120" width="200" height="50" rx="4" class="ub"/><text x="510" y="143" text-anchor="middle" class="t">tạo một tree gần như rỗng</text><text x="510" y="159" text-anchor="middle" class="ts">trong board_fdt_blob_setup()</text><path d="M610,145 L638,145" class="ln" marker-end="url(#ah-dt)"/><rect x="640" y="120" width="128" height="50" rx="4" class="ub"/><text x="704" y="150" text-anchor="middle" class="t">30 device</text></svg><figcaption><span class="fig-num">Hình 1.2-3.</span> Sandbox khởi động với device tree nào.</figcaption></figure>

Với `-D`, sandbox lấy đường dẫn của chính nó, `./build-sandbox/u-boot`, thêm đuôi `.dtb` thành
`./build-sandbox/u-boot.dtb`, rồi đọc file đó
([`start.c`](uboot:arch/sandbox/cpu/start.c#L182-L199)). `-d` thì nhận tên một file device tree
bất kỳ. Nếu không có cả `-d` lẫn `-D`, sandbox tự tạo một tree gần như rỗng
([`board_fdt_blob_setup()`](uboot:arch/sandbox/cpu/cpu.c#L400-L410)). Dòng `Core:` trong log bên
dưới đếm số device U-Boot tìm thấy: 116 khi có `-D`, chỉ 30 khi không có. Trong sách, sandbox luôn
chạy với `-D`, trừ khi có ghi chú khác.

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

Dòng `ERROR` trong log không ảnh hưởng gì. File `u-boot.dtb` xin giữ riêng 8 KiB cuối cùng của
256 MiB RAM giả lập ([`sandbox.dtsi`](uboot:arch/sandbox/dts/sandbox.dtsi#L18-L21)), nhưng U-Boot
đã dành phần trên cùng của RAM cho chính nó từ trước. Yêu cầu đó bị từ chối với mã lỗi
[`-EEXIST`](uboot:lib/lmb.c#L525-L526) (-17), con số ở cuối dòng `ERROR`. Dòng `Net:` liệt kê card
mạng của máy bạn (`host_lo`, `host_enp3s0`, ...), nên dòng đó trên máy bạn sẽ khác.

Gõ `poweroff` hoặc bấm Ctrl-C để thoát. Option `-c` chạy một hoặc vài lệnh U-Boot, cách nhau
bằng dấu `;`, rồi thoát:

```sh
./build-sandbox/u-boot -D -c "version; bdinfo"
```

`-h` liệt kê mọi option. Sách này dùng ba option sau:

```
$ ./build-sandbox/u-boot -h
...
  -c, --command          <arg>   Execute U-Boot command
  -d, --fdt              <arg>   Specify U-Boot's control FDT
  -D, --default_fdt              Use the default u-boot.dtb control FDT in U-Boot directory
...
```

[`sandbox.rst`](uboot:doc/arch/sandbox/sandbox.rst#L117-L131) giải thích các option còn lại.

## QEMU virt: qemu_arm

Build U-Boot cho máy `virt` rồi chạy nó trong QEMU:

```sh
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin
```

Trong `build-qemu_arm/` có hai file cần chú ý:

- `u-boot.bin` là code của U-Boot, giống từng byte với nội dung sẽ nằm trong flash. QEMU nạp file này.
- `u-boot` cũng là chương trình đó nhưng ở dạng file ELF (Executable and Linkable Format). File này
  có thêm symbol và thông tin debug, nhờ đó GDB biết mỗi địa chỉ thuộc hàm nào, dòng code nào.

Lệnh QEMU lấy từ [`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L121-L127), thêm `-m 1G`
để máy có 1 GiB RAM thay vì 128 MiB mặc định của QEMU. `-nographic` cho QEMU nối cổng serial của
máy ảo vào terminal của bạn. Thoát bằng Ctrl-A rồi X.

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

Bấm một phím trong lúc đếm ngược để vào prompt. [Mục 1.3](/understanding-uboot/vi/intro/first-boot/) đọc log này từng dòng.

[Hình 1.2-4](#fig-qmap) cho thấy U-Boot nằm ở đâu trong bộ nhớ của máy `virt`, từ lúc QEMU nạp nó
tới lúc hiện prompt.

<figure class="figure" id="fig-qmap" data-fig="qmap"><svg viewBox="0 0 770 400" role="img" aria-label="qemu_arm: U-Boot chạy ở đâu"><defs><marker id="ah-qmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="330" y="20" width="200" height="220" rx="4" class="mem"/><text x="340" y="38" class="ts">RAM, 1 GiB</text><rect x="342" y="40" width="176" height="44" rx="4" class="ub"/><text x="430" y="60" text-anchor="middle" class="t">U-Boot</text><text x="430" y="76" text-anchor="middle" class="ts">sau relocation</text><rect x="342" y="176" width="176" height="44" rx="4" class="mem"/><text x="430" y="196" text-anchor="middle" class="t">stack đầu tiên</text><text x="430" y="212" text-anchor="middle" class="ts">dưới 0x40200000</text><text x="430" y="262" text-anchor="middle" class="ts">⋮</text><rect x="330" y="276" width="200" height="50" rx="4" class="mem"/><text x="340" y="290" class="ts">flash bank 2</text><text x="430" y="306" text-anchor="middle" class="ts">environment</text><text x="430" y="320" text-anchor="middle" class="ts">rỗng: bad CRC</text><rect x="330" y="330" width="200" height="62" rx="4" class="mem"/><text x="340" y="344" class="ts">flash bank 1</text><rect x="342" y="350" width="176" height="36" rx="4" class="ub"/><text x="430" y="373" text-anchor="middle" class="ts">U-Boot</text><text x="540" y="28" class="ts mono">0x7fffffff</text><text x="540" y="84" class="ts mono">0x7f6c6000</text><text x="540" y="184" class="ts mono">0x40200000</text><text x="540" y="240" class="ts mono">0x40000000</text><text x="540" y="326" class="ts mono">0x04000000</text><text x="540" y="392" class="ts mono">0x00000000</text><text x="20" y="374" class="t">QEMU:</text><text x="20" y="390" class="ts mono">-bios u-boot.bin</text><path d="M150,380 L340,380" class="ln" marker-end="url(#ah-qmap)"/><circle cx="200" cy="380" r="9" class="step"/><text x="200" y="384" text-anchor="middle" class="stept">1</text><path d="M342,356 L300,356 L300,198 L340,198" class="ln" marker-end="url(#ah-qmap)"/><circle cx="300" cy="280" r="9" class="step"/><text x="300" y="284" text-anchor="middle" class="stept">2</text><path d="M342,368 L250,368 L250,62 L340,62" class="ln" marker-end="url(#ah-qmap)"/><circle cx="250" cy="200" r="9" class="step"/><text x="250" y="204" text-anchor="middle" class="stept">3</text><text x="238" y="140" text-anchor="end" class="t">relocation</text><text x="238" y="157" text-anchor="end" class="ts">U-Boot tự copy mình</text><circle cx="506" cy="40" r="9" class="step"/><text x="506" y="44" text-anchor="middle" class="stept">4</text></svg><figcaption><span class="fig-num">Hình 1.2-4.</span> qemu_arm: U-Boot chạy ở đâu.<ol><li>QEMU nạp u-boot.bin vào flash ở địa chỉ 0, nơi CPU bắt đầu chạy.</li><li>U-Boot chạy từ flash, stack đầu tiên nằm trong RAM, dưới 0x40200000.</li><li>U-Boot tự copy mình lên gần đỉnh RAM, tới 0x7f6c6000.</li><li>U-Boot chạy tiếp từ RAM cho tới prompt.</li></ol></figcaption></figure>

`-bios` đặt `u-boot.bin` vào flash bank đầu tiên, ở địa chỉ 0, nơi CPU bắt đầu chạy. Các địa chỉ
còn lại mà U-Boot dùng nằm trong file `.config` của bản build:

```
$ grep -E '^CONFIG_(TEXT_BASE|CUSTOM_SYS_INIT_SP_ADDR|ENV_ADDR|ENV_IS_IN_FLASH)=' build-qemu_arm/.config
CONFIG_TEXT_BASE=0x00000000
CONFIG_CUSTOM_SYS_INIT_SP_ADDR=0x40200000
CONFIG_ENV_ADDR=0x4000000
CONFIG_ENV_IS_IN_FLASH=y
```

- `TEXT_BASE` là địa chỉ mà U-Boot được build để chạy.
  [Kconfig](uboot:board/emulation/qemu-arm/Kconfig#L3-L4) của board đặt nó bằng 0, địa chỉ đầu flash,
  nên U-Boot chạy được tại chỗ QEMU đặt nó.
- `CUSTOM_SYS_INIT_SP_ADDR` là đỉnh của stack đầu tiên. U-Boot chạy từ flash với stack này trong
  RAM, rồi tự copy mình lên gần đỉnh RAM và chạy tiếp từ bản copy. Đó là relocation đã nói ở Mục
  1.1.
- `ENV_ADDR` và `ENV_IS_IN_FLASH` cho biết environment được lưu trong flash, ở `0x4000000`, đầu flash
  bank thứ hai.

Flash bank thứ hai trống cho tới khi bạn lưu environment bằng lệnh `saveenv`. Khi khởi động,
U-Boot tính CRC (cyclic redundancy check) của vùng này và so với giá trị CRC ghi kèm. Vùng trống
thì hai số không khớp, nên U-Boot báo `bad CRC` và dùng environment mặc định
([`env_import()`](uboot:env/common.c#L443-L455)).

Lệnh `bdinfo` ở prompt cho biết U-Boot đã copy mình tới đâu:

```
=> bdinfo
...
relocaddr   = 0x7f6c6000
reloc off   = 0x7f6c6000
...
```

`relocaddr` là địa chỉ đầu của bản copy U-Boot trong RAM. `reloc off` là khoảng cách từ chỗ cũ tới
bản copy, bằng `relocaddr - TEXT_BASE`. Ở đây `TEXT_BASE` bằng 0 nên hai số bằng nhau. Phần GDB ở
cuối mục sẽ dùng tới `reloc off`.

## Orange Pi PC trên QEMU

Trên Orange Pi PC, CPU không chạy U-Boot từ flash ở địa chỉ 0. BootROM của chip nạp SPL từ thẻ SD,
như Mục 1.1 đã cho thấy. Vì vậy, thay vì dùng `-bios` như với `qemu_arm`, bạn tạo một file
`sd.img` làm thẻ SD, ghi U-Boot vào file đó, rồi gắn nó vào máy ảo:

```sh
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- orangepi_pc_defconfig
make O=build-orangepi_pc CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
truncate -s 64M sd.img                    # một file trống 64 MiB làm thẻ SD
dd if=build-orangepi_pc/u-boot-sunxi-with-spl.bin of=sd.img bs=1k seek=8 conv=notrunc
qemu-system-arm -M orangepi-pc -nographic -drive if=sd,format=raw,file=sd.img
```

[Hình 1.2-5](#fig-sd) cho thấy file `u-boot-sunxi-with-spl.bin` được ghép thế nào và nằm ở đâu trong
`sd.img`.

<figure class="figure" id="fig-sd" data-fig="sd"><svg viewBox="0 0 770 300" role="img" aria-label="Tạo image thẻ SD cho Orange Pi PC"><defs><marker id="ah-sd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="230" y="14" width="150" height="36" rx="4" class="ub"/><text x="305" y="37" text-anchor="middle" class="ts">spl/sunxi-spl.bin</text><rect x="400" y="14" width="230" height="36" rx="4" class="ub"/><text x="515" y="37" text-anchor="middle" class="ts">u-boot.img</text><path d="M275.0,50 L275.0,86" class="ln" marker-end="url(#ah-sd)"/><path d="M515.0,50 L515.0,86" class="ln" marker-end="url(#ah-sd)"/><text x="386" y="72" class="ts">binman</text><text x="220" y="106" text-anchor="end" class="ts mono">u-boot-sunxi-with-spl.bin</text><rect x="230" y="88" width="90" height="32" rx="4" class="ub"/><text x="275" y="109" text-anchor="middle" class="ts">SPL</text><rect x="320" y="88" width="60" height="32" rx="4" class="note"/><text x="350" y="109" text-anchor="middle" class="ts">đệm</text><rect x="380" y="88" width="250" height="32" rx="4" class="ub"/><text x="505" y="109" text-anchor="middle" class="ts">u-boot.img</text><text x="230" y="136" text-anchor="middle" class="ts mono">0</text><text x="320" y="136" text-anchor="middle" class="ts mono">24 KiB</text><text x="380" y="136" text-anchor="middle" class="ts mono">32 KiB</text><text x="630" y="136" text-anchor="middle" class="ts mono">559 KiB</text><path d="M380,142 L380,180" class="ln" marker-end="url(#ah-sd)"/><text x="390" y="166" class="ts mono">dd … bs=1k seek=8</text><text x="160" y="206" text-anchor="end" class="ts">sd.img, 64 MiB</text><rect x="170" y="188" width="60" height="32" rx="4" class="note"/><text x="200" y="209" text-anchor="middle" class="ts">trống</text><rect x="230" y="188" width="90" height="32" rx="4" class="ub"/><text x="275" y="209" text-anchor="middle" class="ts">SPL</text><rect x="320" y="188" width="60" height="32" rx="4" class="note"/><text x="350" y="209" text-anchor="middle" class="ts">đệm</text><rect x="380" y="188" width="250" height="32" rx="4" class="ub"/><text x="505" y="209" text-anchor="middle" class="ts">u-boot.img</text><rect x="630" y="188" width="135" height="32" rx="4" class="note"/><text x="697.5" y="209" text-anchor="middle" class="ts">trống</text><text x="170" y="236" text-anchor="middle" class="ts mono">0</text><text x="230" y="236" text-anchor="middle" class="ts mono">8 KiB</text><text x="380" y="236" text-anchor="middle" class="ts mono">40 KiB</text><text x="765" y="236" text-anchor="end" class="ts mono">64 MiB</text><path d="M275,282 L275,224" class="ln" marker-end="url(#ah-sd)"/><text x="285" y="280" class="ts">BootROM tìm ở đây</text></svg><figcaption><span class="fig-num">Hình 1.2-5.</span> Tạo image thẻ SD cho Orange Pi PC.</figcaption></figure>

Bản build tạo SPL (`spl/sunxi-spl.bin`) và U-Boot proper (`u-boot.img`) thành hai file riêng.
Binman, công cụ ghép image của U-Boot, nối chúng thành `u-boot-sunxi-with-spl.bin`: SPL ở đầu
file, được đệm thêm các byte `0xff` cho đủ 32 KiB, rồi tới `u-boot.img`
([`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L29-L41)).

BootROM của Allwinner H3 tìm SPL ở byte 8 KiB của thẻ SD. Vì vậy `dd` ghi file bắt đầu từ đó:
`bs=1k seek=8` nghĩa là bỏ qua 8 khối 1 KiB đầu của `sd.img`. Đây cũng là lệnh mà
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L122) đưa ra để ghi thẻ thật. QEMU chỉ nhận
image thẻ SD có kích thước là lũy thừa của 2, nên `sd.img` được tạo với 64 MiB. Không có
`conv=notrunc`, `dd` sẽ cắt `sd.img` ngắn lại, chỉ dài tới chỗ nó ghi xong (580.688 byte), và QEMU
từ chối file đó.

:::note[QEMU và BootROM]
Máy `orangepi-pc` của QEMU không có code BootROM. QEMU tự làm việc của BootROM: trước khi CPU
chạy, nó copy SPL từ `sd.img` vào SRAM, và CPU bắt đầu ở SPL. Trên board thật, BootROM trong chip
làm việc copy đó.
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

Đây là log đã thấy ở Mục 1.1. Bốn dòng đầu do SPL in ra: SPL khởi tạo DRAM, rồi
nạp U-Boot proper từ thẻ SD (`Trying to boot from MMC1`, trong đó MMC1 là tên SPL gọi thẻ SD). Từ
banner thứ hai trở đi là U-Boot proper.

Có ba dòng nói về phần cứng mà QEMU không giả lập:

- `Failed to set core voltage!`: SPL thử nâng điện áp nhân CPU qua chip ổn áp SY8106A trên board.
  QEMU không có chip này, nên SPL không ghi được vào chip và để nguyên xung nhịp CPU
  ([`sunxi_board_init()`](uboot:board/sunxi/board.c#L664-L670)).
- `Unable to use mmc 0:0`: bản build này lưu environment trong một file trên phân vùng FAT (File
  Allocation Table) của thẻ SD. `sd.img` chỉ có U-Boot, không có phân vùng nào, nên U-Boot dùng
  environment mặc định.
- `HDMI PHY init timeout`: QEMU không giả lập khối HDMI, nên U-Boot chờ khối này mà không có phản
  hồi.

File `.config` của bản build cho thấy hai thiết lập đầu, cùng địa chỉ mà U-Boot proper được build
để chạy:

```
$ grep -E '^CONFIG_(TEXT_BASE|ENV_IS_IN_FAT|SY8106A_POWER)=' build-orangepi_pc/.config
CONFIG_TEXT_BASE=0x4a000000
CONFIG_ENV_IS_IN_FAT=y
CONFIG_SY8106A_POWER=y
```

Gõ `bdinfo` ở prompt của Orange Pi PC sẽ thấy `relocaddr = 0x7df88000` và
`reloc off = 0x33f88000`. Lần này U-Boot proper không bắt đầu ở 0 mà ở `TEXT_BASE`, `0x4a000000`,
chỗ SPL nạp nó vào DRAM. Vì vậy `reloc off` là `0x7df88000 - 0x4a000000 = 0x33f88000`, khác với
`relocaddr`. Trên đa số board, hai số này khác nhau như vậy.

## Gắn GDB vào

GDB có thể dừng U-Boot ở một hàm, như dừng một chương trình Linux. Với QEMU, việc này cần
hai terminal.

Ở terminal thứ nhất, chạy `qemu_arm` với thêm hai option. `-s` mở một GDB server ở cổng TCP 1234,
còn `-S` giữ CPU đứng yên trước lệnh đầu tiên để chờ GDB:

```sh
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin -s -S
```

Ở terminal thứ hai, chạy GDB với file ELF để GDB biết tên hàm ở từng địa chỉ, rồi kết nối tới
QEMU. Các dòng bắt đầu bằng `$` và `(gdb)` là lệnh bạn gõ:

```
$ gdb-multiarch build-qemu_arm/u-boot
...
(gdb) target remote :1234
...
0x00000000 in pgprot_set_attrs (...
```

CPU đang dừng ở địa chỉ 0, nơi U-Boot bắt đầu. Tên hàm ở dòng cuối bị sai, ghi chú bên dưới giải
thích vì sao.

Đặt một breakpoint ở `board_init_f()`, hàm bắt đầu khởi tạo board mà Mục 3.5 sẽ nói tới, rồi cho
CPU chạy:

```
(gdb) break board_init_f
Breakpoint 1 at 0x2ab2c: file ../common/board_f.c, line 1078.
(gdb) continue

Breakpoint 1, board_init_f (boot_flags=0) at ../common/board_f.c:1078
1078		gd->flags &= ~GD_FLG_HAVE_CONSOLE;
```

U-Boot dừng ở dòng 1078 của `common/board_f.c`. Lệnh `bt` (backtrace) cho biết hàm nào đã gọi tới
đây:

```
(gdb) bt
#0  board_init_f (boot_flags=0) at ../common/board_f.c:1078
#1  0x00001d2c in _main () at ../arch/arm/lib/crt0.S:125
```

`board_init_f()` được gọi từ `_main`, ở dòng 125 của
[`crt0.S`](uboot:arch/arm/lib/crt0.S#L124-L125), đoạn assembly chạy trước nó. Gõ `continue` lần
nữa thì U-Boot chạy tiếp tới prompt trong terminal của QEMU.

:::note[Tên hàm sai ở địa chỉ 0]
Lúc kết nối, GDB in vài dòng warning và nói CPU đang ở `pgprot_set_attrs`. Hàm nằm ở địa chỉ 0 là
`_start`. `pgprot_set_attrs` là một hàm mà linker đã bỏ đi vì không ai dùng, nhưng thông tin debug
trong file ELF vẫn ghi nó ở địa chỉ 0. Các warning này vô hại.
:::

Không phải hàm nào cũng dừng được như vậy. Chạy lại QEMU và GDB như trên, lần này đặt breakpoint
ở `board_init_r()`, một hàm chạy sau khi U-Boot đã tự copy mình lên RAM:

```
(gdb) break board_init_r
Breakpoint 1 at 0x2b150: file ../common/board_r.c, line 100.
(gdb) continue
```

GDB không dừng lại, và U-Boot chạy tới prompt trong terminal của QEMU. Địa chỉ `0x2b150` lấy từ
file ELF, là địa chỉ của `board_init_r()` trong flash. Nhưng lúc hàm này chạy, U-Boot đã chuyển
sang bản copy trong RAM, cao hơn `reloc off` byte (`0x7f6c6000`, số mà `bdinfo` in ra ở trên). CPU
không bao giờ đi qua `0x2b150`, nên breakpoint không dừng.
[Mục 1.5](/understanding-uboot/vi/intro/debug-toolkit/#gdb-sau-relocation) chỉ cách báo cho GDB biết
địa chỉ mới.

:::tip[Điểm chính]
- Một cây mã nguồn cho cả ba bản build, mỗi bản nằm trong thư mục riêng nhờ `O=build-<tên>`.
- Sandbox chạy U-Boot như một chương trình Linux. Chạy nó với `-D` để nó đọc `u-boot.dtb`.
- `qemu_arm` bắt đầu từ flash ở địa chỉ 0 rồi tự copy mình lên gần đỉnh RAM. `bdinfo` cho biết chỗ
  mới.
- `orangepi_pc` boot từ `sd.img` qua SPL. U-Boot được ghi vào `sd.img` từ byte 8 KiB, nơi BootROM
  tìm SPL.
- GDB gắn vào QEMU bằng `-s -S`. Địa chỉ hàm mà GDB biết chỉ đúng cho tới lúc relocation.
:::
