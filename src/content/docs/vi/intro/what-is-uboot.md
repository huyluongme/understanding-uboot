---
title: U-Boot là gì và nằm ở đâu
description: Một board nhúng boot thế nào, từ BootROM tới kernel, và U-Boot nằm ở chỗ nào trong đó.
post: "1.1"
uboot_version: v2026.10
sidebar:
  order: 1
---

Mục này đi theo một board nhúng từ lúc cấp nguồn tới lúc Linux kernel chạy, và chỉ ra đoạn nào
trên đường đi đó là U-Boot. Bạn không cần cài đặt gì để đọc mục này.

## Bootloader làm gì

[Hình 1.1-1](#fig-role) tóm việc của bootloader thành ba bước, nằm giữa lúc cấp nguồn và lúc Linux chạy.

<figure class="figure" id="fig-role" data-fig="role"><svg viewBox="0 0 770 150" role="img" aria-label="Bootloader làm gì"><defs><marker id="ah-role" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="40" width="140" height="50" rx="4" class="note"/><text x="70" y="70" text-anchor="middle" class="t">Cấp nguồn</text><text x="70" y="112" text-anchor="middle" class="ts">CPU chạy từ</text><text x="70" y="128" text-anchor="middle" class="ts">reset vector</text><rect x="157" y="40" width="140" height="50" rx="4" class="ub"/><text x="227" y="63" text-anchor="middle" class="t">Khởi tạo</text><text x="227" y="79" text-anchor="middle" class="ts">phần cứng</text><text x="227" y="112" text-anchor="middle" class="ts">clock, DRAM,</text><text x="227" y="128" text-anchor="middle" class="ts">lưu trữ</text><path d="M140,65 L155,65" class="ln" marker-end="url(#ah-role)"/><circle cx="169" cy="40" r="9" class="step"/><text x="169" y="44" text-anchor="middle" class="stept">1</text><rect x="314" y="40" width="140" height="50" rx="4" class="ub"/><text x="384" y="63" text-anchor="middle" class="t">Copy kernel</text><text x="384" y="79" text-anchor="middle" class="ts">vào RAM</text><text x="384" y="112" text-anchor="middle" class="ts">từ thẻ SD,</text><text x="384" y="128" text-anchor="middle" class="ts">eMMC, mạng</text><path d="M297,65 L312,65" class="ln" marker-end="url(#ah-role)"/><circle cx="326" cy="40" r="9" class="step"/><text x="326" y="44" text-anchor="middle" class="stept">2</text><rect x="471" y="40" width="140" height="50" rx="4" class="ub"/><text x="541" y="63" text-anchor="middle" class="t">Nhảy vào</text><text x="541" y="79" text-anchor="middle" class="ts">kernel</text><text x="541" y="112" text-anchor="middle" class="ts">tới đầu</text><text x="541" y="128" text-anchor="middle" class="ts">kernel</text><path d="M454,65 L469,65" class="ln" marker-end="url(#ah-role)"/><circle cx="483" cy="40" r="9" class="step"/><text x="483" y="44" text-anchor="middle" class="stept">3</text><rect x="628" y="40" width="140" height="50" rx="4" class="os"/><text x="698" y="63" text-anchor="middle" class="t">Linux</text><text x="698" y="79" text-anchor="middle" class="ts">chạy</text><text x="698" y="112" text-anchor="middle" class="ts">nắm toàn bộ</text><text x="698" y="128" text-anchor="middle" class="ts">máy</text><path d="M611,65 L626,65" class="ln" marker-end="url(#ah-role)"/><path d="M157,26 L157,18 L611,18 L611,26" class="ln"/><text x="384" y="12" text-anchor="middle" class="ts">bootloader (U-Boot)</text></svg><figcaption><span class="fig-num">Hình 1.1-1.</span> Bootloader làm gì.</figcaption></figure>

Linux kernel không tự khởi động được. Khi bật board, CPU bắt đầu chạy ở một địa chỉ cố định.
Chương trình nằm ở đó phải khởi tạo phần cứng, copy kernel từ bộ lưu trữ vào RAM rồi nhảy vào
kernel. Chương trình đó là bootloader. Nhiều bootloader còn có dòng lệnh, ở đó bạn nạp file, xem
bộ nhớ và kiểm tra phần cứng.

U-Boot là bootloader trên nhiều board Linux nhúng. [README](uboot:README#L9-L13) của nó gọi nó là
một boot loader có thể "initialize and test the hardware or … download and run application code".
U-Boot lớn lên từ PPCBoot, viết cho các board PowerPC, và ARMBoot, bản đưa nó sang ARM
([README](uboot:README#L67-L82)). Tên đầy đủ của nó là "Das U-Boot"
([README](uboot:README#L89-L91)).

## U-Boot trông như thế nào

Dưới đây là U-Boot khởi động trên Orange Pi PC, board mà sách dùng làm ví dụ, và ba lệnh gõ ở dấu
nhắc của nó. Board chạy trong QEMU, trong bộ lab mà
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/) hướng dẫn dựng.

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

- Mấy dòng đầu do SPL in ra, một mẩu nhỏ chạy trước của U-Boot. SPL khởi tạo RAM
  (`DRAM: 1024 MiB`) rồi nạp phần còn lại của U-Boot từ thẻ SD. Phần sau của mục này giải thích vì
  sao U-Boot được chia làm hai mẩu.
- Banner thứ hai là của U-Boot đầy đủ. Nó liệt kê những gì tìm thấy: CPU, board, RAM, thẻ SD và
  mạng.
- `Hit any key to stop autoboot` là đếm ngược. Nếu không ai bấm phím, U-Boot đi tiếp và khởi động
  hệ điều hành. Bấm một phím thì nó dừng lại và hiện dấu nhắc `=>`.
- Ở dấu nhắc, bạn gõ lệnh như trong shell. `version` in phiên bản, `mmc info` mô tả thẻ SD, còn
  `help` giải thích một lệnh. [Mục 1.3](/understanding-uboot/vi/intro/first-boot/) thử thêm nhiều
  lệnh khác.

## Trên một board có gì

[Hình 1.1-2](#fig-board) vẽ Orange Pi PC thành các khối. Nhiều board nhúng có dạng tương tự.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 424" role="img" aria-label="Một board nhúng dưới dạng khối: Orange Pi PC"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="386" rx="14" class="board"/><text x="16" y="24" class="tb">Board: Orange Pi PC</text><rect x="90" y="40" width="590" height="232" rx="10" class="soc"/><text x="104" y="62" class="tb">SoC (một con chip): Allwinner H3</text><path d="M355,72 L355,66 L665,66 L665,72" class="ln"/><text x="510" y="60" text-anchor="middle" class="ts">dùng được ngay khi cấp nguồn</text><rect x="105" y="76" width="230" height="52" rx="4" class="fw"/><text x="220" y="100" text-anchor="middle" class="t">CPU</text><text x="220" y="116" text-anchor="middle" class="ts">4 nhân Cortex-A7</text><rect x="355" y="76" width="150" height="52" rx="4" class="memry"/><text x="430" y="100" text-anchor="middle" class="t">BootROM</text><text x="430" y="116" text-anchor="middle" class="ts">32 KiB, chỉ đọc</text><rect x="520" y="76" width="145" height="52" rx="4" class="memry"/><text x="592.5" y="100" text-anchor="middle" class="t">SRAM</text><text x="592.5" y="116" text-anchor="middle" class="ts">64 KiB</text><path d="M153,160 L593,160" class="bus"/><text x="600" y="158" class="ts">bus</text><text x="600" y="172" class="ts">trong chip</text><path d="M220,128 L220,160" class="ln"/><path d="M430,128 L430,160" class="ln"/><path d="M592,128 L592,160" class="ln"/><path d="M153.0,160 L153.0,190" class="ln"/><rect x="105" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="153" y="221" text-anchor="middle" class="t">DRAM ctrl</text><path d="M153.0,242 L153.0,314" class="ln"/><rect x="105" y="314" width="96" height="56" rx="4" class="memry"/><text x="153" y="340" text-anchor="middle" class="t">chip DRAM</text><text x="153" y="356" text-anchor="middle" class="ts">2 × DDR3, 1 GiB</text><path d="M257.0,160 L257.0,190" class="ln"/><rect x="209" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="257" y="221" text-anchor="middle" class="t">MMC ctrl</text><path d="M257.0,242 L257.0,314" class="ln"/><rect x="209" y="314" width="96" height="56" rx="4" class="part"/><text x="257" y="340" text-anchor="middle" class="t">khe thẻ SD</text><text x="257" y="356" text-anchor="middle" class="ts">chứa phần mềm</text><path d="M361.0,160 L361.0,190" class="ln"/><rect x="313" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="361" y="221" text-anchor="middle" class="t">UART</text><path d="M361.0,242 L361.0,314" class="ln"/><rect x="313" y="314" width="96" height="56" rx="4" class="part"/><text x="361" y="340" text-anchor="middle" class="t">chân serial</text><text x="361" y="356" text-anchor="middle" class="ts">“DEBUG”, UART0</text><path d="M465.0,160 L465.0,190" class="ln"/><rect x="417" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="465" y="221" text-anchor="middle" class="t">I2C</text><path d="M465.0,242 L465.0,314" class="ln"/><rect x="417" y="314" width="96" height="56" rx="4" class="part"/><text x="465" y="340" text-anchor="middle" class="t">chip ổn áp</text><text x="465" y="356" text-anchor="middle" class="ts">điện áp CPU</text><path d="M593.0,160 L593.0,190" class="ln"/><rect x="521" y="190" width="144" height="52" rx="4" class="ctrl"/><text x="593" y="214" text-anchor="middle" class="t">controller khác</text><text x="593" y="230" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><path d="M593.0,242 L593.0,314" class="ln"/><rect x="521" y="314" width="144" height="56" rx="4" class="part"/><text x="593" y="340" text-anchor="middle" class="t">cổng cắm</text><text x="593" y="356" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><circle cx="153" cy="272" r="4" class="step"/><circle cx="257" cy="272" r="4" class="step"/><circle cx="361" cy="272" r="4" class="step"/><circle cx="465" cy="272" r="4" class="step"/><circle cx="593" cy="272" r="4" class="step"/><text x="34" y="304" text-anchor="middle" class="ts">chân chip</text><path d="M50,296 L146,275" class="ln" marker-end="url(#ah-board)"/><rect x="2" y="404" width="14" height="14" rx="3" class="fw"/><text x="22" y="415" class="ts">CPU</text><rect x="67.8" y="404" width="14" height="14" rx="3" class="memry"/><text x="87.8" y="415" class="ts">bộ nhớ</text><rect x="153.4" y="404" width="14" height="14" rx="3" class="ctrl"/><text x="173.4" y="415" class="ts">controller</text><rect x="265.4" y="404" width="14" height="14" rx="3" class="part"/><text x="285.4" y="415" class="ts">linh kiện khác trên board</text></svg><figcaption><span class="fig-num">Hình 1.1-2.</span> Một board nhúng dưới dạng khối: Orange Pi PC.</figcaption></figure>

- **SoC** (system on chip, hệ thống trên một chip): con chip chính, ở đây là Allwinner H3. Bên
  trong có CPU, một ít bộ nhớ và các controller.
- **CPU**: bốn nhân Arm Cortex-A7 ([`sun8i-h3.dtsi`](uboot:arch/arm/dts/sun8i-h3.dtsi#L74-L75)),
  phần chạy code. Cortex-A7 là CPU 32-bit, nên Orange Pi PC là một board 32-bit.
- **BootROM**: 32 KiB bộ nhớ chỉ đọc, chứa một chương trình do hãng làm chip viết. Đây là đoạn code
  đầu tiên CPU chạy.
- **SRAM** (static RAM, RAM tĩnh): 64 KiB RAM nằm trong SoC. SRAM dùng được ngay mà không cần khởi
  tạo, nên code chạy đầu tiên dùng nó để chứa dữ liệu và stack.
- **Bus trong chip**: nối CPU với mọi khối khác.
- **Controller** (bộ điều khiển): mỗi controller điều khiển một loại linh kiện bên ngoài SoC. DRAM
  controller điều khiển các chip DRAM, MMC (MultiMediaCard) controller điều khiển thẻ SD, UART
  (universal asynchronous receiver-transmitter) điều khiển các chân serial, còn I2C, một bus hai
  dây cho các chip nhỏ, nối tới chip ổn áp.
- **Linh kiện trên board**: 1 GiB DRAM (dynamic RAM, RAM động) gồm hai chip DDR3, khe thẻ SD, các
  chân serial, chip ổn áp và các cổng cắm.

DRAM nằm ngoài SoC, nên CPU chỉ dùng được nó sau khi DRAM controller đã được khởi tạo. CPU cũng
không chạy được code nằm trên thẻ SD, MMC controller phải copy code đó vào bộ nhớ trước. Phần còn
lại của mục này dựa trên hai điều đó.

### Mỗi khối có một chỗ trong dải địa chỉ

CPU không có dây riêng tới từng khối. Nó nhìn thấy một dải địa chỉ 32-bit, từ `0x00000000` tới
`0xffffffff`, và mỗi khối giữ một phần cố định trong dải đó, được chọn từ lúc thiết kế chip.
[Hình 1.1-3](#fig-addrmap) cho thấy các khối chính của Allwinner H3 nằm ở đâu.

<figure class="figure" id="fig-addrmap" data-fig="addrmap"><svg viewBox="0 0 770 400" role="img" aria-label="Vị trí các khối của Allwinner H3 trong dải địa chỉ"><defs><marker id="ah-addrmap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="160" width="100" height="60" rx="4" class="fw"/><text x="50" y="188" text-anchor="middle" class="t">CPU</text><text x="50" y="204" text-anchor="middle" class="ts">đọc, ghi</text><path d="M100,190 L140,190" class="ln" marker-end="url(#ah-addrmap)"/><path d="M150,24 L150,364" class="bus"/><text x="150" y="394" text-anchor="middle" class="ts">bus trong chip</text><text x="200" y="14" class="ts">dải địa chỉ CPU nhìn thấy</text><text x="480" y="30" class="ts mono">0xffffffff</text><rect x="200" y="24" width="270" height="40" rx="4" class="memry"/><text x="335" y="42" text-anchor="middle" class="t">BootROM</text><text x="335" y="58" text-anchor="middle" class="ts">32 KiB</text><text x="480" y="64" class="ts mono">0xffff0000</text><path d="M150,44.0 L198,44.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="44" r="4" class="step"/><rect x="200" y="96" width="270" height="90" rx="4" class="memry"/><text x="335" y="139" text-anchor="middle" class="t">cửa sổ DRAM</text><text x="335" y="155" text-anchor="middle" class="ts">→ DRAM controller → chip DDR3</text><text x="480" y="186" class="ts mono">0x40000000</text><path d="M150,141.0 L198,141.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="141" r="4" class="step"/><rect x="200" y="344" width="270" height="34" rx="4" class="memry"/><text x="335" y="366" text-anchor="middle" class="t">SRAM, 64 KiB</text><text x="480" y="378" class="ts mono">0x00000000</text><path d="M150,361.0 L198,361.0" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="361" r="4" class="step"/><text x="480" y="110" class="ts mono">0xbfffffff</text><text x="335" y="84" text-anchor="middle" class="ts">⋮</text><text x="335" y="205" text-anchor="middle" class="ts">⋮</text><rect x="200" y="214" width="270" height="112" rx="4" class="ctrl"/><text x="210" y="232" class="ts">thanh ghi của các controller</text><path d="M150,270 L198,270" class="ln" marker-end="url(#ah-addrmap)"/><circle cx="150" cy="270" r="4" class="step"/><rect x="212" y="240" width="246" height="24" rx="4" class="mem"/><text x="335" y="257" text-anchor="middle" class="ts">DRAM controller</text><text x="480" y="256" class="ts mono">0x01c62000</text><rect x="212" y="267" width="246" height="24" rx="4" class="mem"/><text x="335" y="284" text-anchor="middle" class="ts">UART</text><text x="480" y="283" class="ts mono">0x01c28000</text><rect x="212" y="294" width="246" height="24" rx="4" class="mem"/><text x="335" y="311" text-anchor="middle" class="ts">MMC controller</text><text x="480" y="310" class="ts mono">0x01c0f000</text><rect x="582" y="140" width="14" height="14" rx="3" class="memry"/><text x="602" y="151" class="tb">bộ nhớ</text><text x="602" y="169" class="ts">chứa dữ liệu</text><rect x="582" y="190" width="14" height="14" rx="3" class="ctrl"/><text x="602" y="201" class="tb">thanh ghi</text><text x="602" y="219" class="ts">cài đặt và lệnh</text></svg><figcaption><span class="fig-num">Hình 1.1-3.</span> Vị trí các khối của Allwinner H3 trong dải địa chỉ.</figcaption></figure>

CPU chỉ có hai cách để giao tiếp với một khối: đọc từ một địa chỉ, hoặc ghi vào một địa chỉ. CPU
đặt địa chỉ lên bus, và bus chuyển lần đọc hoặc ghi đó tới khối giữ địa chỉ ấy. Khối đó làm gì thì
tùy nó thuộc loại nào:

- Trong bộ nhớ (SRAM, DRAM và BootROM), mỗi địa chỉ chứa dữ liệu. Ghi thì lưu giá trị, đọc thì lấy
  lại giá trị đó.
- Trong một controller, mỗi địa chỉ là một thanh ghi (register). Giá trị ghi vào là một cài đặt
  hoặc một lệnh, còn đọc ra thì cho biết trạng thái của controller. Thanh ghi của mỗi controller
  nằm ở một địa chỉ cố định, ví dụ của UART là `0x01c28000`
  ([`sunxi-h3-h5.dtsi`](uboot:arch/arm/dts/sunxi-h3-h5.dtsi#L703)).

Vì vậy CPU không cần lệnh đặc biệt nào để điều khiển phần cứng. Gửi một ký tự ra UART nghĩa là ghi
ký tự đó vào một thanh ghi của UART, và phần lớn driver trong U-Boot được xây trên những lần đọc ghi
như vậy.

### Ví dụ: DRAM

DRAM controller giữ hai phần trong dải địa chỉ: các thanh ghi của nó từ `0x01c62000`
([`cpu_sun4i.h`](uboot:arch/arm/include/asm/arch-sunxi/cpu_sun4i.h#L119)) và cửa sổ DRAM,
`0x40000000`-`0xbfffffff`. [Hình 1.1-4](#fig-ramwrite) cho thấy một lần ghi vào mỗi phần.

<figure class="figure" id="fig-ramwrite" data-fig="ramwrite"><svg viewBox="0 0 770 216" role="img" aria-label="DRAM controller, được truy cập qua hai địa chỉ"><defs><marker id="ah-ramwrite" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="0" width="585" height="212" rx="10" class="soc"/><text x="14" y="22" class="tb">SoC (Allwinner H3)</text><rect x="15" y="74" width="100" height="96" rx="4" class="fw"/><text x="65" y="120" text-anchor="middle" class="t">CPU</text><text x="65" y="136" text-anchor="middle" class="ts">chạy code</text><path d="M150,46 L150,190" class="bus"/><text x="150" y="205" text-anchor="middle" class="ts">bus trong chip</text><rect x="320" y="34" width="250" height="166" rx="8" class="ctrl"/><text x="332" y="54" class="tb">DRAM controller</text><rect x="332" y="64" width="226" height="52" rx="4" class="mem"/><text x="445" y="88" text-anchor="middle" class="t">thanh ghi từ 0x01c62000</text><text x="445" y="104" text-anchor="middle" class="ts">cài đặt: loại chip, độ rộng bus</text><rect x="332" y="128" width="226" height="56" rx="4" class="mem"/><text x="445" y="154" text-anchor="middle" class="t">cửa sổ DRAM</text><text x="445" y="170" text-anchor="middle" class="ts">0x40000000 – 0xbfffffff</text><path d="M115,90 L330,90" class="ln" marker-end="url(#ah-ramwrite)"/><circle cx="150" cy="90" r="4" class="step"/><circle cx="170" cy="78" r="9" class="step"/><text x="170" y="82" text-anchor="middle" class="stept">1</text><text x="184" y="82" class="ts">ghi vào 0x01c62000</text><path d="M115,156 L330,156" class="ln" marker-end="url(#ah-ramwrite)"/><circle cx="150" cy="156" r="4" class="step"/><circle cx="170" cy="144" r="9" class="step"/><text x="170" y="148" text-anchor="middle" class="stept">2</text><text x="184" y="148" class="ts">ghi vào 0x42000000</text><rect x="625" y="120" width="145" height="72" rx="8" class="memry"/><text x="697.5" y="142" text-anchor="middle" class="tb">chip DDR3, 1 GiB</text><text x="697.5" y="162" text-anchor="middle" class="ts">lưu 0x12345678</text><text x="697.5" y="178" text-anchor="middle" class="ts">ở byte 0x02000000</text><path d="M558,156 L623,156" class="ln" marker-end="url(#ah-ramwrite)"/><path d="M558,80 L697,80 L697,118" class="ln dash" marker-end="url(#ah-ramwrite)"/><text x="592" y="72" class="ts">cách điều khiển các chip</text></svg><figcaption><span class="fig-num">Hình 1.1-4.</span> DRAM controller, được truy cập qua hai địa chỉ.</figcaption></figure>

1. SPL ghi cài đặt vào các thanh ghi của controller: loại chip, độ rộng bus và dung lượng
   ([`mctl_set_cr()`](uboot:arch/arm/mach-sunxi/dram_sunxi_dw.c#L385)). Trước đó controller không
   biết trên board có những chip nào, nên chưa dùng được DRAM.
2. Một chương trình ghi `0x12345678` vào `0x42000000`. Địa chỉ này nằm trong cửa sổ DRAM, nên bus
   chuyển lần ghi tới controller. Controller trừ đi địa chỉ đầu cửa sổ rồi lưu giá trị vào chip
   DDR3, ở byte `0x02000000`.

Cả hai đều là lệnh ghi bình thường. Chỉ có địa chỉ quyết định giá trị trở thành một cài đặt hay là
dữ liệu trong RAM. Board này có 1 GiB DRAM, nên chỉ `0x40000000`-`0x7fffffff` là có RAM phía sau. Ở
[Mục 1.3](/understanding-uboot/vi/intro/first-boot/) bạn sẽ tự tay làm một lần ghi giống lần thứ hai.

## Lúc cấp nguồn

Khi có điện, CPU lấy lệnh đầu tiên ở một địa chỉ cố định, gọi là reset vector. Trên Orange Pi PC,
địa chỉ đó là `0xffff0000`, đầu BootROM. [Hình 1.1-5](#fig-poweron) đi theo những gì xảy ra tiếp theo.

<figure class="figure" id="fig-poweron" data-fig="poweron"><svg viewBox="0 0 770 200" role="img" aria-label="Orange Pi PC lúc bật nguồn"><defs><marker id="ah-poweron" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="24" width="138" height="64" rx="4" class="note"/><text x="69" y="61" text-anchor="middle" class="t">Cấp nguồn</text><rect x="158" y="24" width="138" height="64" rx="8" class="fw"/><text x="227" y="42" text-anchor="middle" class="tb">CPU</text><text x="227" y="62" text-anchor="middle" class="ts">lệnh đầu tiên</text><text x="227" y="78" text-anchor="middle" class="ts">ở 0xffff0000</text><path d="M138,56 L156,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="316" y="24" width="138" height="64" rx="8" class="run"/><text x="385" y="42" text-anchor="middle" class="tb">BootROM</text><text x="385" y="62" text-anchor="middle" class="ts">chạy tại chỗ,</text><text x="385" y="78" text-anchor="middle" class="ts">từ ROM</text><path d="M296,56 L314,56" class="ln" marker-end="url(#ah-poweron)"/><text x="316" y="16" class="ta">đang chạy</text><rect x="474" y="24" width="138" height="64" rx="8" class="ctrl"/><text x="543" y="42" text-anchor="middle" class="tb">MMC controller</text><text x="543" y="62" text-anchor="middle" class="ts">đọc image boot</text><text x="543" y="78" text-anchor="middle" class="ts">từ thẻ SD</text><path d="M454,56 L472,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="632" y="24" width="138" height="64" rx="8" class="memry"/><text x="701" y="42" text-anchor="middle" class="tb">SRAM</text><text x="701" y="62" text-anchor="middle" class="ts">nhận bản copy</text><text x="701" y="78" text-anchor="middle" class="ts">của image, chạy nó</text><path d="M612,56 L630,56" class="ln" marker-end="url(#ah-poweron)"/><text x="0" y="128" class="ts">Ở thời điểm này:</text><rect x="0" y="140" width="182" height="48" rx="4" class="memry"/><text x="91" y="162" text-anchor="middle" class="t">BootROM</text><text x="91" y="178" text-anchor="middle" class="ts">dùng được, chạy tại chỗ</text><rect x="196" y="140" width="182" height="48" rx="4" class="memry"/><text x="287" y="162" text-anchor="middle" class="t">SRAM</text><text x="287" y="178" text-anchor="middle" class="ts">dùng được, 64 KiB</text><rect x="392" y="140" width="182" height="48" rx="4" class="note"/><text x="483" y="162" text-anchor="middle" class="t">DRAM</text><text x="483" y="178" text-anchor="middle" class="ts">chưa khởi tạo</text><rect x="588" y="140" width="182" height="48" rx="4" class="part"/><text x="679" y="162" text-anchor="middle" class="t">Thẻ SD</text><text x="679" y="178" text-anchor="middle" class="ts">chỉ chứa dữ liệu</text></svg><figcaption><span class="fig-num">Hình 1.1-5.</span> Orange Pi PC lúc bật nguồn.</figcaption></figure>

CPU chạy BootROM ngay trong ROM. Lúc này chỉ có SRAM là chứa thêm được thứ gì mới. DRAM chưa được
khởi tạo, còn code trên thẻ SD thì không chạy được. Vì vậy BootROM đọc một boot image nhỏ từ thẻ
qua MMC controller, copy nó vào SRAM rồi nhảy vào đó.

Nhiều board boot theo cách này. Bootloader được cất trong flash SPI NOR, hoặc ở đầu thẻ SD, eMMC
(một con chip hàn sẵn trên board, hoạt động như thẻ SD) hoặc flash NAND. CPU không chạy code trực
tiếp từ những chỗ này được, nên mẩu đầu tiên của bootloader được copy vào SRAM và phải vừa trong đó.

## BootROM, SPL và U-Boot

U-Boot giải quyết giới hạn kích thước bằng cách build thành hai bản: một SPL nhỏ vừa trong SRAM, và
U-Boot đầy đủ. [Hình 1.1-6](#fig-stages) vẽ cả chuỗi trên Orange Pi PC.

<div class="figure-side">

<figure class="figure" id="fig-stages" data-fig="stages"><svg viewBox="0 0 236 400" role="img" aria-label="Các stage khi Orange Pi PC boot"><defs><marker id="ah-stages" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="4" y="4" width="228" height="72" rx="8" class="rom"/><text x="118" y="26" text-anchor="middle" class="tb">BootROM</text><text x="118" y="46" text-anchor="middle" class="ts">lưu trong ROM của SoC</text><text x="118" y="62" text-anchor="middle" class="ts">chạy từ ROM</text><rect x="4" y="104" width="228" height="72" rx="8" class="ub"/><text x="118" y="126" text-anchor="middle" class="tb">U-Boot SPL</text><text x="118" y="146" text-anchor="middle" class="ts">lưu trên thẻ SD</text><text x="118" y="162" text-anchor="middle" class="ts">chạy từ SRAM</text><path d="M118,76 L118,102" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="204" width="228" height="72" rx="8" class="ub"/><text x="118" y="226" text-anchor="middle" class="tb">U-Boot</text><text x="118" y="246" text-anchor="middle" class="ts">lưu trên thẻ SD</text><text x="118" y="262" text-anchor="middle" class="ts">chạy từ DRAM</text><path d="M118,176 L118,202" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="304" width="228" height="72" rx="8" class="os"/><text x="118" y="326" text-anchor="middle" class="tb">Linux kernel</text><text x="118" y="346" text-anchor="middle" class="ts">trên thẻ SD hoặc qua mạng</text><text x="118" y="362" text-anchor="middle" class="ts">chạy từ DRAM</text><path d="M118,276 L118,302" class="ln" marker-end="url(#ah-stages)"/></svg><figcaption><span class="fig-num">Hình 1.1-6.</span> Các stage khi Orange Pi PC boot.</figcaption></figure>

- **BootROM**: thử lần lượt các nguồn boot, tìm một image hợp lệ rồi copy nó vào SRAM. Các hãng
  còn gọi nó là ROM code.
- **U-Boot SPL** (Secondary Program Loader): chạy từ SRAM. SPL khởi tạo DRAM controller, copy
  U-Boot từ thẻ SD vào DRAM rồi khởi động nó. Trên board này SPL phải nhỏ hơn 24 KiB.
- **U-Boot**: chạy từ DRAM, khoảng 530 KiB. U-Boot khởi tạo phần cứng còn lại, nạp kernel và
  device tree (DTB, một file mô tả phần cứng của board) vào DRAM rồi khởi động kernel.
- **Linux kernel**: chạy từ DRAM và nắm toàn bộ máy. Kernel mount root filesystem rồi chạy
  `init`, chương trình đầu tiên trong user space.

</div>

Tài liệu của U-Boot cũng nói lý do chia đôi như vậy: bản đầy đủ "may be too large to be loaded
directly by the Boot ROM" ([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L6-L7)). Bản U-Boot đầy
đủ được gọi là U-Boot proper để phân biệt với SPL. Boot log ở trên có cả hai: banner `U-Boot SPL`
trước, rồi tới banner của U-Boot proper.

[Hình 1.1-7](#fig-soc) đi lại các bước đó ngay trên chip, mỗi bước một khung.

<figure class="figure" id="fig-soc" data-fig="soc"><svg viewBox="0 0 770 544" role="img" aria-label="Orange Pi PC boot từng bước"><defs><marker id="ah-soc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><circle cx="12" cy="10" r="9" class="step"/><text x="12" y="14" text-anchor="middle" class="stept">1</text><text x="28" y="15" class="t">BootROM chạy, từ ROM: copy SPL từ thẻ SD vào SRAM.</text><rect x="10" y="30" width="440" height="120" rx="8" class="note"/><text x="20" y="48" class="ts">SoC (Allwinner H3)</text><rect x="25" y="76" width="110" height="40" rx="4" class="run"/><text x="80" y="101" text-anchor="middle" class="t">BootROM</text><text x="25" y="70" class="ta">đang chạy</text><rect x="165" y="38" width="270" height="56" rx="4" class="mem"/><text x="175" y="60" class="ts">SRAM</text><rect x="265" y="44" width="160" height="44" rx="4" class="ub"/><text x="345" y="71" text-anchor="middle" class="t">SPL</text><rect x="165" y="110" width="270" height="32" rx="4" class="mem"/><text x="300" y="131" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="30" width="286" height="48" rx="4" class="note"/><text x="490" y="50" class="ts">DRAM</text><text x="650" y="59" text-anchor="middle" class="ts">chưa dùng được</text><rect x="480" y="108" width="286" height="48" rx="4" class="mem"/><text x="490" y="137" class="ts">Thẻ SD</text><rect x="535" y="115" width="52" height="34" rx="4" class="ub"/><text x="561" y="137" text-anchor="middle" class="ts">SPL</text><rect x="593" y="115" width="70" height="34" rx="4" class="ub"/><text x="628" y="137" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="115" width="92" height="34" rx="4" class="os"/><text x="715" y="137" text-anchor="middle" class="ts">kernel, DTB</text><path d="M561,115 L561,94 L470,94 L470,66 L427,66" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="188" r="9" class="step"/><text x="12" y="192" text-anchor="middle" class="stept">2</text><text x="28" y="193" class="t">SPL chạy, từ SRAM: khởi tạo DRAM controller, rồi copy U-Boot vào DRAM.</text><rect x="10" y="208" width="440" height="120" rx="8" class="note"/><text x="20" y="226" class="ts">SoC (Allwinner H3)</text><rect x="25" y="254" width="110" height="40" rx="4" class="rom"/><text x="80" y="279" text-anchor="middle" class="t">BootROM</text><rect x="165" y="216" width="270" height="56" rx="4" class="mem"/><text x="175" y="238" class="ts">SRAM</text><rect x="265" y="222" width="160" height="44" rx="4" class="run"/><text x="345" y="249" text-anchor="middle" class="t">SPL</text><text x="175" y="258" class="ta">đang chạy</text><rect x="165" y="288" width="270" height="32" rx="4" class="mem"/><text x="300" y="309" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="208" width="286" height="48" rx="4" class="mem"/><text x="490" y="228" class="ts">DRAM</text><rect x="593" y="215" width="70" height="34" rx="4" class="ub"/><text x="628" y="237" text-anchor="middle" class="ts">U-Boot</text><rect x="480" y="286" width="286" height="48" rx="4" class="mem"/><text x="490" y="315" class="ts">Thẻ SD</text><rect x="535" y="293" width="52" height="34" rx="4" class="ub"/><text x="561" y="315" text-anchor="middle" class="ts">SPL</text><rect x="593" y="293" width="70" height="34" rx="4" class="ub"/><text x="628" y="315" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="293" width="92" height="34" rx="4" class="os"/><text x="715" y="315" text-anchor="middle" class="ts">kernel, DTB</text><path d="M345,266 L345,286" class="ln" marker-end="url(#ah-soc)"/><text x="355" y="282" class="ts">khởi tạo</text><path d="M628,293 L628,251" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="366" r="9" class="step"/><text x="12" y="370" text-anchor="middle" class="stept">3</text><text x="28" y="371" class="t">U-Boot chạy, từ DRAM: nạp kernel và DTB vào DRAM, rồi nhảy vào kernel.</text><rect x="10" y="386" width="440" height="120" rx="8" class="note"/><text x="20" y="404" class="ts">SoC (Allwinner H3)</text><rect x="25" y="432" width="110" height="40" rx="4" class="rom"/><text x="80" y="457" text-anchor="middle" class="t">BootROM</text><rect x="165" y="394" width="270" height="56" rx="4" class="mem"/><text x="175" y="416" class="ts">SRAM</text><rect x="265" y="400" width="160" height="44" rx="4" class="ub"/><text x="345" y="427" text-anchor="middle" class="t">SPL</text><rect x="165" y="466" width="270" height="32" rx="4" class="mem"/><text x="300" y="487" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="386" width="286" height="48" rx="4" class="mem"/><text x="490" y="406" class="ts">DRAM</text><rect x="593" y="393" width="70" height="34" rx="4" class="run"/><text x="628" y="415" text-anchor="middle" class="ts">U-Boot</text><text x="490" y="424" class="ta">đang chạy</text><rect x="669" y="393" width="92" height="34" rx="4" class="os"/><text x="715" y="415" text-anchor="middle" class="ts">kernel, DTB</text><rect x="480" y="464" width="286" height="48" rx="4" class="mem"/><text x="490" y="493" class="ts">Thẻ SD</text><rect x="535" y="471" width="52" height="34" rx="4" class="ub"/><text x="561" y="493" text-anchor="middle" class="ts">SPL</text><rect x="593" y="471" width="70" height="34" rx="4" class="ub"/><text x="628" y="493" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="471" width="92" height="34" rx="4" class="os"/><text x="715" y="493" text-anchor="middle" class="ts">kernel, DTB</text><path d="M715,471 L715,429" class="ln" marker-end="url(#ah-soc)"/><rect x="10" y="526" width="14" height="14" rx="3" class="ub"/><text x="30" y="537" class="ts">build từ mã nguồn U-Boot</text><rect x="214.4" y="526" width="14" height="14" rx="3" class="os"/><text x="234.4" y="537" class="ts">hệ điều hành</text></svg><figcaption><span class="fig-num">Hình 1.1-7.</span> Orange Pi PC boot từng bước.</figcaption></figure>

Bước 2 trong hình, khởi tạo DRAM, diễn ra như sau. Loại chip thì SPL biết sẵn từ lúc build, còn độ rộng bus và dung
lượng thì SPL tự dò bằng cách ghi vào RAM rồi kiểm tra giá trị đọc lại. Kết quả được ghi vào các
thanh ghi của DRAM controller
([`sunxi_dram_init()`](uboot:arch/arm/mach-sunxi/dram_sunxi_dw.c#L825)). Dòng `DRAM: 1024 MiB`
trong boot log là dung lượng SPL dò được ([`board.c`](uboot:board/sunxi/board.c#L655-L657)).
Mục 8.3 sẽ đi qua đoạn code này.

## BootROM tìm image thế nào

Trước khi nạp được gì, BootROM phải tìm ra một image. [Hình 1.1-8](#fig-bootrom) cho thấy Allwinner H3 tìm theo thứ
tự nào.

<figure class="figure" id="fig-bootrom" data-fig="bootrom"><svg viewBox="0 0 770 400" role="img" aria-label="BootROM của Allwinner H3 tìm image thế nào"><defs><marker id="ah-bootrom" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="60" y="6" width="180" height="34" rx="4" class="rom"/><text x="150" y="28" text-anchor="middle" class="t">Reset</text><path d="M150,40 L150,62" class="ln" marker-end="url(#ah-bootrom)"/><polygon points="40,88 64,64 236,64 260,88 236,112 64,112" class="mem"/><text x="150" y="86" text-anchor="middle" class="t">Thẻ SD</text><text x="150" y="102" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,88 L338,88" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="82" text-anchor="middle" class="ts">Có</text><rect x="340" y="68" width="170" height="40" rx="4" class="ub"/><text x="425" y="93" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,88 L568,88" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="68" width="130" height="40" rx="4" class="ub"/><text x="635" y="93" text-anchor="middle" class="ts">chạy nó</text><path d="M150,112 L150,134" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="128" class="ts">Không</text><polygon points="40,160 64,136 236,136 260,160 236,184 64,184" class="mem"/><text x="150" y="158" text-anchor="middle" class="t">NAND flash</text><text x="150" y="174" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,160 L338,160" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="154" text-anchor="middle" class="ts">Có</text><rect x="340" y="140" width="170" height="40" rx="4" class="ub"/><text x="425" y="165" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,160 L568,160" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="140" width="130" height="40" rx="4" class="ub"/><text x="635" y="165" text-anchor="middle" class="ts">chạy nó</text><path d="M150,184 L150,206" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="200" class="ts">Không</text><polygon points="40,232 64,208 236,208 260,232 236,256 64,256" class="mem"/><text x="150" y="230" text-anchor="middle" class="t">eMMC</text><text x="150" y="246" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,232 L338,232" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="226" text-anchor="middle" class="ts">Có</text><rect x="340" y="212" width="170" height="40" rx="4" class="ub"/><text x="425" y="237" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,232 L568,232" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="212" width="130" height="40" rx="4" class="ub"/><text x="635" y="237" text-anchor="middle" class="ts">chạy nó</text><path d="M150,256 L150,278" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="272" class="ts">Không</text><polygon points="40,304 64,280 236,280 260,304 236,328 64,328" class="mem"/><text x="150" y="302" text-anchor="middle" class="t">SPI NOR flash</text><text x="150" y="318" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,304 L338,304" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="298" text-anchor="middle" class="ts">Có</text><rect x="340" y="284" width="170" height="40" rx="4" class="ub"/><text x="425" y="309" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,304 L568,304" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="284" width="130" height="40" rx="4" class="ub"/><text x="635" y="309" text-anchor="middle" class="ts">chạy nó</text><path d="M150,328 L150,350" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="344" class="ts">Không</text><rect x="40" y="352" width="220" height="44" rx="4" class="note"/><text x="150" y="372" text-anchor="middle" class="t">FEL</text><text x="150" y="388" text-anchor="middle" class="ts">chờ máy tính nối qua USB</text></svg><figcaption><span class="fig-num">Hình 1.1-8.</span> BootROM của Allwinner H3 tìm image thế nào.</figcaption></figure>

Trên thẻ SD, BootROM tìm image ở vị trí 8 KiB tính từ đầu thẻ, và với Allwinner H3 thì tìm thêm ở
128 KiB ([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L128)). SPI NOR flash được thử sau
cùng ([`board.c`](uboot:arch/arm/mach-sunxi/board.c#L287-L289),
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L242-L245)). Một image hợp lệ bắt đầu bằng
header eGON có chứa checksum ([`sunxi_image.h`](uboot:include/sunxi_image.h#L35-L39)). Có những
SoC khác chọn nguồn boot theo các chân boot mode trên board, như AM62x của TI
([`am62x_sk.rst`](uboot:doc/board/ti/am62x_sk.rst#L272-L274)).

Nếu không nguồn nào có image hợp lệ, Allwinner H3 chuyển sang FEL, chế độ cứu hộ của chip. Khi đó một máy
tính cắm vào cổng USB có thể ghi code vào bộ nhớ rồi cho chạy
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L278-L283)). Board hỏng bootloader được cứu
lại theo cách đó.

## Mỗi tầng nằm ở đâu trong bộ nhớ

[Hình 1.1-9](#fig-memory) đi theo một lần boot Orange Pi PC qua các vùng bộ nhớ.

<figure class="figure" id="fig-memory" data-fig="memory"><svg viewBox="0 0 775 390" role="img" aria-label="Orange Pi PC: mỗi stage được nạp vào đâu"><defs><marker id="ah-memory" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="20" y="40" class="tb">Thẻ SD</text><rect x="20" y="50" width="150" height="210" rx="6" class="mem"/><rect x="30" y="62" width="130" height="40" rx="6" class="ub"/><text x="40" y="78" class="ts mono">8 KiB</text><text x="40" y="95" class="t">SPL</text><rect x="30" y="112" width="130" height="40" rx="6" class="ub"/><text x="40" y="128" class="ts mono">40 KiB</text><text x="40" y="145" class="t">u-boot.img</text><rect x="30" y="190" width="130" height="55" rx="6" class="os"/><text x="40" y="211" class="t">File của OS</text><text x="40" y="227" class="ts">kernel, DTB,</text><text x="40" y="240" class="ts">initramfs</text><rect x="260" y="62" width="170" height="40" rx="6" class="rom"/><text x="272" y="79" class="t">BootROM</text><text x="272" y="95" class="ts">trong chip, chạy trước</text><text x="260" y="182" class="tb">SRAM trong chip</text><rect x="260" y="192" width="170" height="118" rx="6" class="mem"/><rect x="270" y="202" width="150" height="40" rx="6" class="ub"/><text x="280" y="218" class="ts mono">0x00044000</text><text x="280" y="235" class="t">Code PSCI</text><rect x="270" y="258" width="150" height="40" rx="6" class="ub"/><text x="280" y="274" class="ts mono">0x00000060</text><text x="280" y="291" class="t">SPL</text><text x="520" y="40" class="tb">DRAM</text><text x="570" y="40" class="ts mono">0x40000000 – 0x7fffffff</text><rect x="520" y="50" width="210" height="290" rx="6" class="mem"/><rect x="530" y="60" width="190" height="40" rx="6" class="ub"/><text x="540" y="76" class="ts mono">0x7df88000</text><text x="540" y="93" class="t">U-Boot sau relocation</text><rect x="530" y="147" width="190" height="40" rx="6" class="ub"/><text x="540" y="163" class="ts mono">0x4a000000</text><text x="540" y="180" class="t">U-Boot do SPL nạp</text><rect x="530" y="230" width="190" height="30" rx="6" class="os"/><text x="540" y="250" class="ts mono">0x43400000</text><text x="640" y="250" class="t">initramfs</text><rect x="530" y="264" width="190" height="30" rx="6" class="os"/><text x="540" y="284" class="ts mono">0x43000000</text><text x="640" y="284" class="t">DTB</text><rect x="530" y="298" width="190" height="30" rx="6" class="os"/><text x="540" y="318" class="ts mono">0x42000000</text><text x="640" y="318" class="t">kernel</text><path d="M160,82 C215,82 215,278 268,278" class="ln" marker-end="url(#ah-memory)"/><circle cx="214" cy="180" r="9" class="step"/><text x="214" y="184" text-anchor="middle" class="stept">1</text><path d="M420,268 L518,215" class="ln" marker-end="url(#ah-memory)"/><circle cx="470" cy="241" r="9" class="step"/><text x="470" y="245" text-anchor="middle" class="stept">2</text><path d="M160,132 L528,167" class="ln" marker-end="url(#ah-memory)"/><circle cx="345" cy="150" r="9" class="step"/><text x="345" y="154" text-anchor="middle" class="stept">3</text><path d="M720,167 L748,167 L748,80 L722,80" class="ln dash" marker-end="url(#ah-memory)"/><circle cx="748" cy="123" r="9" class="step"/><text x="748" y="127" text-anchor="middle" class="stept">4</text><path d="M95,245 L95,372 L500,372 L500,279 L528,279" class="ln" marker-end="url(#ah-memory)"/><circle cx="300" cy="372" r="9" class="step"/><text x="300" y="376" text-anchor="middle" class="stept">5</text></svg><figcaption><span class="fig-num">Hình 1.1-9.</span> Orange Pi PC: mỗi stage được nạp vào đâu.<ol><li>BootROM copy SPL vào SRAM.</li><li>SPL khởi tạo DRAM controller.</li><li>SPL copy u-boot.img vào DRAM.</li><li>U-Boot tự chuyển lên đỉnh DRAM (relocation).</li><li>U-Boot nạp các file của OS rồi nhảy vào kernel.</li></ol></figcaption></figure>

SPL chạy từ SRAM, mọi thứ sau nó chạy từ DRAM. SPL nạp U-Boot vào đúng địa chỉ U-Boot được build
cho, `0x4a000000`. Sau đó U-Boot tự chuyển mình lên đỉnh DRAM
([`memory.rst`](uboot:doc/develop/memory.rst#L18-L24)). Bước này gọi là relocation, Mục 3.6 sẽ
giải thích. Kernel, device tree và initramfs (một root filesystem nhỏ nạp vào RAM) nằm ở phần thấp
của DRAM.

## Những cách boot khác

Không phải máy nào cũng có BootROM. Cách đơn giản nhất là đặt bootloader ngay ở reset vector, trong
một flash mà CPU chạy code trực tiếp được. `qemu_arm` trong lab chạy theo cách này, như
[Hình 1.1-10](#fig-reset) cho thấy.

<figure class="figure" id="fig-reset" data-fig="reset"><svg viewBox="0 0 770 300" role="img" aria-label="Trường hợp đơn giản: qemu_arm, U-Boot nằm trong flash tại reset vector"><defs><marker id="ah-reset" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="300" y="22" class="tb">qemu_arm</text><rect x="300" y="40" width="170" height="100" rx="4" class="mem"/><text x="385" y="88" text-anchor="middle" class="t">RAM, 1 GiB</text><text x="385" y="104" text-anchor="middle" class="ts">dùng được ngay</text><text x="205" y="48" class="ts mono">0x7fffffff</text><text x="205" y="140" class="ts mono">0x40000000</text><text x="385" y="172" text-anchor="middle" class="ts">⋮</text><rect x="300" y="190" width="170" height="92" rx="4" class="mem"/><text x="385" y="210" text-anchor="middle" class="ts">flash, 64 MiB</text><rect x="312" y="230" width="146" height="40" rx="4" class="ub"/><text x="385" y="255" text-anchor="middle" class="t">U-Boot</text><text x="205" y="198" class="ts mono">0x03ffffff</text><text x="205" y="282" class="ts mono">0x00000000</text><circle cx="458" cy="270" r="4" class="step"/><path d="M590,270 L466,270" class="ln" marker-end="url(#ah-reset)"/><text x="600" y="266" class="t">reset vector:</text><text x="600" y="284" class="ts">CPU bắt đầu ở đây</text></svg><figcaption><span class="fig-num">Hình 1.1-10.</span> Trường hợp đơn giản: qemu_arm, U-Boot nằm trong flash tại reset vector.</figcaption></figure>

Reset vector là địa chỉ 0, và flash ở đó chứa U-Boot, nên U-Boot chạy đầu tiên. Không có BootROM,
cũng không có SPL. Các board cũ dùng flash NOR boot theo kiểu này.

:::note[QEMU và board thật]
Trong QEMU, RAM dùng được ngay từ lúc cấp nguồn. Một board thật làm theo cách này phải khởi tạo RAM
trong lúc còn chạy từ flash, rồi mới copy bootloader vào RAM.
:::

[Hình 1.1-11](#fig-three) đặt ba chuỗi boot cạnh nhau: hai chuỗi trong lab và chuỗi của các chip Allwinner
64-bit.

<figure class="figure" id="fig-three" data-fig="three"><svg viewBox="0 0 770 250" role="img" aria-label="Ba chuỗi boot"><defs><marker id="ah-three" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="47" class="tb">qemu_arm</text><text x="0" y="63" class="ts">QEMU virt, 32-bit</text><text x="0" y="112" class="tb">Orange Pi PC</text><text x="0" y="128" class="ts">Allwinner H3, 32-bit</text><text x="0" y="177" class="tb">Allwinner 64-bit</text><text x="0" y="193" class="ts">A64, H5, H6, …</text><rect x="170" y="30" width="340" height="40" rx="6" class="note"/><text x="182" y="54" class="ts">QEMU đặt U-Boot vào flash, RAM dùng được ngay</text><rect x="530" y="30" width="100" height="40" rx="4" class="ub"/><text x="580" y="55" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="30" width="100" height="40" rx="4" class="os"/><text x="700" y="55" text-anchor="middle" class="t">Linux</text><path d="M630,50 L648,50" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="95" width="100" height="40" rx="4" class="rom"/><text x="220" y="120" text-anchor="middle" class="t">BootROM</text><rect x="290" y="95" width="100" height="40" rx="4" class="ub"/><text x="340" y="120" text-anchor="middle" class="t">SPL</text><rect x="530" y="95" width="100" height="40" rx="4" class="ub"/><text x="580" y="120" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="95" width="100" height="40" rx="4" class="os"/><text x="700" y="120" text-anchor="middle" class="t">Linux</text><path d="M270,115 L288,115" class="ln" marker-end="url(#ah-three)"/><path d="M390,115 L528,115" class="ln" marker-end="url(#ah-three)"/><path d="M630,115 L648,115" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="160" width="100" height="40" rx="4" class="rom"/><text x="220" y="185" text-anchor="middle" class="t">BootROM</text><rect x="290" y="160" width="100" height="40" rx="4" class="ub"/><text x="340" y="185" text-anchor="middle" class="t">SPL</text><path d="M270,180 L288,180" class="ln" marker-end="url(#ah-three)"/><rect x="410" y="160" width="100" height="40" rx="4" class="fw"/><text x="460" y="185" text-anchor="middle" class="t">TF-A BL31</text><path d="M390,180 L408,180" class="ln" marker-end="url(#ah-three)"/><rect x="530" y="160" width="100" height="40" rx="4" class="ub"/><text x="580" y="185" text-anchor="middle" class="t">U-Boot</text><path d="M510,180 L528,180" class="ln" marker-end="url(#ah-three)"/><rect x="650" y="160" width="100" height="40" rx="4" class="os"/><text x="700" y="185" text-anchor="middle" class="t">Linux</text><path d="M630,180 L648,180" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="222" width="14" height="14" rx="3" class="rom"/><text x="190" y="233" class="ts">ROM của hãng chip</text><rect x="316.2" y="222" width="14" height="14" rx="3" class="ub"/><text x="336.2" y="233" class="ts">build từ mã nguồn U-Boot</text><rect x="508.6" y="222" width="14" height="14" rx="3" class="fw"/><text x="528.6" y="233" class="ts">firmware khác</text><rect x="628.4" y="222" width="14" height="14" rx="3" class="os"/><text x="648.4" y="233" class="ts">hệ điều hành</text></svg><figcaption><span class="fig-num">Hình 1.1-11.</span> Ba chuỗi boot.</figcaption></figure>

Chuỗi 64-bit có thêm một tầng. SPL nạp thêm BL31, một phần của TF-A (Trusted Firmware-A), firmware
tham chiếu của Arm cho các chip Arm 64-bit, rồi BL31 khởi động U-Boot
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L38-L41),
[`spl.rst`](uboot:doc/develop/spl.rst#L114-L116)). Sách này chỉ dùng Arm 32-bit, và một trang
trong phụ lục cho biết những gì thay đổi trên chip 64-bit.

U-Boot còn có thể build thêm các tầng chạy trước SPL, gọi là TPL và VPL, nhưng ít board dùng
([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L9-L27)).

## U-Boot proper làm gì

Khi đã chạy từ DRAM, U-Boot proper là một chương trình hoàn chỉnh, bên dưới không có hệ điều hành
nào. [Hình 1.1-12](#fig-proper) cho thấy các phần chính của nó và ba cách nó khởi động một hệ điều hành.

<figure class="figure" id="fig-proper" data-fig="proper"><svg viewBox="0 0 770 265" role="img" aria-label="U-Boot proper gồm những gì"><defs><marker id="ah-proper" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="430" height="235" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot proper</text><rect x="25" y="50" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="73" text-anchor="middle" class="t">shell</text><text x="122.5" y="89" text-anchor="middle" class="ts">các command bạn gõ</text><rect x="235" y="50" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="73" text-anchor="middle" class="t">environment</text><text x="332.5" y="89" text-anchor="middle" class="ts">biến, cấu hình boot</text><rect x="25" y="115" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="138" text-anchor="middle" class="t">driver model</text><text x="122.5" y="154" text-anchor="middle" class="ts">lưu trữ, mạng, USB, video</text><rect x="235" y="115" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="138" text-anchor="middle" class="t">device tree</text><text x="332.5" y="154" text-anchor="middle" class="ts">phần cứng gồm những gì</text><rect x="25" y="185" width="405" height="50" rx="4" class="ub"/><text x="227.5" y="208" text-anchor="middle" class="t">autoboot</text><text x="227.5" y="224" text-anchor="middle" class="ts">đếm ngược rồi chạy lệnh boot</text><path d="M430,210 L480,210" class="ln"/><path d="M480,60 L480,210" class="ln"/><rect x="520" y="35" width="240" height="50" rx="4" class="os"/><text x="640" y="58" text-anchor="middle" class="t">FIT hoặc legacy image</text><text x="640" y="74" text-anchor="middle" class="ts">bootm</text><path d="M480,60 L518,60" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="110" width="240" height="50" rx="4" class="os"/><text x="640" y="133" text-anchor="middle" class="t">Image của Linux kernel</text><text x="640" y="149" text-anchor="middle" class="ts">booti, bootz</text><path d="M480,135 L518,135" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="185" width="240" height="50" rx="4" class="os"/><text x="640" y="208" text-anchor="middle" class="t">Ứng dụng UEFI</text><text x="640" y="224" text-anchor="middle" class="ts">bootefi: GRUB, Linux</text><path d="M480,210 L518,210" class="ln" marker-end="url(#ah-proper)"/></svg><figcaption><span class="fig-num">Hình 1.1-12.</span> U-Boot proper gồm những gì.</figcaption></figure>

Device tree cho biết board có phần cứng gì, còn driver model điều khiển phần cứng đó. Environment
chứa các biến, trong đó có lệnh dùng để boot board. Shell là dấu nhắc nơi bạn gõ lệnh. Nếu bạn
không gõ gì, autoboot đếm ngược rồi chạy lệnh boot.

U-Boot có thể khởi động thẳng một kernel image, hoặc khởi động một chương trình qua UEFI (Unified
Extensible Firmware Interface), giao diện firmware mà PC dùng. Phần UEFI trong U-Boot là phần mà
board nhúng cần ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L16-L23)), và đủ để chạy GRUB hoặc
Linux kernel ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L7-L11)). Chương 3 đi theo U-Boot từ
lúc reset tới dấu nhắc, còn Chương 7 nói về cách khởi động hệ điều hành.

## Sau khi kernel chạy

[Hình 1.1-13](#fig-after) so sánh bộ nhớ của Orange Pi PC trước và sau khi nhảy vào kernel.

<figure class="figure" id="fig-after" data-fig="after"><svg viewBox="0 0 770 300" role="img" aria-label="Orange Pi PC trước và sau khi Linux chạy"><defs><marker id="ah-after" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="210" y="22" text-anchor="middle" class="tb">khi U-Boot đang chạy</text><rect x="110" y="40" width="200" height="150" rx="4" class="mem"/><text x="120" y="58" class="ts">DRAM</text><rect x="110" y="220" width="200" height="60" rx="4" class="mem"/><text x="120" y="238" class="ts">SRAM A2</text><rect x="122" y="244" width="176" height="28" rx="4" class="ub"/><text x="210" y="263" text-anchor="middle" class="ts">Code PSCI</text><text x="600" y="22" text-anchor="middle" class="tb">khi Linux đã chạy</text><rect x="500" y="40" width="200" height="150" rx="4" class="mem"/><text x="510" y="58" class="ts">DRAM</text><rect x="500" y="220" width="200" height="60" rx="4" class="mem"/><text x="510" y="238" class="ts">SRAM A2</text><rect x="512" y="244" width="176" height="28" rx="4" class="ub"/><text x="600" y="263" text-anchor="middle" class="ts">Code PSCI</text><rect x="122" y="64" width="176" height="34" rx="4" class="ub"/><text x="210" y="86" text-anchor="middle" class="ts">U-Boot</text><rect x="122" y="146" width="176" height="34" rx="4" class="os"/><text x="210" y="168" text-anchor="middle" class="ts">kernel, DTB</text><rect x="512" y="64" width="176" height="116" rx="4" class="os"/><text x="600" y="120" text-anchor="middle" class="t">Linux</text><text x="600" y="136" text-anchor="middle" class="ts">dùng toàn bộ DRAM</text><text x="10" y="48" class="ts mono">0x7fffffff</text><text x="10" y="190" class="ts mono">0x40000000</text><text x="10" y="228" class="ts mono">0x00044000</text><path d="M312,115 L498,115" class="ln" marker-end="url(#ah-after)"/><text x="405" y="105" text-anchor="middle" class="ts">nhảy vào</text><text x="405" y="133" text-anchor="middle" class="ts">kernel</text><path d="M688,150 L745,150 L745,258 L690,258" class="ln dash" marker-end="url(#ah-after)"/><text x="738" y="203" text-anchor="end" class="ts">gọi để bật</text><text x="738" y="216" text-anchor="end" class="ts">các nhân CPU</text></svg><figcaption><span class="fig-num">Hình 1.1-13.</span> Orange Pi PC trước và sau khi Linux chạy.</figcaption></figure>

Linux nắm toàn bộ máy và dùng lại vùng nhớ mà U-Boot từng chạy. Chỉ một mẩu của U-Boot ở lại. Allwinner H3
không có TF-A, nên chính U-Boot cung cấp PSCI (Power State Coordination Interface), các lời gọi mà
Linux dùng để bật, tắt nhân CPU
([`psci_cpu_on()`](uboot:arch/arm/cpu/armv7/sunxi/psci.c#L297)). U-Boot để phần code đó lại
trong SRAM ở `0x00044000`. Một hệ điều hành khởi động qua UEFI cũng giữ lại một phần nhỏ của
U-Boot, là các runtime service ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L829-L836)).

## Một mã nguồn, nhiều board

[Hình 1.1-14](#fig-tree) cho thấy một cây mã nguồn phục vụ mọi board ra sao.

<figure class="figure" id="fig-tree" data-fig="tree"><svg viewBox="0 0 770 250" role="img" aria-label="Một cây mã nguồn, nhiều target"><defs><marker id="ah-tree" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="340" height="210" rx="4" class="mem"/><text x="20" y="38" class="ts">Cây mã nguồn U-Boot</text><rect x="25" y="50" width="310" height="56" rx="4" class="ub"/><text x="180" y="76" text-anchor="middle" class="t">code dùng chung</text><text x="180" y="92" text-anchor="middle" class="ts">boot flow, subsystem, driver</text><rect x="25" y="124" width="150" height="56" rx="4" class="mem"/><text x="100" y="150" text-anchor="middle" class="t">arch/</text><text x="100" y="166" text-anchor="middle" class="ts">12 kiến trúc</text><rect x="185" y="124" width="150" height="56" rx="4" class="mem"/><text x="260" y="150" text-anchor="middle" class="t">configs/</text><text x="260" y="166" text-anchor="middle" class="ts">1534 defconfig</text><path d="M350,125 L470,125" class="ln"/><text x="410" y="115" text-anchor="middle" class="ts">một defconfig</text><path d="M470,45 L470,205" class="ln"/><rect x="510" y="20" width="250" height="50" rx="4" class="ub"/><text x="635" y="43" text-anchor="middle" class="t">sandbox</text><text x="635" y="59" text-anchor="middle" class="ts">chạy như chương trình Linux</text><path d="M470,45 L508,45" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="100" width="250" height="50" rx="4" class="ub"/><text x="635" y="123" text-anchor="middle" class="t">qemu_arm</text><text x="635" y="139" text-anchor="middle" class="ts">QEMU virt, Arm 32-bit</text><path d="M470,125 L508,125" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="180" width="250" height="50" rx="4" class="ub"/><text x="635" y="203" text-anchor="middle" class="t">orangepi_pc</text><text x="635" y="219" text-anchor="middle" class="ts">SPL + U-Boot, Allwinner H3</text><path d="M470,205 L508,205" class="ln" marker-end="url(#ah-tree)"/></svg><figcaption><span class="fig-num">Hình 1.1-14.</span> Một cây mã nguồn, nhiều target.</figcaption></figure>

Cây mã nguồn v2026.10 có 12 thư mục kiến trúc trong `arch/` và 1.534 cấu hình board, gọi là
defconfig, trong `configs/`. Một board chủ yếu là một cấu hình của phần code dùng chung: quy trình
boot, các subsystem và phần lớn driver ở đâu cũng giống nhau. Nhờ vậy, những gì bạn học trên QEMU
và sandbox vẫn dùng được trên board thật. Chương 2 cho thấy một defconfig trở thành file binary
thế nào.

:::tip[Điểm chính]
- Bootloader khởi tạo phần cứng, copy kernel vào RAM rồi nhảy vào kernel.
- Trên nhiều SoC, CPU bắt đầu chạy trong BootROM, và BootROM chỉ nạp được một image nhỏ vào SRAM
  trong chip. Với U-Boot, image đó là SPL.
- SPL khởi tạo DRAM rồi nạp U-Boot proper, và U-Boot proper nạp rồi khởi động kernel.
- Khi Linux đã chạy, U-Boot gần như không còn gì trong bộ nhớ.
:::
