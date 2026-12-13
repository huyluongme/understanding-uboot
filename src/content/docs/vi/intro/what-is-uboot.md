---
draft: true
title: U-Boot là gì và nằm ở đâu
description: Một board nhúng boot thế nào, từ BootROM tới kernel, và U-Boot nằm ở chỗ nào trong đó.
post: "1.1"
uboot_version: v2026.10
sidebar:
  order: 1
---

Bài này trả lời hai câu hỏi: trên một board nhúng, từ lúc cấp nguồn tới lúc Linux kernel chạy thì
những gì chạy, và U-Boot nằm ở đâu trong chuỗi đó. Bài không cần biết trước gì về U-Boot và
không cần cài đặt gì.

## Bootloader làm gì

[Hình 1.1-1](#fig-role) tóm việc của bootloader thành ba bước giữa lúc cấp nguồn và lúc Linux chạy.

<figure class="figure" id="fig-role" data-fig="role"><svg viewBox="0 0 770 150" role="img" aria-label="Bootloader làm gì"><defs><marker id="ah-role" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="40" width="140" height="50" rx="4" class="note"/><text x="70" y="70" text-anchor="middle" class="t">Cấp nguồn</text><text x="70" y="112" text-anchor="middle" class="ts">CPU chạy từ</text><text x="70" y="128" text-anchor="middle" class="ts">reset vector</text><rect x="157" y="40" width="140" height="50" rx="4" class="ub"/><text x="227" y="63" text-anchor="middle" class="t">Khởi tạo</text><text x="227" y="79" text-anchor="middle" class="ts">phần cứng</text><text x="227" y="112" text-anchor="middle" class="ts">clock, DRAM,</text><text x="227" y="128" text-anchor="middle" class="ts">lưu trữ</text><path d="M140,65 L155,65" class="ln" marker-end="url(#ah-role)"/><circle cx="169" cy="40" r="9" class="step"/><text x="169" y="44" text-anchor="middle" class="stept">1</text><rect x="314" y="40" width="140" height="50" rx="4" class="ub"/><text x="384" y="63" text-anchor="middle" class="t">Copy kernel</text><text x="384" y="79" text-anchor="middle" class="ts">vào RAM</text><text x="384" y="112" text-anchor="middle" class="ts">từ thẻ SD,</text><text x="384" y="128" text-anchor="middle" class="ts">eMMC, mạng</text><path d="M297,65 L312,65" class="ln" marker-end="url(#ah-role)"/><circle cx="326" cy="40" r="9" class="step"/><text x="326" y="44" text-anchor="middle" class="stept">2</text><rect x="471" y="40" width="140" height="50" rx="4" class="ub"/><text x="541" y="63" text-anchor="middle" class="t">Nhảy vào</text><text x="541" y="79" text-anchor="middle" class="ts">kernel</text><text x="541" y="112" text-anchor="middle" class="ts">tới đầu</text><text x="541" y="128" text-anchor="middle" class="ts">kernel</text><path d="M454,65 L469,65" class="ln" marker-end="url(#ah-role)"/><circle cx="483" cy="40" r="9" class="step"/><text x="483" y="44" text-anchor="middle" class="stept">3</text><rect x="628" y="40" width="140" height="50" rx="4" class="os"/><text x="698" y="63" text-anchor="middle" class="t">Linux</text><text x="698" y="79" text-anchor="middle" class="ts">chạy</text><text x="698" y="112" text-anchor="middle" class="ts">nắm toàn bộ</text><text x="698" y="128" text-anchor="middle" class="ts">máy</text><path d="M611,65 L626,65" class="ln" marker-end="url(#ah-role)"/><path d="M157,26 L157,18 L611,18 L611,26" class="ln"/><text x="384" y="12" text-anchor="middle" class="ts">bootloader (U-Boot)</text></svg><figcaption><span class="fig-num">Hình 1.1-1.</span> Bootloader làm gì.</figcaption></figure>

Linux kernel không tự khởi động được. Khi bật board, CPU bắt đầu chạy ở một địa chỉ cố định, và
chương trình nằm ở đó phải khởi tạo phần cứng, copy kernel từ thiết bị lưu trữ vào RAM rồi nhảy vào
kernel. Chương trình đó là bootloader. Hầu hết bootloader còn có một shell, với các command để nạp
file, xem bộ nhớ và kiểm tra phần cứng.

U-Boot là bootloader trên phần lớn board nhúng. [README](uboot:README#L9-L13) của nó vẫn gọi nó là
một boot loader có thể "initialize and test the hardware or … download and run application code".
Nó bắt đầu là PPCBoot cho các board PowerPC, rồi thành ARMBoot ([README](uboot:README#L67-L82)). Tên
chính thức là "Das U-Boot" ([README](uboot:README#L89-L91)).

## U-Boot trông như thế nào

Đây là U-Boot khởi động trên Orange Pi PC, board mà bài này dùng làm ví dụ, rồi ba lệnh được gõ ở
prompt của nó. Những dòng lược bớt được đánh dấu `...`.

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

- Mấy dòng đầu là của SPL, phần nhỏ đầu tiên của U-Boot. Nó khởi tạo RAM (`DRAM: 1024 MiB`) rồi nạp
  phần còn lại của U-Boot từ thẻ SD. Các mục sau giải thích vì sao U-Boot gồm hai phần.
- Banner thứ hai là bản U-Boot đầy đủ. Nó liệt kê những gì tìm thấy: CPU, board, RAM, thẻ SD và
  mạng.
- `Hit any key to stop autoboot` đếm ngược. Nếu không ai bấm phím, U-Boot chạy tiếp và khởi động hệ
  điều hành. Bấm một phím thì được prompt, `=>`.
- Ở prompt bạn gõ lệnh, giống như trong một shell. `version` in ra phiên bản, `mmc info` mô tả thẻ
  SD, còn `help` giải thích một lệnh. Bài 1.3 thử nhiều lệnh hơn.

## Lab

Log ở trên không được lấy từ board thật. Handbook có một lab: U-Boot được build từ mã nguồn và chạy
ngay trên máy Linux của bạn, nên bạn thử được mọi thứ mà không cần phần cứng.
[Bài 1.2](/understanding-uboot/vi/intro/lab-setup/) dựng lab này. Lab có ba target:

- **sandbox**: U-Boot được build thành một chương trình Linux bình thường. Nó không cần gì thêm, và
  là chỗ nhanh nhất để thử lệnh và xem U-Boot hoạt động bên trong ra sao.
- **qemu_arm64**: U-Boot cho `virt`, một máy Arm 64-bit chỉ có trong QEMU. QEMU là một chương trình
  giả lập cả một máy tính (CPU, bộ nhớ và thiết bị) ngay trên PC của bạn. Target này dùng để theo
  quá trình boot từng bước, từ lệnh đầu tiên.
- **orangepi_pc**: U-Boot cho Orange Pi PC, chạy trong mô hình board đó của QEMU. Nó boot qua các
  stage giống board thật, và log ở trên lấy từ target này.

## Trên một board có gì

Trước khi theo dõi quá trình boot, nên biết trên một board có gì và CPU nói chuyện với từng phần ra
sao. [Hình 1.1-2](#fig-board) vẽ Orange Pi PC, board nhúng mà handbook dùng làm ví dụ, dưới dạng các khối. Phần lớn
board nhúng đều có dạng này, nên hình này cũng đúng với các board khác.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 520" role="img" aria-label="Một board nhúng dưới dạng khối: Orange Pi PC"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="2" y="2" width="766" height="386" rx="14" class="board"/><text x="16" y="24" class="tb">Board: Orange Pi PC</text><rect x="90" y="40" width="590" height="232" rx="10" class="soc"/><text x="104" y="62" class="tb">SoC (một con chip): Allwinner H3</text><path d="M355,72 L355,66 L665,66 L665,72" class="ln"/><text x="510" y="60" text-anchor="middle" class="ts">dùng được ngay khi cấp nguồn</text><rect x="105" y="76" width="230" height="52" rx="4" class="fw"/><text x="220" y="100" text-anchor="middle" class="t">CPU</text><text x="220" y="116" text-anchor="middle" class="ts">4 nhân Cortex-A7</text><rect x="355" y="76" width="150" height="52" rx="4" class="memry"/><text x="430" y="100" text-anchor="middle" class="t">BootROM</text><text x="430" y="116" text-anchor="middle" class="ts">32 KiB ở 0xffff0000</text><rect x="520" y="76" width="145" height="52" rx="4" class="memry"/><text x="592.5" y="100" text-anchor="middle" class="t">SRAM</text><text x="592.5" y="116" text-anchor="middle" class="ts">64 KiB ở 0x00000000</text><path d="M153,160 L593,160" class="bus"/><text x="600" y="158" class="ts">bus</text><text x="600" y="172" class="ts">trong chip</text><path d="M220,128 L220,160" class="ln"/><path d="M430,128 L430,160" class="ln"/><path d="M592,128 L592,160" class="ln"/><path d="M153.0,160 L153.0,190" class="ln"/><rect x="105" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="153" y="214" text-anchor="middle" class="t">DRAM ctrl</text><text x="153" y="230" text-anchor="middle" class="ts">0x01c62000</text><path d="M153.0,242 L153.0,314" class="ln"/><rect x="105" y="314" width="96" height="56" rx="4" class="memry"/><text x="153" y="340" text-anchor="middle" class="t">chip DRAM</text><text x="153" y="356" text-anchor="middle" class="ts">2 × DDR3, 1 GiB</text><path d="M257.0,160 L257.0,190" class="ln"/><rect x="209" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="257" y="214" text-anchor="middle" class="t">MMC ctrl</text><text x="257" y="230" text-anchor="middle" class="ts">0x01c0f000</text><path d="M257.0,242 L257.0,314" class="ln"/><rect x="209" y="314" width="96" height="56" rx="4" class="part"/><text x="257" y="340" text-anchor="middle" class="t">khe thẻ SD</text><text x="257" y="356" text-anchor="middle" class="ts">chứa phần mềm</text><path d="M361.0,160 L361.0,190" class="ln"/><rect x="313" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="361" y="214" text-anchor="middle" class="t">UART</text><text x="361" y="230" text-anchor="middle" class="ts">0x01c28000</text><path d="M361.0,242 L361.0,314" class="ln"/><rect x="313" y="314" width="96" height="56" rx="4" class="part"/><text x="361" y="340" text-anchor="middle" class="t">chân serial</text><text x="361" y="356" text-anchor="middle" class="ts">“DEBUG”, UART0</text><path d="M465.0,160 L465.0,190" class="ln"/><rect x="417" y="190" width="96" height="52" rx="4" class="ctrl"/><text x="465" y="214" text-anchor="middle" class="t">I2C</text><text x="465" y="230" text-anchor="middle" class="ts">0x01f02400</text><path d="M465.0,242 L465.0,314" class="ln"/><rect x="417" y="314" width="96" height="56" rx="4" class="part"/><text x="465" y="340" text-anchor="middle" class="t">chip ổn áp</text><text x="465" y="356" text-anchor="middle" class="ts">điện áp CPU</text><path d="M593.0,160 L593.0,190" class="ln"/><rect x="521" y="190" width="144" height="52" rx="4" class="ctrl"/><text x="593" y="214" text-anchor="middle" class="t">controller khác</text><text x="593" y="230" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><path d="M593.0,242 L593.0,314" class="ln"/><rect x="521" y="314" width="144" height="56" rx="4" class="part"/><text x="593" y="340" text-anchor="middle" class="t">cổng cắm</text><text x="593" y="356" text-anchor="middle" class="ts">USB, Ethernet, HDMI</text><circle cx="153" cy="272" r="4" class="step"/><circle cx="257" cy="272" r="4" class="step"/><circle cx="361" cy="272" r="4" class="step"/><circle cx="465" cy="272" r="4" class="step"/><circle cx="593" cy="272" r="4" class="step"/><text x="34" y="304" text-anchor="middle" class="ts">chân chip</text><path d="M50,296 L146,275" class="ln" marker-end="url(#ah-board)"/><text x="2" y="414" class="ts">dải địa chỉ CPU nhìn thấy (32-bit), không theo tỉ lệ</text><text x="768" y="414" text-anchor="end" class="ts mono">0xffffffff</text><rect x="2" y="422" width="766" height="32" rx="4" class="mem"/><rect x="2" y="422" width="90" height="32" rx="4" class="memry"/><text x="47" y="443" text-anchor="middle" class="ts">SRAM</text><text x="2" y="470" class="ts mono">0x00000000</text><rect x="132" y="422" width="150" height="32" rx="4" class="ctrl"/><text x="207" y="443" text-anchor="middle" class="ts">controller</text><text x="132" y="470" class="ts mono">0x01c00000</text><rect x="340" y="422" width="250" height="32" rx="4" class="memry"/><text x="465" y="443" text-anchor="middle" class="ts">DRAM, 1 GiB</text><text x="340" y="470" class="ts mono">0x40000000</text><rect x="668" y="422" width="100" height="32" rx="4" class="memry"/><text x="718" y="443" text-anchor="middle" class="ts">BootROM</text><text x="668" y="470" class="ts mono">0xffff0000</text><rect x="2" y="492" width="14" height="14" rx="3" class="fw"/><text x="22" y="503" class="ts">CPU</text><rect x="67.8" y="492" width="14" height="14" rx="3" class="memry"/><text x="87.8" y="503" class="ts">bộ nhớ</text><rect x="153.4" y="492" width="14" height="14" rx="3" class="ctrl"/><text x="173.4" y="503" class="ts">controller</text><rect x="265.4" y="492" width="14" height="14" rx="3" class="part"/><text x="285.4" y="503" class="ts">linh kiện khác trên board</text></svg><figcaption><span class="fig-num">Hình 1.1-2.</span> Một board nhúng dưới dạng khối: Orange Pi PC.</figcaption></figure>

Đi từ ngoài vào trong:

- **Board**: tấm mạch in, mọi con chip và cổng cắm được hàn lên đó. "Orange Pi PC" là tên của
  board.
- **SoC** (system on chip): con chip lớn nhất trên board. Đây là một con chip thật, bên trong chứa
  phần lõi của cả một máy tính: CPU, một ít bộ nhớ và rất nhiều controller. "Allwinner H3" là tên
  của SoC này.
- **CPU**: phần của SoC chạy code. Trong H3, CPU gồm bốn nhân Cortex-A7, một thiết kế CPU của Arm
  ([`sun8i-h3.dtsi`](uboot:arch/arm/dts/sun8i-h3.dtsi#L74-L75)). Vậy H3 không phải là CPU: CPU nằm
  bên trong H3.
- **BootROM và SRAM**: bộ nhớ bên trong SoC, dùng được ngay khi cấp nguồn. BootROM chứa chương trình
  do hãng chip viết sẵn: 32 KiB ở `0xffff0000`. Đây là gần cuối dải địa chỉ mà CPU 32-bit của H3 dùng
  được, dải này kết thúc ở `0xffffffff`. SRAM (static RAM) là bộ nhớ làm
  việc: 64 KiB ở địa chỉ 0, cộng thêm hai khối nhỏ hơn.
- **Bus trong chip**: nối CPU với mọi khối khác trong SoC. Mỗi khối có một địa chỉ, và CPU với tới
  nó giống hệt cách đọc bộ nhớ. Thanh ở cuối hình xếp các khối theo thứ tự địa chỉ, từ `0x00000000`
  tới `0xffffffff`. Ví dụ DRAM controller nằm ở `0x01c62000`
  ([`cpu_sun4i.h`](uboot:arch/arm/include/asm/arch-sunxi/cpu_sun4i.h#L119)).
- **Controller**: các khối điều khiển những linh kiện nằm ngoài chip, qua các chân của SoC. DRAM
  controller điều khiển chip DRAM, MMC (MultiMediaCard) controller điều khiển thẻ SD, UART
  (universal asynchronous receiver-transmitter) điều khiển console serial, còn I2C (bus hai dây cho
  các chip nhỏ) nói chuyện với chip ổn áp.
- **Linh kiện trên board**: hai chip DRAM (dynamic RAM) loại DDR3 làm bộ nhớ chính, tổng cộng 1 GiB,
  khe thẻ SD chứa phần mềm, các chân serial được ghi "DEBUG" trên board, chip ổn áp, và các cổng
  cắm.

Từ đó có hai điều mà phần còn lại của bài dựa vào. DRAM nằm ngoài SoC, nên CPU chỉ dùng được nó sau
khi DRAM controller đã được khởi tạo cho đúng loại chip đó. Và CPU không chạy code trực tiếp từ thẻ
SD được: MMC controller phải copy từng block của thẻ vào bộ nhớ trước. Phần 7 nói về
MMC controller và driver của nó.

[Hình 1.1-3](#fig-ramwrite) theo một lần ghi vào RAM trên Orange Pi PC: một chương trình chạy trên CPU ghi
giá trị `0x12345678` vào địa chỉ `0x42000000`.

<figure class="figure" id="fig-ramwrite" data-fig="ramwrite"><svg viewBox="0 0 770 230" role="img" aria-label="Một lần ghi vào RAM, từng bước"><defs><marker id="ah-ramwrite" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="10" width="170" height="78" rx="8" class="fw"/><text x="85" y="35" text-anchor="middle" class="tb">CPU</text><text x="85" y="55" text-anchor="middle" class="ts">ghi 0x12345678</text><text x="85" y="71" text-anchor="middle" class="ts">vào 0x42000000</text><rect x="200" y="10" width="170" height="78" rx="8" class="ctrl"/><text x="285" y="35" text-anchor="middle" class="tb">bus trong chip</text><text x="285" y="55" text-anchor="middle" class="ts">0x40000000 … 0xbfffffff</text><text x="285" y="71" text-anchor="middle" class="ts">→ DRAM controller</text><path d="M170,49 L198,49" class="ln" marker-end="url(#ah-ramwrite)"/><rect x="400" y="10" width="170" height="78" rx="8" class="ctrl"/><text x="485" y="35" text-anchor="middle" class="tb">DRAM controller</text><text x="485" y="55" text-anchor="middle" class="ts">0x42000000 − 0x40000000</text><text x="485" y="71" text-anchor="middle" class="ts">= 0x02000000</text><path d="M370,49 L398,49" class="ln" marker-end="url(#ah-ramwrite)"/><rect x="600" y="10" width="170" height="78" rx="8" class="memry"/><text x="685" y="35" text-anchor="middle" class="tb">2 chip DDR3</text><text x="685" y="55" text-anchor="middle" class="ts">byte 0x02000000</text><text x="685" y="71" text-anchor="middle" class="ts">cách đầu RAM 32 MiB</text><path d="M570,49 L598,49" class="ln" marker-end="url(#ah-ramwrite)"/><text x="770" y="142" text-anchor="end" class="ts">cửa sổ DRAM 2 GiB, không theo tỉ lệ</text><rect x="0" y="150" width="385" height="36" rx="4" class="memry"/><text x="192.5" y="173" text-anchor="middle" class="ts">1 GiB DRAM trên board này</text><rect x="385" y="150" width="385" height="36" rx="4" class="note"/><text x="577.5" y="173" text-anchor="middle" class="ts">không có DRAM phía sau các địa chỉ này</text><path d="M60,144 L60,150" class="ln"/><circle cx="60" cy="150" r="4" class="step"/><text x="52" y="142" class="ts mono">0x42000000</text><text x="0" y="204" class="ts mono">0x40000000</text><text x="385" y="204" text-anchor="middle" class="ts mono">0x80000000</text><text x="770" y="204" text-anchor="end" class="ts mono">0xbfffffff</text></svg><figcaption><span class="fig-num">Hình 1.1-3.</span> Một lần ghi vào RAM, từng bước.</figcaption></figure>

- CPU chỉ đặt địa chỉ lên bus. Nó không biết phía sau là RAM hay UART.
- Bus chuyển mọi địa chỉ từ `0x40000000` tới `0xbfffffff` tới DRAM controller. Đó là cửa sổ 2 GiB
  mà H3 dành cho DRAM.
- DRAM controller trừ đi địa chỉ đầu cửa sổ, nên `0x42000000` là byte `0x02000000` của RAM, cách đầu
  RAM 32 MiB. Sau đó nó điều khiển các chip DDR3 để lưu giá trị. Một lần đọc đi theo đúng đường đó
  theo chiều ngược lại.

Cửa sổ được cố định trong chip, còn lượng DRAM thì không. Orange Pi PC có 1 GiB, nên chỉ
`0x40000000`–`0x7fffffff` có RAM phía sau. Không ai báo dung lượng cho CPU cả. Bootloader đo nó trong
lúc khởi tạo DRAM controller, rồi sau đó báo cho Linux. Phần 8 nói cách làm, còn bài 1.3 sẽ tự tay ghi
vào RAM như thế này.

:::note[Ai đặt các địa chỉ này]
Hãng làm SoC cố định địa chỉ của từng khối khi thiết kế chip, và liệt kê chúng trong memory map của
datasheet. Khoảng trống giữa các khối không tốn gì: địa chỉ chỉ là một con số, chỗ nào không có khối
nào trả lời thì không có gì cả. Các vùng lớn và tròn số giúp bus đơn giản, và chừa chỗ cho board khác
lắp nhiều DRAM hơn hoặc cho khối mới ở đời chip sau. Board chỉ quyết định lắp bao nhiêu DRAM, còn phần
mềm biết các địa chỉ qua device tree, một file mô tả phần cứng của board (Phần 4).
:::

## Lúc bật nguồn: CPU bắt đầu ở đâu

Khi cấp nguồn, CPU lấy lệnh đầu tiên ở một địa chỉ cố định, gọi là reset vector. Trên Orange Pi PC,
địa chỉ đó là `0xffff0000`, chỗ bắt đầu của BootROM trong [Hình 1.1-2](#fig-board). [Hình 1.1-4](#fig-poweron)
theo những gì xảy ra tiếp theo.

<figure class="figure" id="fig-poweron" data-fig="poweron"><svg viewBox="0 0 770 200" role="img" aria-label="Orange Pi PC lúc bật nguồn"><defs><marker id="ah-poweron" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="24" width="138" height="64" rx="4" class="note"/><text x="69" y="61" text-anchor="middle" class="t">Cấp nguồn</text><rect x="158" y="24" width="138" height="64" rx="8" class="fw"/><text x="227" y="42" text-anchor="middle" class="tb">CPU</text><text x="227" y="62" text-anchor="middle" class="ts">lệnh đầu tiên</text><text x="227" y="78" text-anchor="middle" class="ts">ở 0xffff0000</text><path d="M138,56 L156,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="316" y="24" width="138" height="64" rx="8" class="run"/><text x="385" y="42" text-anchor="middle" class="tb">BootROM</text><text x="385" y="62" text-anchor="middle" class="ts">chạy tại chỗ,</text><text x="385" y="78" text-anchor="middle" class="ts">từ ROM</text><path d="M296,56 L314,56" class="ln" marker-end="url(#ah-poweron)"/><text x="316" y="16" class="ta">đang chạy</text><rect x="474" y="24" width="138" height="64" rx="8" class="ctrl"/><text x="543" y="42" text-anchor="middle" class="tb">MMC controller</text><text x="543" y="62" text-anchor="middle" class="ts">đọc image boot</text><text x="543" y="78" text-anchor="middle" class="ts">từ thẻ SD</text><path d="M454,56 L472,56" class="ln" marker-end="url(#ah-poweron)"/><rect x="632" y="24" width="138" height="64" rx="8" class="memry"/><text x="701" y="42" text-anchor="middle" class="tb">SRAM</text><text x="701" y="62" text-anchor="middle" class="ts">nhận bản copy</text><text x="701" y="78" text-anchor="middle" class="ts">của image, chạy nó</text><path d="M612,56 L630,56" class="ln" marker-end="url(#ah-poweron)"/><text x="0" y="128" class="ts">Ở thời điểm này:</text><rect x="0" y="140" width="182" height="48" rx="4" class="memry"/><text x="91" y="162" text-anchor="middle" class="t">BootROM</text><text x="91" y="178" text-anchor="middle" class="ts">dùng được, chạy tại chỗ</text><rect x="196" y="140" width="182" height="48" rx="4" class="memry"/><text x="287" y="162" text-anchor="middle" class="t">SRAM</text><text x="287" y="178" text-anchor="middle" class="ts">dùng được, 64 KiB</text><rect x="392" y="140" width="182" height="48" rx="4" class="note"/><text x="483" y="162" text-anchor="middle" class="t">DRAM</text><text x="483" y="178" text-anchor="middle" class="ts">chưa khởi tạo</text><rect x="588" y="140" width="182" height="48" rx="4" class="part"/><text x="679" y="162" text-anchor="middle" class="t">Thẻ SD</text><text x="679" y="178" text-anchor="middle" class="ts">chỉ chứa dữ liệu</text></svg><figcaption><span class="fig-num">Hình 1.1-4.</span> Orange Pi PC lúc bật nguồn.</figcaption></figure>

CPU chạy BootROM tại chỗ, ngay trong ROM. Lúc này BootROM chỉ có SRAM để
dùng: DRAM chưa được khởi tạo, còn thẻ SD thì CPU không chạy code trực tiếp từ đó được. Vì vậy
BootROM đọc một image boot nhỏ từ thẻ qua MMC controller, copy nó vào SRAM rồi nhảy vào đó.

Phần lớn board hiện nay boot theo cách này. Bootloader nằm trên một chip SPI NOR flash nhỏ, hoặc ở
đầu thẻ SD, eMMC (chip hàn sẵn trên board, hoạt động như thẻ SD) hay NAND flash. Hệ điều hành và file
của nó thường nằm ở chỗ khác, trên eMMC hay NAND dung lượng lớn hơn, giống ổ C, ổ D trên PC. H3 không
chạy code tại chỗ từ loại nào trong số này, nên BootROM copy phần đầu tiên của bootloader vào SRAM.
Phần đó phải vừa SRAM, vì vậy bootloader được chia thành nhiều stage. Phần 7 nói về cách U-Boot đọc thẻ SD
và eMMC.

## BootROM, SPL và U-Boot

Trên Orange Pi PC, bootloader là U-Boot, được build thành hai stage: một SPL nhỏ vừa SRAM, và bản
U-Boot đầy đủ. [Hình 1.1-5](#fig-stages) cho thấy cả chuỗi.

<div class="figure-side">

<figure class="figure" id="fig-stages" data-fig="stages"><svg viewBox="0 0 236 400" role="img" aria-label="Các stage khi Orange Pi PC boot"><defs><marker id="ah-stages" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="4" y="4" width="228" height="72" rx="8" class="rom"/><text x="118" y="26" text-anchor="middle" class="tb">BootROM</text><text x="118" y="46" text-anchor="middle" class="ts">lưu trong ROM của SoC</text><text x="118" y="62" text-anchor="middle" class="ts">chạy từ ROM</text><rect x="4" y="104" width="228" height="72" rx="8" class="ub"/><text x="118" y="126" text-anchor="middle" class="tb">U-Boot SPL</text><text x="118" y="146" text-anchor="middle" class="ts">lưu trên thẻ SD</text><text x="118" y="162" text-anchor="middle" class="ts">chạy từ SRAM</text><path d="M118,76 L118,102" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="204" width="228" height="72" rx="8" class="ub"/><text x="118" y="226" text-anchor="middle" class="tb">U-Boot</text><text x="118" y="246" text-anchor="middle" class="ts">lưu trên thẻ SD</text><text x="118" y="262" text-anchor="middle" class="ts">chạy từ DRAM</text><path d="M118,176 L118,202" class="ln" marker-end="url(#ah-stages)"/><rect x="4" y="304" width="228" height="72" rx="8" class="os"/><text x="118" y="326" text-anchor="middle" class="tb">Linux kernel</text><text x="118" y="346" text-anchor="middle" class="ts">trên thẻ SD hoặc qua mạng</text><text x="118" y="362" text-anchor="middle" class="ts">chạy từ DRAM</text><path d="M118,276 L118,302" class="ln" marker-end="url(#ah-stages)"/></svg><figcaption><span class="fig-num">Hình 1.1-5.</span> Các stage khi Orange Pi PC boot.</figcaption></figure>

- **BootROM** (hãng chip cũng gọi là "ROM code"): thử lần lượt các nguồn boot, tìm một image hợp lệ
  rồi copy nó vào SRAM. Lúc này DRAM chưa được khởi tạo, nên image phải vừa SRAM.
- **U-Boot SPL** (Secondary Program Loader): chạy từ SRAM. Khởi tạo DRAM controller, copy U-Boot từ
  thẻ SD vào DRAM rồi khởi động nó. Trên board này, SPL phải nhỏ hơn 24 KiB.
- **U-Boot**: chạy từ DRAM, khoảng 530 KiB. Khởi tạo phần cứng còn lại (mạng, USB…), nạp kernel và
  device tree (DTB, bản mô tả phần cứng của board) vào DRAM rồi khởi động kernel.
- **Linux kernel**: chạy từ DRAM và nắm toàn bộ máy. Bootloader không còn nữa. Kernel mount root
  filesystem rồi chạy `init`, chương trình đầu tiên trong user space.

</div>

Kích thước SRAM là lý do U-Boot bị tách làm hai: bản binary đầy đủ "may be too large to be loaded
directly by the Boot ROM" ([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L6-L7)). [Hình 1.1-6](#fig-soc) đi
lại các bước đó trên chính con chip, từng bước một.

<figure class="figure" id="fig-soc" data-fig="soc"><svg viewBox="0 0 770 516" role="img" aria-label="Orange Pi PC boot từng bước"><defs><marker id="ah-soc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><circle cx="12" cy="10" r="9" class="step"/><text x="12" y="14" text-anchor="middle" class="stept">1</text><text x="28" y="15" class="t">BootROM chạy, từ ROM: copy SPL từ thẻ SD vào SRAM.</text><rect x="10" y="30" width="440" height="120" rx="8" class="note"/><text x="20" y="48" class="ts">SoC (Allwinner H3)</text><rect x="25" y="76" width="110" height="40" rx="4" class="run"/><text x="80" y="101" text-anchor="middle" class="t">BootROM</text><text x="25" y="70" class="ta">đang chạy</text><rect x="165" y="38" width="270" height="56" rx="4" class="mem"/><text x="175" y="60" class="ts">SRAM</text><rect x="265" y="44" width="160" height="44" rx="4" class="ub"/><text x="345" y="71" text-anchor="middle" class="t">SPL</text><rect x="165" y="110" width="270" height="32" rx="4" class="mem"/><text x="300" y="131" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="30" width="286" height="48" rx="4" class="note"/><text x="490" y="50" class="ts">DRAM</text><text x="650" y="59" text-anchor="middle" class="ts">chưa dùng được</text><rect x="480" y="108" width="286" height="48" rx="4" class="mem"/><text x="490" y="137" class="ts">Thẻ SD</text><rect x="535" y="115" width="52" height="34" rx="4" class="ub"/><text x="561" y="137" text-anchor="middle" class="ts">SPL</text><rect x="593" y="115" width="70" height="34" rx="4" class="ub"/><text x="628" y="137" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="115" width="92" height="34" rx="4" class="os"/><text x="715" y="137" text-anchor="middle" class="ts">kernel, DTB</text><path d="M561,115 L561,94 L470,94 L470,66 L427,66" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="188" r="9" class="step"/><text x="12" y="192" text-anchor="middle" class="stept">2</text><text x="28" y="193" class="t">SPL chạy, từ SRAM: khởi tạo DRAM controller, rồi copy U-Boot vào DRAM.</text><rect x="10" y="208" width="440" height="120" rx="8" class="note"/><text x="20" y="226" class="ts">SoC (Allwinner H3)</text><rect x="25" y="254" width="110" height="40" rx="4" class="rom"/><text x="80" y="279" text-anchor="middle" class="t">BootROM</text><rect x="165" y="216" width="270" height="56" rx="4" class="mem"/><text x="175" y="238" class="ts">SRAM</text><rect x="265" y="222" width="160" height="44" rx="4" class="run"/><text x="345" y="249" text-anchor="middle" class="t">SPL</text><text x="175" y="258" class="ta">đang chạy</text><rect x="165" y="288" width="270" height="32" rx="4" class="mem"/><text x="300" y="309" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="208" width="286" height="48" rx="4" class="mem"/><text x="490" y="228" class="ts">DRAM</text><rect x="593" y="215" width="70" height="34" rx="4" class="ub"/><text x="628" y="237" text-anchor="middle" class="ts">U-Boot</text><rect x="480" y="286" width="286" height="48" rx="4" class="mem"/><text x="490" y="315" class="ts">Thẻ SD</text><rect x="535" y="293" width="52" height="34" rx="4" class="ub"/><text x="561" y="315" text-anchor="middle" class="ts">SPL</text><rect x="593" y="293" width="70" height="34" rx="4" class="ub"/><text x="628" y="315" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="293" width="92" height="34" rx="4" class="os"/><text x="715" y="315" text-anchor="middle" class="ts">kernel, DTB</text><path d="M345,266 L345,286" class="ln" marker-end="url(#ah-soc)"/><text x="355" y="282" class="ts">khởi tạo</text><path d="M628,293 L628,251" class="ln" marker-end="url(#ah-soc)"/><circle cx="12" cy="366" r="9" class="step"/><text x="12" y="370" text-anchor="middle" class="stept">3</text><text x="28" y="371" class="t">U-Boot chạy, từ DRAM: nạp kernel và DTB vào DRAM, rồi nhảy vào kernel.</text><rect x="10" y="386" width="440" height="120" rx="8" class="note"/><text x="20" y="404" class="ts">SoC (Allwinner H3)</text><rect x="25" y="432" width="110" height="40" rx="4" class="rom"/><text x="80" y="457" text-anchor="middle" class="t">BootROM</text><rect x="165" y="394" width="270" height="56" rx="4" class="mem"/><text x="175" y="416" class="ts">SRAM</text><rect x="265" y="400" width="160" height="44" rx="4" class="ub"/><text x="345" y="427" text-anchor="middle" class="t">SPL</text><rect x="165" y="466" width="270" height="32" rx="4" class="mem"/><text x="300" y="487" text-anchor="middle" class="ts">DRAM controller</text><rect x="480" y="386" width="286" height="48" rx="4" class="mem"/><text x="490" y="406" class="ts">DRAM</text><rect x="593" y="393" width="70" height="34" rx="4" class="run"/><text x="628" y="415" text-anchor="middle" class="ts">U-Boot</text><text x="490" y="424" class="ta">đang chạy</text><rect x="669" y="393" width="92" height="34" rx="4" class="os"/><text x="715" y="415" text-anchor="middle" class="ts">kernel, DTB</text><rect x="480" y="464" width="286" height="48" rx="4" class="mem"/><text x="490" y="493" class="ts">Thẻ SD</text><rect x="535" y="471" width="52" height="34" rx="4" class="ub"/><text x="561" y="493" text-anchor="middle" class="ts">SPL</text><rect x="593" y="471" width="70" height="34" rx="4" class="ub"/><text x="628" y="493" text-anchor="middle" class="ts">U-Boot</text><rect x="669" y="471" width="92" height="34" rx="4" class="os"/><text x="715" y="493" text-anchor="middle" class="ts">kernel, DTB</text><path d="M715,471 L715,429" class="ln" marker-end="url(#ah-soc)"/></svg><figcaption><span class="fig-num">Hình 1.1-6.</span> Orange Pi PC boot từng bước. Ở mỗi bước, ô ghi “đang chạy” là code mà CPU đang thực thi. Xanh dương: build từ U-Boot. Xanh lá: file của hệ điều hành.</figcaption></figure>

Log ở đầu bài cho thấy sự phân chia này: một banner `U-Boot SPL`, dòng
`DRAM: 1024 MiB`, rồi banner thứ hai của U-Boot proper, tên gọi bản U-Boot đầy đủ để phân biệt với SPL.

## BootROM tìm image thế nào

Khi BootROM chạy, việc đầu tiên là tìm một image để nạp. [Hình 1.1-7](#fig-bootrom) cho thấy thứ tự H3
tìm.

<figure class="figure" id="fig-bootrom" data-fig="bootrom"><svg viewBox="0 0 770 400" role="img" aria-label="BootROM của H3 tìm image thế nào"><defs><marker id="ah-bootrom" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="60" y="6" width="180" height="34" rx="4" class="rom"/><text x="150" y="28" text-anchor="middle" class="t">Reset</text><path d="M150,40 L150,62" class="ln" marker-end="url(#ah-bootrom)"/><polygon points="40,88 64,64 236,64 260,88 236,112 64,112" class="mem"/><text x="150" y="86" text-anchor="middle" class="t">Thẻ SD</text><text x="150" y="102" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,88 L338,88" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="82" text-anchor="middle" class="ts">Có</text><rect x="340" y="68" width="170" height="40" rx="4" class="ub"/><text x="425" y="93" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,88 L568,88" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="68" width="130" height="40" rx="4" class="ub"/><text x="635" y="93" text-anchor="middle" class="ts">chạy nó</text><path d="M150,112 L150,134" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="128" class="ts">Không</text><polygon points="40,160 64,136 236,136 260,160 236,184 64,184" class="mem"/><text x="150" y="158" text-anchor="middle" class="t">NAND flash</text><text x="150" y="174" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,160 L338,160" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="154" text-anchor="middle" class="ts">Có</text><rect x="340" y="140" width="170" height="40" rx="4" class="ub"/><text x="425" y="165" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,160 L568,160" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="140" width="130" height="40" rx="4" class="ub"/><text x="635" y="165" text-anchor="middle" class="ts">chạy nó</text><path d="M150,184 L150,206" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="200" class="ts">Không</text><polygon points="40,232 64,208 236,208 260,232 236,256 64,256" class="mem"/><text x="150" y="230" text-anchor="middle" class="t">eMMC</text><text x="150" y="246" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,232 L338,232" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="226" text-anchor="middle" class="ts">Có</text><rect x="340" y="212" width="170" height="40" rx="4" class="ub"/><text x="425" y="237" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,232 L568,232" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="212" width="130" height="40" rx="4" class="ub"/><text x="635" y="237" text-anchor="middle" class="ts">chạy nó</text><path d="M150,256 L150,278" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="272" class="ts">Không</text><polygon points="40,304 64,280 236,280 260,304 236,328 64,328" class="mem"/><text x="150" y="302" text-anchor="middle" class="t">SPI NOR flash</text><text x="150" y="318" text-anchor="middle" class="ts">có image hợp lệ?</text><path d="M260,304 L338,304" class="ln" marker-end="url(#ah-bootrom)"/><text x="299" y="298" text-anchor="middle" class="ts">Có</text><rect x="340" y="284" width="170" height="40" rx="4" class="ub"/><text x="425" y="309" text-anchor="middle" class="ts">copy vào SRAM</text><path d="M510,304 L568,304" class="ln" marker-end="url(#ah-bootrom)"/><rect x="570" y="284" width="130" height="40" rx="4" class="ub"/><text x="635" y="309" text-anchor="middle" class="ts">chạy nó</text><path d="M150,328 L150,350" class="ln" marker-end="url(#ah-bootrom)"/><text x="160" y="344" class="ts">Không</text><rect x="40" y="352" width="220" height="44" rx="4" class="note"/><text x="150" y="372" text-anchor="middle" class="t">FEL</text><text x="150" y="388" text-anchor="middle" class="ts">chờ máy tính nối qua USB</text></svg><figcaption><span class="fig-num">Hình 1.1-7.</span> BootROM của H3 tìm image thế nào. Allwinner H3. Trên thẻ SD và eMMC nó tìm ở 8 KiB, rồi ở 128 KiB. Image hợp lệ bắt đầu bằng header eGON có checksum đúng. Theo doc/board/allwinner/sunxi.rst và arch/arm/mach-sunxi/board.c.</figcaption></figure>

Thứ tự này lấy từ tài liệu của U-Boot cho dòng chip này
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L117-L128),
[`board.c`](uboot:arch/arm/mach-sunxi/board.c#L287-L289),
[`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L242-L245)). Image hợp lệ bắt đầu bằng header
eGON kèm checksum ([`sunxi_image.h`](uboot:include/sunxi_image.h#L35-L39)). Khi bật secure boot,
image còn phải có chữ ký hợp lệ. Có SoC khác chọn nguồn boot theo các chân boot mode trên board,
như AM62x của TI ([`am62x_sk.rst`](uboot:doc/board/ti/am62x_sk.rst#L272-L274)).

FEL, ở cuối lưu đồ, là chế độ recovery của Allwinner: máy tính nối qua cổng USB có thể ghi code vào
bộ nhớ rồi chạy nó ([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L278-L283)). Đây là cách cứu
một board có bootloader bị hỏng.

## Mỗi stage nằm ở đâu trong bộ nhớ

[Hình 1.1-8](#fig-memory) đi theo một lần boot của Orange Pi PC qua bộ nhớ.

<figure class="figure" id="fig-memory" data-fig="memory"><svg viewBox="0 0 775 390" role="img" aria-label="Orange Pi PC: mỗi stage được nạp vào đâu"><defs><marker id="ah-memory" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="20" y="40" class="tb">Thẻ SD</text><rect x="20" y="50" width="150" height="210" rx="6" class="mem"/><rect x="30" y="62" width="130" height="40" rx="6" class="ub"/><text x="40" y="78" class="ts mono">8 KiB</text><text x="40" y="95" class="t">SPL</text><rect x="30" y="112" width="130" height="40" rx="6" class="ub"/><text x="40" y="128" class="ts mono">40 KiB</text><text x="40" y="145" class="t">u-boot.img</text><rect x="30" y="190" width="130" height="55" rx="6" class="os"/><text x="40" y="211" class="t">File của OS</text><text x="40" y="227" class="ts">kernel, DTB,</text><text x="40" y="240" class="ts">initramfs</text><rect x="260" y="62" width="170" height="40" rx="6" class="rom"/><text x="272" y="79" class="t">BootROM</text><text x="272" y="95" class="ts">trong chip, chạy trước</text><text x="260" y="182" class="tb">SRAM trong chip</text><rect x="260" y="192" width="170" height="118" rx="6" class="mem"/><rect x="270" y="202" width="150" height="40" rx="6" class="ub"/><text x="280" y="218" class="ts mono">0x00044000</text><text x="280" y="235" class="t">Code PSCI</text><rect x="270" y="258" width="150" height="40" rx="6" class="ub"/><text x="280" y="274" class="ts mono">0x00000060</text><text x="280" y="291" class="t">SPL</text><text x="520" y="40" class="tb">DRAM</text><text x="570" y="40" class="ts mono">0x40000000 – 0x7fffffff</text><rect x="520" y="50" width="210" height="290" rx="6" class="mem"/><rect x="530" y="60" width="190" height="40" rx="6" class="ub"/><text x="540" y="76" class="ts mono">0x7df88000</text><text x="540" y="93" class="t">U-Boot sau relocation</text><rect x="530" y="147" width="190" height="40" rx="6" class="ub"/><text x="540" y="163" class="ts mono">0x4a000000</text><text x="540" y="180" class="t">U-Boot do SPL nạp</text><rect x="530" y="230" width="190" height="30" rx="6" class="os"/><text x="540" y="250" class="ts mono">0x43400000</text><text x="640" y="250" class="t">initramfs</text><rect x="530" y="264" width="190" height="30" rx="6" class="os"/><text x="540" y="284" class="ts mono">0x43000000</text><text x="640" y="284" class="t">DTB</text><rect x="530" y="298" width="190" height="30" rx="6" class="os"/><text x="540" y="318" class="ts mono">0x42000000</text><text x="640" y="318" class="t">kernel</text><path d="M160,82 C215,82 215,278 268,278" class="ln" marker-end="url(#ah-memory)"/><circle cx="214" cy="180" r="9" class="step"/><text x="214" y="184" text-anchor="middle" class="stept">1</text><path d="M420,268 L518,215" class="ln" marker-end="url(#ah-memory)"/><circle cx="470" cy="241" r="9" class="step"/><text x="470" y="245" text-anchor="middle" class="stept">2</text><path d="M160,132 L528,167" class="ln" marker-end="url(#ah-memory)"/><circle cx="345" cy="150" r="9" class="step"/><text x="345" y="154" text-anchor="middle" class="stept">3</text><path d="M720,167 L748,167 L748,80 L722,80" class="ln dash" marker-end="url(#ah-memory)"/><circle cx="748" cy="123" r="9" class="step"/><text x="748" y="127" text-anchor="middle" class="stept">4</text><path d="M95,245 L95,372 L500,372 L500,279 L528,279" class="ln" marker-end="url(#ah-memory)"/><circle cx="300" cy="372" r="9" class="step"/><text x="300" y="376" text-anchor="middle" class="stept">5</text></svg><figcaption><span class="fig-num">Hình 1.1-8.</span> Orange Pi PC: mỗi stage được nạp vào đâu. Địa chỉ lấy từ orangepi_pc_defconfig ở v2026.10. Hình không theo tỉ lệ.<ol><li>BootROM copy SPL vào SRAM.</li><li>SPL khởi tạo DRAM controller.</li><li>SPL copy u-boot.img vào DRAM.</li><li>U-Boot tự chuyển lên đỉnh DRAM (relocation).</li><li>U-Boot nạp các file của OS rồi nhảy vào kernel.</li></ol></figcaption></figure>

SPL chạy từ SRAM, còn mọi thứ sau nó chạy từ DRAM. SPL nạp U-Boot vào đúng địa chỉ mà U-Boot được
build để chạy, `0x4a000000`, rồi U-Boot tự chuyển lên đỉnh DRAM
([`memory.rst`](uboot:doc/develop/memory.rst#L18-L24)). Bước chuyển đó là relocation, chủ đề của bài
3.5. Kernel, DTB và initramfs (một root filesystem nhỏ được nạp vào RAM) được nạp vào phần thấp của
DRAM.

## Board không có BootROM, và các chuỗi boot khác

Không phải máy nào cũng boot qua BootROM. Loại đơn giản nhất đặt bootloader ngay tại reset vector.
`qemu_arm64` của lab là một máy như vậy. [Hình 1.1-9](#fig-reset) cho thấy nó boot thế nào.

<figure class="figure" id="fig-reset" data-fig="reset"><svg viewBox="0 0 770 300" role="img" aria-label="Trường hợp đơn giản: bootloader nằm trong flash tại reset vector"><defs><marker id="ah-reset" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="300" y="22" class="tb">qemu_arm64</text><rect x="300" y="40" width="170" height="100" rx="4" class="mem"/><text x="385" y="88" text-anchor="middle" class="t">RAM, 1 GiB</text><text x="385" y="104" text-anchor="middle" class="ts">dùng được ngay</text><text x="205" y="48" class="ts mono">0x7fffffff</text><text x="205" y="140" class="ts mono">0x40000000</text><text x="385" y="172" text-anchor="middle" class="ts">⋮</text><rect x="300" y="190" width="170" height="92" rx="4" class="mem"/><text x="385" y="210" text-anchor="middle" class="ts">flash, 64 MiB</text><rect x="312" y="230" width="146" height="40" rx="4" class="ub"/><text x="385" y="255" text-anchor="middle" class="t">U-Boot</text><text x="205" y="198" class="ts mono">0x03ffffff</text><text x="205" y="282" class="ts mono">0x00000000</text><circle cx="458" cy="270" r="4" class="step"/><path d="M590,270 L466,270" class="ln" marker-end="url(#ah-reset)"/><text x="600" y="266" class="t">reset vector:</text><text x="600" y="284" class="ts">CPU bắt đầu ở đây</text></svg><figcaption><span class="fig-num">Hình 1.1-9.</span> Trường hợp đơn giản: bootloader nằm trong flash tại reset vector. qemu_arm64 trong lab. Địa chỉ lấy từ memory map của QEMU. Hình không theo tỉ lệ.</figcaption></figure>

Ở đây reset vector là địa chỉ 0, và flash nằm ở đó với U-Boot bên trong, nên U-Boot chạy đầu tiên,
ngay từ flash. Không có BootROM, cũng không có SPL. Các board đời cũ làm vậy với NOR flash, loại flash
mà CPU chạy code trực tiếp được.

:::note[QEMU và board thật]
Trong QEMU, RAM dùng được ngay khi bật nguồn. Trên một board thật kiểu này, bootloader chạy từ
flash để khởi tạo RAM trước, rồi mới copy chính nó vào RAM.
:::

[Hình 1.1-10](#fig-three) xếp cạnh nhau ba chuỗi boot: hai chuỗi từ lab và một từ các board Allwinner
64-bit.

<figure class="figure" id="fig-three" data-fig="three"><svg viewBox="0 0 770 250" role="img" aria-label="Ba chuỗi boot"><defs><marker id="ah-three" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="47" class="tb">qemu_arm64</text><text x="0" y="63" class="ts">QEMU virt</text><text x="0" y="112" class="tb">Orange Pi PC</text><text x="0" y="128" class="ts">Allwinner H3, 32-bit</text><text x="0" y="177" class="tb">Allwinner 64-bit</text><text x="0" y="193" class="ts">A64, H5, H6, …</text><rect x="170" y="30" width="340" height="40" rx="6" class="note"/><text x="182" y="54" class="ts">QEMU đặt U-Boot vào flash, RAM dùng được ngay</text><rect x="530" y="30" width="100" height="40" rx="4" class="ub"/><text x="580" y="55" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="30" width="100" height="40" rx="4" class="os"/><text x="700" y="55" text-anchor="middle" class="t">Linux</text><path d="M630,50 L648,50" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="95" width="100" height="40" rx="4" class="rom"/><text x="220" y="120" text-anchor="middle" class="t">BootROM</text><rect x="290" y="95" width="100" height="40" rx="4" class="ub"/><text x="340" y="120" text-anchor="middle" class="t">SPL</text><rect x="530" y="95" width="100" height="40" rx="4" class="ub"/><text x="580" y="120" text-anchor="middle" class="t">U-Boot</text><rect x="650" y="95" width="100" height="40" rx="4" class="os"/><text x="700" y="120" text-anchor="middle" class="t">Linux</text><path d="M270,115 L288,115" class="ln" marker-end="url(#ah-three)"/><path d="M390,115 L528,115" class="ln" marker-end="url(#ah-three)"/><path d="M630,115 L648,115" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="160" width="100" height="40" rx="4" class="rom"/><text x="220" y="185" text-anchor="middle" class="t">BootROM</text><rect x="290" y="160" width="100" height="40" rx="4" class="ub"/><text x="340" y="185" text-anchor="middle" class="t">SPL</text><path d="M270,180 L288,180" class="ln" marker-end="url(#ah-three)"/><rect x="410" y="160" width="100" height="40" rx="4" class="fw"/><text x="460" y="185" text-anchor="middle" class="t">TF-A BL31</text><path d="M390,180 L408,180" class="ln" marker-end="url(#ah-three)"/><rect x="530" y="160" width="100" height="40" rx="4" class="ub"/><text x="580" y="185" text-anchor="middle" class="t">U-Boot</text><path d="M510,180 L528,180" class="ln" marker-end="url(#ah-three)"/><rect x="650" y="160" width="100" height="40" rx="4" class="os"/><text x="700" y="185" text-anchor="middle" class="t">Linux</text><path d="M630,180 L648,180" class="ln" marker-end="url(#ah-three)"/><rect x="170" y="222" width="14" height="14" rx="3" class="rom"/><text x="190" y="233" class="ts">ROM của hãng chip</text><rect x="316.2" y="222" width="14" height="14" rx="3" class="ub"/><text x="336.2" y="233" class="ts">build từ mã nguồn U-Boot</text><rect x="508.6" y="222" width="14" height="14" rx="3" class="fw"/><text x="528.6" y="233" class="ts">firmware khác</text><rect x="628.4" y="222" width="14" height="14" rx="3" class="os"/><text x="648.4" y="233" class="ts">hệ điều hành</text></svg><figcaption><span class="fig-num">Hình 1.1-10.</span> Ba chuỗi boot. Các cột xếp theo vai trò. Chỉ những ô màu xanh dương là từ cây mã nguồn U-Boot.</figcaption></figure>

`qemu_arm64` là trường hợp đơn giản, Orange Pi PC có các stage ở trên, còn các chip Allwinner
64-bit có thêm TF-A, giải thích ở cuối mục này. Lab chạy hai chuỗi đầu trong QEMU, vì QEMU cũng giả
lập được Orange Pi PC. Với board này, QEMU tự làm bước của BootROM. Chuỗi Allwinner 64-bit thì không
có trong lab.

Ngoài SPL, U-Boot còn có thể được build thành vài stage khác. [Hình 1.1-11](#fig-phases) liệt kê tất cả.

<figure class="figure" id="fig-phases" data-fig="phases"><svg viewBox="0 0 770 145" role="img" aria-label="Các phase mà U-Boot có thể được build thành"><defs><marker id="ah-phases" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="6" y="10" width="170" height="50" rx="4" class="note"/><text x="91" y="33" text-anchor="middle" class="t">TPL</text><text x="91" y="49" text-anchor="middle" class="ts">Tertiary Program Loader</text><rect x="202" y="10" width="170" height="50" rx="4" class="note"/><text x="287" y="33" text-anchor="middle" class="t">VPL</text><text x="287" y="49" text-anchor="middle" class="ts">Verifying Program Loader</text><path d="M176,35 L200,35" class="ln" marker-end="url(#ah-phases)"/><rect x="398" y="10" width="170" height="50" rx="4" class="ub"/><text x="483" y="33" text-anchor="middle" class="t">SPL</text><text x="483" y="49" text-anchor="middle" class="ts">Secondary Program Loader</text><path d="M372,35 L396,35" class="ln" marker-end="url(#ah-phases)"/><rect x="594" y="10" width="170" height="50" rx="4" class="ub"/><text x="679" y="33" text-anchor="middle" class="t">U-Boot proper</text><text x="679" y="49" text-anchor="middle" class="ts">bản U-Boot đầy đủ</text><path d="M568,35 L592,35" class="ln" marker-end="url(#ah-phases)"/><text x="91" y="82" text-anchor="middle" class="ts">khởi tạo rất sớm,</text><text x="91" y="98" text-anchor="middle" class="ts">nạp SPL</text><text x="287" y="82" text-anchor="middle" class="ts">chọn một trong</text><text x="287" y="98" text-anchor="middle" class="ts">nhiều bản SPL (A/B)</text><text x="483" y="82" text-anchor="middle" class="ts">khởi tạo DRAM,</text><text x="483" y="98" text-anchor="middle" class="ts">nạp U-Boot</text><text x="679" y="82" text-anchor="middle" class="ts">command line,</text><text x="679" y="98" text-anchor="middle" class="ts">logic boot</text><rect x="6" y="122" width="14" height="14" rx="3" class="note"/><text x="26" y="133" class="ts">tùy chọn, ít board dùng</text><rect x="203.8" y="122" width="14" height="14" rx="3" class="ub"/><text x="223.8" y="133" class="ts">build từ mã nguồn U-Boot</text></svg><figcaption><span class="fig-num">Hình 1.1-11.</span> Các phase mà U-Boot có thể được build thành. Theo doc/usage/spl_boot.rst. Orange Pi PC dùng SPL và U-Boot proper.</figcaption></figure>

SPL là một trong các phase mà U-Boot có thể được build thành
([`spl_boot.rst`](uboot:doc/usage/spl_boot.rst#L9-L27)). TPL (Tertiary Program Loader) và VPL
(Verifying Program Loader) là tùy chọn và ít board dùng. VPL dành cho A/B verified boot, tức giữ hai
bản phần mềm để một bản cập nhật lỗi có thể quay về bản kia.

Trên các chip Allwinner 64-bit, SPL còn nạp BL31 của Trusted Firmware-A (TF-A), phần mềm secure
tham chiếu cho Armv8-A. TF-A đặt tên image theo stage của boot loader, nên BL31 là "Boot Loader
stage 3-1"
([TF-A firmware design](https://tf-a.docs.trustedfirmware.org/en/latest/design/firmware-design.html)).
BL31 chạy trước rồi mới khởi động U-Boot, thứ mà TF-A gọi là BL33
([`sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst#L38-L41),
[`spl.rst`](uboot:doc/develop/spl.rst#L114-L116)). BL31 ở lại trong bộ nhớ sau khi boot và cung cấp
PSCI (Power State Coordination Interface, các lời gọi mà OS dùng để bật, tắt các nhân CPU). SPL lấy
BL31 và U-Boot từ cùng một FIT (Flattened Image Tree) image, định dạng của U-Boot gói nhiều image
vào một file. Vài SoC còn thêm vào đó firmware SCP, dành cho System Control Processor, một nhân quản
lý nhỏ ([`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L65-L96)). Bài 8.4 nói về việc
chuyển giao cho TF-A.

Trên RISC-V, SPL có thể khởi động OpenSBI, phần hiện thực SBI (Supervisor Binary Interface, các lời
gọi firmware mà một OS RISC-V dùng), rồi OpenSBI mới khởi động U-Boot
([`spl.rst`](uboot:doc/develop/spl.rst#L114-L119)).

## U-Boot proper làm gì

Khi đã chạy từ DRAM, U-Boot proper là một chương trình đầy đủ. [Hình 1.1-12](#fig-proper) cho thấy
các phần của nó và các cách nó khởi động OS.

<figure class="figure" id="fig-proper" data-fig="proper"><svg viewBox="0 0 770 265" role="img" aria-label="U-Boot proper gồm những gì"><defs><marker id="ah-proper" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="430" height="235" rx="4" class="mem"/><text x="20" y="38" class="ts">U-Boot proper</text><rect x="25" y="50" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="73" text-anchor="middle" class="t">shell</text><text x="122.5" y="89" text-anchor="middle" class="ts">các command bạn gõ</text><rect x="235" y="50" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="73" text-anchor="middle" class="t">environment</text><text x="332.5" y="89" text-anchor="middle" class="ts">biến, cấu hình boot</text><rect x="25" y="115" width="195" height="50" rx="4" class="ub"/><text x="122.5" y="138" text-anchor="middle" class="t">driver model</text><text x="122.5" y="154" text-anchor="middle" class="ts">lưu trữ, mạng, USB, video</text><rect x="235" y="115" width="195" height="50" rx="4" class="ub"/><text x="332.5" y="138" text-anchor="middle" class="t">device tree</text><text x="332.5" y="154" text-anchor="middle" class="ts">phần cứng gồm những gì</text><rect x="25" y="185" width="405" height="50" rx="4" class="ub"/><text x="227.5" y="208" text-anchor="middle" class="t">autoboot</text><text x="227.5" y="224" text-anchor="middle" class="ts">đếm ngược rồi chạy lệnh boot</text><path d="M430,210 L480,210" class="ln"/><path d="M480,60 L480,210" class="ln"/><rect x="520" y="35" width="240" height="50" rx="4" class="os"/><text x="640" y="58" text-anchor="middle" class="t">FIT hoặc legacy image</text><text x="640" y="74" text-anchor="middle" class="ts">bootm</text><path d="M480,60 L518,60" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="110" width="240" height="50" rx="4" class="os"/><text x="640" y="133" text-anchor="middle" class="t">Image của Linux kernel</text><text x="640" y="149" text-anchor="middle" class="ts">booti, bootz</text><path d="M480,135 L518,135" class="ln" marker-end="url(#ah-proper)"/><rect x="520" y="185" width="240" height="50" rx="4" class="os"/><text x="640" y="208" text-anchor="middle" class="t">Ứng dụng UEFI</text><text x="640" y="224" text-anchor="middle" class="ts">bootefi: GRUB, Linux</text><path d="M480,210 L518,210" class="ln" marker-end="url(#ah-proper)"/></svg><figcaption><span class="fig-num">Hình 1.1-12.</span> U-Boot proper gồm những gì. Các phần của U-Boot proper, và ba cách nó khởi động một OS.</figcaption></figure>

U-Boot proper chạy từ DRAM, không có OS nào bên dưới. Driver model điều khiển phần cứng, device tree
cho biết phần cứng gồm những gì, environment giữ cấu hình boot, còn shell là prompt để bạn gõ lệnh.
Nếu bạn không gõ gì, autoboot đếm ngược rồi chạy lệnh boot.

Với UEFI (Unified Extensible Firmware Interface, giao diện firmware mà PC dùng), U-Boot hiện thực
phần mà Embedded Base Boot Requirements (EBBR) yêu cầu
([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L16-L23)). Như vậy là đủ để chạy GRUB (GRand Unified
Bootloader) hoặc Linux kernel dưới dạng ứng dụng UEFI
([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L7-L11)). Mọi bản build U-Boot
trong lab đều bật tính năng này. Phần 3 đi theo U-Boot từ lúc reset tới prompt, còn Phần 7 nói về việc khởi
động OS.

## Còn lại gì khi OS đã chạy

Phần lớn U-Boot biến mất khi Linux chạy, nhưng không phải tất cả. [Hình 1.1-13](#fig-after) so sánh
bộ nhớ trước và sau khi nhảy vào kernel.

<figure class="figure" id="fig-after" data-fig="after"><svg viewBox="0 0 770 300" role="img" aria-label="Orange Pi PC trước và sau khi Linux chạy"><defs><marker id="ah-after" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="210" y="22" text-anchor="middle" class="tb">khi U-Boot đang chạy</text><rect x="110" y="40" width="200" height="150" rx="4" class="mem"/><text x="120" y="58" class="ts">DRAM</text><rect x="110" y="220" width="200" height="60" rx="4" class="mem"/><text x="120" y="238" class="ts">SRAM A2</text><rect x="122" y="244" width="176" height="28" rx="4" class="ub"/><text x="210" y="263" text-anchor="middle" class="ts">Code PSCI</text><text x="600" y="22" text-anchor="middle" class="tb">khi Linux đã chạy</text><rect x="500" y="40" width="200" height="150" rx="4" class="mem"/><text x="510" y="58" class="ts">DRAM</text><rect x="500" y="220" width="200" height="60" rx="4" class="mem"/><text x="510" y="238" class="ts">SRAM A2</text><rect x="512" y="244" width="176" height="28" rx="4" class="ub"/><text x="600" y="263" text-anchor="middle" class="ts">Code PSCI</text><rect x="122" y="64" width="176" height="34" rx="4" class="ub"/><text x="210" y="86" text-anchor="middle" class="ts">U-Boot</text><rect x="122" y="146" width="176" height="34" rx="4" class="os"/><text x="210" y="168" text-anchor="middle" class="ts">kernel, DTB</text><rect x="512" y="64" width="176" height="116" rx="4" class="os"/><text x="600" y="120" text-anchor="middle" class="t">Linux</text><text x="600" y="136" text-anchor="middle" class="ts">dùng toàn bộ DRAM</text><text x="10" y="48" class="ts mono">0x7fffffff</text><text x="10" y="190" class="ts mono">0x40000000</text><text x="10" y="228" class="ts mono">0x00044000</text><path d="M312,115 L498,115" class="ln" marker-end="url(#ah-after)"/><text x="405" y="105" text-anchor="middle" class="ts">nhảy vào</text><text x="405" y="133" text-anchor="middle" class="ts">kernel</text><path d="M688,150 L745,150 L745,258 L690,258" class="ln dash" marker-end="url(#ah-after)"/><text x="738" y="203" text-anchor="end" class="ts">gọi để bật</text><text x="738" y="216" text-anchor="end" class="ts">các nhân CPU</text></svg><figcaption><span class="fig-num">Hình 1.1-13.</span> Orange Pi PC trước và sau khi Linux chạy. Code PSCI trong SRAM là phần của U-Boot còn ở lại. Hình không theo tỉ lệ.</figcaption></figure>

Khi U-Boot nhảy vào kernel, Linux nắm toàn bộ máy và dùng lại vùng nhớ của U-Boot. Có hai thứ có thể
ở lại:

- **PSCI.** Kernel gọi nó để bật các nhân CPU
  ([`psci_cpu_on()`](uboot:arch/arm/cpu/armv7/sunxi/psci.c#L297)). Các board Allwinner 64-bit lấy
  PSCI từ TF-A. Orange Pi PC không có TF-A, nên U-Boot tự cung cấp (`CONFIG_ARMV7_PSCI=y`) và để
  lại đoạn code đó trong SRAM ở `CONFIG_ARMV7_SECURE_BASE=0x00044000`, cũng là chỗ H5 đặt BL31
  ([`SUNXI_BL31_BASE`](uboot:arch/arm/mach-sunxi/Kconfig#L267-L269)). Khi đoạn code buộc phải nằm
  trong DRAM, U-Boot đánh dấu vùng đó là reserved trong device tree đưa cho kernel và thêm node PSCI
  ([`psci_update_dt()`](uboot:arch/arm/cpu/armv7/virt-dt.c#L56-L69)).
- **UEFI runtime services.** Một OS khởi động qua UEFI sẽ gọi `ExitBootServices()`. Sau đó vùng nhớ
  của U-Boot được giải phóng, trừ phần mà runtime services cần, và OS vẫn gọi vào phần đó được
  ([`uefi.rst`](uboot:doc/develop/uefi/uefi.rst#L829-L836)).

## Một mã nguồn, rất nhiều target

[Hình 1.1-14](#fig-tree) cho thấy một cây mã nguồn phục vụ mọi board thế nào.

<figure class="figure" id="fig-tree" data-fig="tree"><svg viewBox="0 0 770 250" role="img" aria-label="Một cây mã nguồn, nhiều target"><defs><marker id="ah-tree" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="20" width="340" height="210" rx="4" class="mem"/><text x="20" y="38" class="ts">Cây mã nguồn U-Boot</text><rect x="25" y="50" width="310" height="56" rx="4" class="ub"/><text x="180" y="76" text-anchor="middle" class="t">code dùng chung</text><text x="180" y="92" text-anchor="middle" class="ts">boot flow, subsystem, driver</text><rect x="25" y="124" width="150" height="56" rx="4" class="mem"/><text x="100" y="150" text-anchor="middle" class="t">arch/</text><text x="100" y="166" text-anchor="middle" class="ts">12 kiến trúc</text><rect x="185" y="124" width="150" height="56" rx="4" class="mem"/><text x="260" y="150" text-anchor="middle" class="t">configs/</text><text x="260" y="166" text-anchor="middle" class="ts">1534 defconfig</text><path d="M350,125 L470,125" class="ln"/><text x="410" y="115" text-anchor="middle" class="ts">một defconfig</text><path d="M470,45 L470,205" class="ln"/><rect x="510" y="20" width="250" height="50" rx="4" class="ub"/><text x="635" y="43" text-anchor="middle" class="t">sandbox</text><text x="635" y="59" text-anchor="middle" class="ts">chạy như chương trình Linux</text><path d="M470,45 L508,45" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="100" width="250" height="50" rx="4" class="ub"/><text x="635" y="123" text-anchor="middle" class="t">qemu_arm64</text><text x="635" y="139" text-anchor="middle" class="ts">QEMU virt, Arm 64-bit</text><path d="M470,125 L508,125" class="ln" marker-end="url(#ah-tree)"/><rect x="510" y="180" width="250" height="50" rx="4" class="ub"/><text x="635" y="203" text-anchor="middle" class="t">orangepi_pc</text><text x="635" y="219" text-anchor="middle" class="ts">SPL + U-Boot cho H3</text><path d="M470,205 L508,205" class="ln" marker-end="url(#ah-tree)"/></svg><figcaption><span class="fig-num">Hình 1.1-14.</span> Một cây mã nguồn, nhiều target. Một board phần lớn chỉ là một cấu hình của code dùng chung. Số liệu ở v2026.10.</figcaption></figure>

Cây v2026.10 có 12 thư mục kiến trúc trong `arch/` (một trong số đó là `sandbox`, tức U-Boot build
thành chương trình Linux) và 1534 defconfig trong `configs/`, mỗi cái ứng với một board hoặc một
biến thể. Một board phần lớn chỉ là một cấu hình, chọn qua Kconfig (hệ thống cấu hình mà U-Boot dùng
chung với Linux kernel), còn quy trình boot và các subsystem thì dùng chung. Vì vậy những gì học
trên QEMU và sandbox dùng được khi chuyển sang board thật. Phần 2 nói về hệ thống build.

U-Boot ra bản mới khoảng ba tháng một lần, và phiên bản được đặt tên theo năm và tháng
([`release_cycle.rst`](uboot:doc/develop/release_cycle.rst#L9-L12),
[cách đánh số phiên bản](uboot:doc/develop/release_cycle.rst#L40-L45)). Handbook này theo v2026.10,
phát hành ngày 5 tháng 10 năm 2026, và mọi link mã nguồn đều trỏ tới tag đó.

:::tip[Điểm chính]
- Bootloader khởi tạo phần cứng, nạp kernel vào RAM rồi nhảy vào kernel.
- Trên phần lớn SoC, CPU bắt đầu chạy trong BootROM, và BootROM chỉ nạp được một image nhỏ vào SRAM
  trong chip. Với U-Boot, image đó là SPL.
- SPL khởi tạo DRAM rồi nạp U-Boot proper, rồi U-Boot proper nạp và khởi động kernel.
- Sau khi nhảy vào kernel, gần như không còn gì của U-Boot: code PSCI trên vài board 32-bit, và
  UEFI runtime services nếu OS được khởi động qua UEFI.
:::
