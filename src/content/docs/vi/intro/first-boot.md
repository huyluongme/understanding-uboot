---
title: "Boot lần đầu: đọc log và thử command"
description: Từng dòng trong boot log của qemu_arm nghĩa là gì, autoboot thử những gì, và một phiên làm việc đầu tiên ở prompt của U-Boot.
post: "1.3"
uboot_version: v2026.10
sidebar:
  order: 3
---

Mục này đọc boot log của `qemu_arm` từng dòng một, cho autoboot chạy một lần để xem nó thử những gì,
rồi dùng prompt để xem environment, các device và bộ nhớ. Bạn cần bản build `qemu_arm` từ [Mục
1.2](/understanding-uboot/vi/intro/lab-setup/).

## Boot log

Từ thư mục `u-boot/`, chạy `qemu_arm` như ở Mục 1.2 và bấm một phím trong lúc đếm ngược:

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

Mỗi dòng do một bước khởi động của U-Boot in ra. [Hình 1.3-1](#fig-log) liệt kê các bước theo thứ tự,
kèm dòng mà mỗi bước in ra và chỗ U-Boot đang chạy lúc đó.

<figure class="figure" id="fig-log" data-fig="log"><svg viewBox="0 0 770 518" role="img" aria-label="U-Boot làm gì trong lúc in boot log"><defs><marker id="ah-log" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="295" y="16" text-anchor="middle" class="ts">U-Boot</text><text x="466" y="16" class="ts">log hiện ra</text><rect x="160" y="30" width="270" height="30" rx="4" class="ub"/><text x="295" y="50" text-anchor="middle" class="t">in banner</text><path d="M430,45.0 L458,45.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="50" class="ts mono">U-Boot 2026.10 (...)</text><rect x="160" y="74" width="270" height="30" rx="4" class="ub"/><text x="295" y="94" text-anchor="middle" class="t">đọc dung lượng RAM</text><path d="M295.0,60 L295.0,72" class="ln" marker-end="url(#ah-log)"/><path d="M430,89.0 L458,89.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="94" class="ts mono">DRAM:  1 GiB</text><rect x="160" y="118" width="270" height="30" rx="4" class="run"/><text x="295" y="138" text-anchor="middle" class="t">tự copy mình lên gần đỉnh RAM</text><path d="M295.0,104 L295.0,116" class="ln" marker-end="url(#ah-log)"/><path d="M430,133.0 L458,133.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="138" class="ts">(không in gì)</text><rect x="160" y="162" width="270" height="30" rx="4" class="ub"/><text x="295" y="182" text-anchor="middle" class="t">dựng heap</text><path d="M295.0,148 L295.0,160" class="ln" marker-end="url(#ah-log)"/><path d="M430,177.0 L458,177.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="182" class="ts mono">using memory ... for malloc()</text><rect x="160" y="206" width="270" height="30" rx="4" class="ub"/><text x="295" y="226" text-anchor="middle" class="t">khởi động driver model</text><path d="M295.0,192 L295.0,204" class="ln" marker-end="url(#ah-log)"/><path d="M430,221.0 L458,221.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="226" class="ts mono">Core:  51 devices, 14 uclasses</text><rect x="160" y="250" width="270" height="30" rx="4" class="ub"/><text x="295" y="270" text-anchor="middle" class="t">dò flash</text><path d="M295.0,236 L295.0,248" class="ln" marker-end="url(#ah-log)"/><path d="M430,265.0 L458,265.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="270" class="ts mono">Flash: 64 MiB</text><rect x="160" y="294" width="270" height="30" rx="4" class="ub"/><text x="295" y="314" text-anchor="middle" class="t">nạp environment</text><path d="M295.0,280 L295.0,292" class="ln" marker-end="url(#ah-log)"/><path d="M430,309.0 L458,309.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="314" class="ts mono">*** Warning - bad CRC ...</text><rect x="160" y="338" width="270" height="30" rx="4" class="ub"/><text x="295" y="358" text-anchor="middle" class="t">dựng console</text><path d="M295.0,324 L295.0,336" class="ln" marker-end="url(#ah-log)"/><path d="M430,353.0 L458,353.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="358" class="ts mono">In: / Out: / Err:</text><rect x="160" y="382" width="270" height="30" rx="4" class="ub"/><text x="295" y="402" text-anchor="middle" class="t">khởi động USB</text><path d="M295.0,368 L295.0,380" class="ln" marker-end="url(#ah-log)"/><path d="M430,397.0 L458,397.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="402" class="ts mono">No USB controllers found</text><rect x="160" y="426" width="270" height="30" rx="4" class="ub"/><text x="295" y="446" text-anchor="middle" class="t">dò card mạng</text><path d="M295.0,412 L295.0,424" class="ln" marker-end="url(#ah-log)"/><path d="M430,441.0 L458,441.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="446" class="ts mono">Net:   eth0: virtio-net#32</text><rect x="160" y="470" width="270" height="30" rx="4" class="ub"/><text x="295" y="490" text-anchor="middle" class="t">đếm ngược bootdelay</text><path d="M295.0,456 L295.0,468" class="ln" marker-end="url(#ah-log)"/><path d="M430,485.0 L458,485.0" class="ln dash" marker-end="url(#ah-log)"/><text x="466" y="490" class="ts mono">Hit any key to stop autoboot</text><path d="M148,32 L140,32 L140,102 L148,102" class="ln"/><text x="132" y="71" text-anchor="end" class="ts">chạy từ flash</text><text x="132" y="137" text-anchor="end" class="ta">relocation</text><path d="M148,164 L140,164 L140,498 L148,498" class="ln"/><text x="132" y="335" text-anchor="end" class="ts">chạy từ RAM</text></svg><figcaption><span class="fig-num">Hình 1.3-1.</span> U-Boot làm gì trong lúc in boot log.</figcaption></figure>

Hai dòng đầu do U-Boot in ra khi còn chạy trong flash. Banner cho biết phiên bản và thời điểm
`u-boot.bin` của bạn được build. `DRAM:  1 GiB` là dung lượng RAM. Board thật biết con số này trong
lúc thiết lập DRAM controller, như SPL làm trên Orange Pi PC. Máy `virt` thì không cần thiết lập gì,
vì QEMU đã đặt sẵn một device tree ở đầu RAM và [code của
board](uboot:board/emulation/qemu-arm/qemu-arm.c#L120-L153) chỉ cần đọc dung lượng RAM từ device
tree này. Dung lượng là 1 GiB vì lệnh QEMU có `-m 1G`.

Sau đó U-Boot tự copy mình lên gần đỉnh RAM, bước relocation ở Mục 1.1. Bước này không in gì, và
mọi dòng sau nó đều do bản copy trong RAM in ra. Mục 3.6 giải thích cách copy.

`using memory ... for malloc()` cho biết vùng heap, phần bộ nhớ U-Boot cấp phát dần trong lúc chạy.
Heap kết thúc ở `0x7f6c6000`, chỗ bản copy của U-Boot bắt đầu. Phần lớn các board không in dòng
này. `qemu_arm` in nó vì cấu hình của nó bật thêm thông báo debug trong
[`dlmalloc.c`](uboot:common/dlmalloc.c#L11-L13), file cấp phát heap.

`Core:` đến từ driver model, phần của U-Boot quản lý phần cứng. Mỗi phần cứng mà U-Boot biết được
gọi là một device. Các device được xếp vào uclass theo chức năng, ví dụ cổng serial ở một uclass,
card mạng ở một uclass khác. `devicetree: board` nghĩa là device tree lấy từ code của board, mà ở
đây là từ QEMU. Orange Pi PC in `separate`, vì device tree của nó được build cùng U-Boot. Chương 4
nói về cả hai.

`Flash: 64 MiB` là NOR flash, gồm hai bank 32 MiB. Bank 1 ở `0x00000000` chứa `u-boot.bin`, bank 2 ở
`0x04000000` dành cho environment. Environment là tập biến lưu cấu hình của U-Boot mà bạn đã gặp ở
Mục 1.1. Vài dòng tiếp theo trong log có nhắc tới các biến này, còn phần [Environment](#environment)
bên dưới chỉ cách đọc và sửa chúng ở prompt.

Dòng `bad CRC` nói về environment, và Mục 1.2 đã giải thích vì sao CRC sai. Có một điểm khác với log
ở Mục 1.2. Trên màn hình chỉ có câu cảnh báo, không có chữ `Loading Environment from Flash...` đứng
trước. Lý do là U-Boot in chữ đó trước, đưa con trỏ về đầu dòng, rồi in câu cảnh báo đè lên. Khi lưu
log ra file thì không có gì bị đè, nên file vẫn giữ cả hai.

`In:`, `Out:` và `Err:` là các console device cho đầu vào, đầu ra và thông báo lỗi. Danh sách này
lấy từ các biến environment `stdin`, `stdout` và `stderr`. `usbkbd` là bàn phím USB, còn
`vidconsole` là màn hình. Với `-nographic` và không có USB, chỉ còn `serial` dùng được.

`No USB controllers found` do [code của board](uboot:board/emulation/qemu-arm/qemu-arm.c#L105-L118)
in ra. Code này khởi động USB để có thể dùng bàn phím USB. Lệnh QEMU không thêm USB controller
nào.

`Net:` liệt kê card mạng. Máy `virt` của QEMU mặc định có một card mạng virtio (virtio là một họ
thiết bị đơn giản làm riêng cho máy ảo), nối vào một mạng ảo nhỏ do QEMU tạo ra.

Phần đếm ngược chờ bạn bấm phím trong `bootdelay` giây, trên board này là hai giây. Nếu bạn bấm
phím, U-Boot dừng ở prompt. Nếu không, U-Boot chạy command lưu trong biến `bootcmd`.

## Autoboot làm gì

[Hình 1.3-2](#fig-autoboot) cho thấy chuyện gì xảy ra khi đếm ngược xong.

<figure class="figure" id="fig-autoboot" data-fig="autoboot"><svg viewBox="0 0 700 466" role="img" aria-label="Chuyện gì xảy ra khi đếm ngược xong"><defs><marker id="ah-autoboot" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="160" y="10" width="200" height="50" rx="4" class="ub"/><text x="260" y="33" text-anchor="middle" class="t">đếm ngược</text><text x="260" y="49" text-anchor="middle" class="ts">bootdelay = 2</text><path d="M260.0,60 L260.0,88" class="ln" marker-end="url(#ah-autoboot)"/><polygon points="160,115 185,90 335,90 360,115 335,140 185,140" class="mem"/><text x="260" y="120" text-anchor="middle" class="t">có phím bấm?</text><path d="M360,115 L468,115" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="108" text-anchor="middle" class="ts">có</text><rect x="470" y="90" width="170" height="50" rx="4" class="ub"/><text x="555" y="120" text-anchor="middle" class="t">prompt =&gt;</text><path d="M260.0,140 L260.0,168" class="ln" marker-end="url(#ah-autoboot)"/><text x="268" y="158" class="ts">không</text><rect x="160" y="170" width="200" height="50" rx="4" class="ub"/><text x="260" y="193" text-anchor="middle" class="t">chạy bootcmd</text><text x="260" y="209" text-anchor="middle" class="ts">bootflow scan -lb</text><path d="M260.0,220 L260.0,248" class="ln" marker-end="url(#ah-autoboot)"/><rect x="160" y="250" width="200" height="50" rx="4" class="ub"/><text x="260" y="273" text-anchor="middle" class="t">thử bootdev kế tiếp</text><text x="260" y="289" text-anchor="middle" class="ts">theo boot_targets</text><text x="374" y="280" class="ts mono">qfw, usb, scsi, virtio, nvme, dhcp</text><path d="M260.0,300 L260.0,328" class="ln" marker-end="url(#ah-autoboot)"/><polygon points="160,355 185,330 335,330 360,355 335,380 185,380" class="mem"/><text x="260" y="360" text-anchor="middle" class="t">tìm thấy OS?</text><path d="M360,355 L468,355" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="348" text-anchor="middle" class="ts">có</text><rect x="470" y="330" width="170" height="50" rx="4" class="os"/><text x="555" y="360" text-anchor="middle" class="t">boot OS</text><path d="M260.0,380 L260.0,408" class="ln" marker-end="url(#ah-autoboot)"/><text x="268" y="398" class="ts">không</text><polygon points="160,435 185,410 335,410 360,435 335,460 185,460" class="mem"/><text x="260" y="440" text-anchor="middle" class="t">còn bootdev?</text><path d="M160,435 L110,435 L110,275 L158,275" class="ln" marker-end="url(#ah-autoboot)"/><text x="102" y="360" text-anchor="end" class="ts">có</text><path d="M360,435 L468,435" class="ln" marker-end="url(#ah-autoboot)"/><text x="415" y="428" text-anchor="middle" class="ts">không</text><rect x="470" y="410" width="170" height="50" rx="4" class="ub"/><text x="555" y="440" text-anchor="middle" class="t">prompt =&gt;</text></svg><figcaption><span class="fig-num">Hình 1.3-2.</span> Chuyện gì xảy ra khi đếm ngược xong.</figcaption></figure>

Trong bản build này `bootcmd` là `bootflow scan -lb`, giá trị [mặc
định](uboot:boot/Kconfig#L2011-L2016) cho các board dùng standard boot. `bootflow scan` tìm một hệ
điều hành có thể boot, `-l` liệt kê những gì nó tìm thấy, còn `-b` boot cái đầu tiên chạy được
([`bootflow.rst`](uboot:doc/usage/cmd/bootflow.rst#L53-L68)).

Standard boot gọi mỗi nơi có thể chứa OS là một bootdev, ví dụ một ổ đĩa, một card mạng hay giao
diện firmware của QEMU. Còn cách boot từ một bootdev, ví dụ chạy một boot script hay một chương
trình EFI, gọi là bootmeth. Biến `boot_targets` quy định thứ tự thử các bootdev
([`overview.rst`](uboot:doc/develop/bootstd/overview.rst#L149-L159)):

```
=> printenv bootcmd boot_targets
bootcmd=bootflow scan -lb
boot_targets=qfw usb scsi virtio nvme dhcp
```

Chạy lại QEMU và để đếm ngược hết giờ:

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

Lần scan đi theo `boot_targets`:

1. Trước các bootdev, EFI boot manager tìm các mục boot lưu trong biến UEFI và không thấy mục nào.
   Ba dòng tiếp theo chỉ báo rằng máy này thiếu vài tính năng UEFI, không ảnh hưởng gì.
2. `qfw`: giao diện firmware của QEMU không có kernel, vì lệnh QEMU không có `-kernel`.
3. `usb`, `scsi`, `virtio` và `nvme` không tìm thấy ổ đĩa nào. Trong bốn bootdev này, chỉ SCSI in ra
   một dòng.
4. `dhcp`: U-Boot xin địa chỉ từ mạng của QEMU qua DHCP (Dynamic Host Configuration Protocol) và
   nhận `10.0.2.15`. Gói trả lời DHCP không nói phải boot file nào, nên U-Boot tự đặt tên file theo
   địa chỉ viết ở hệ hex (`0A00020F` là 10.0.2.15) rồi xin file đó qua TFTP (Trivial File Transfer
   Protocol). QEMU không có file nào để gửi, nên yêu cầu bị từ chối.

Hết bootdev mà không tìm thấy OS nào, U-Boot quay về prompt. Ở Mục 7.5, lần scan này sẽ tìm thấy
kernel.

## Command line

`=>` là prompt. Shell phía sau nó là hush, chạy giống một Bourne shell nhỏ, có biến, `if`, `for` và
`while` ([`cmdline.rst`](uboot:doc/usage/cmdline.rst#L29-L42)). Bản build này còn lưu lịch sử
lệnh (phím mũi tên lên, xuống) và dùng Tab để tự hoàn thành tên command. Ctrl-C dừng command đang
chạy.

`help` liệt kê cả 115 command của bản build này, tính cả alias, còn `help` kèm tên một command thì
giải thích command đó:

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

Số mặc định là hệ hex, có hay không có `0x` cũng được, nên `md 1000` đọc địa chỉ `0x1000`
([`cmdline.rst`](uboot:doc/usage/cmdline.rst#L64-L80)). Một vài command nhận số thập phân, và
phần help của chúng có ghi rõ.

## Environment

[Hình 1.3-3](#fig-env) cho thấy environment nằm ở những chỗ nào.

<figure class="figure" id="fig-env" data-fig="env"><svg viewBox="0 0 770 270" role="img" aria-label="Environment nằm ở đâu"><defs><marker id="ah-env" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="110" width="190" height="56" rx="4" class="memry"/><text x="95" y="136" text-anchor="middle" class="t">flash bank 2, 0x04000000</text><text x="95" y="152" text-anchor="middle" class="ts">bản đã lưu và CRC</text><path d="M190,138 L278,138" class="ln" marker-end="url(#ah-env)"/><text x="234" y="130" text-anchor="middle" class="ts">lúc khởi động</text><polygon points="280,138 305,113 405,113 430,138 405,163 305,163" class="mem"/><text x="355" y="143" text-anchor="middle" class="t">CRC đúng?</text><path d="M430,138 L518,138" class="ln" marker-end="url(#ah-env)"/><text x="474" y="131" text-anchor="middle" class="ts">có</text><rect x="520" y="100" width="240" height="76" rx="4" class="ub"/><text x="640" y="136" text-anchor="middle" class="t">RAM</text><text x="640" y="152" text-anchor="middle" class="ts">bản mà các command dùng</text><text x="700" y="196" text-anchor="middle" class="ts mono">printenv, setenv, $name</text><path d="M355,113 L355,72" class="ln" marker-end="url(#ah-env)"/><text x="363" y="96" class="ts">không</text><rect x="275" y="14" width="160" height="56" rx="4" class="ub"/><text x="355" y="40" text-anchor="middle" class="t">u-boot.bin</text><text x="355" y="56" text-anchor="middle" class="ts">environment mặc định</text><path d="M435,42 L640,42 L640,98" class="ln" marker-end="url(#ah-env)"/><path d="M560,176 L560,240 L95,240 L95,168" class="ln" marker-end="url(#ah-env)"/><text x="330" y="258" text-anchor="middle" class="tb">saveenv</text></svg><figcaption><span class="fig-num">Hình 1.3-3.</span> Environment nằm ở đâu.</figcaption></figure>

U-Boot làm việc với một bản copy của environment trong RAM. Lúc khởi động, U-Boot lấy bản copy này
từ flash bank 2 nếu CRC ở đó đúng, và từ environment mặc định build sẵn trong `u-boot.bin` nếu CRC
sai. `printenv`, `setenv` và mọi command khác đọc và sửa bản copy trong RAM. Chỉ có `saveenv` ghi
bản copy đó trở lại flash ([`environment.rst`](uboot:doc/usage/environment.rst#L6-L16)).

`printenv` in ra mọi biến:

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

Các biến đến từ ba nguồn. File [`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L13)
của board cung cấp các console device, các địa chỉ nạp file và `boot_targets`. Cấu hình build cung
cấp `bootcmd`, `bootdelay` và `preboot`. U-Boot tự đặt thêm vài biến trong lúc khởi động, như
`ethaddr` (địa chỉ MAC của card mạng) và `fdtcontroladdr` (địa chỉ của device tree mà U-Boot đang
dùng).

`setenv` đổi một biến, còn `$tên` đọc một biến. Đổi thời gian đếm ngược thành năm giây, lưu lại,
rồi khởi động lại U-Boot bằng `reset`:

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

Lần này không còn cảnh báo, và đếm ngược bắt đầu từ 5. `reset` khởi động lại U-Boot nhưng QEMU vẫn
chạy, nên flash vẫn giữ những gì `saveenv` đã ghi. Khi QEMU thoát, nội dung flash mất theo, và lần
chạy sau lại báo `bad CRC`. Lý do là lệnh QEMU ở Mục 1.2 không gắn file nào cho flash bank 2 để lưu
nội dung.

## Các device

`dm tree` in ra mọi device mà driver model biết, dưới dạng cây cha con (đã cắt bớt):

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

Mỗi hàng là một device, gồm uclass, số thứ tự trong uclass, driver điều khiển device và tên device
([`dm.rst`](uboot:doc/usage/cmd/dm.rst#L107-L126)). Phần sau dấu `@` trong tên là địa chỉ thanh ghi
của device, ví dụ `9000000` trong `pl011@9000000`. Các device trong boot log đều có trong danh sách
này. `pl011@9000000` là cổng serial, `flash@0` là flash, còn `virtio-net#32` là card mạng, nằm trên
bus PCI. Các bootdev và bootmeth mà autoboot đã thử cũng là device.

`[ + ]` đánh dấu device đã được khởi động. U-Boot chỉ khởi
động một device khi có thứ gì cần đến nó, nên cổng serial, flash và card mạng đã chạy, còn đồng hồ
thời gian thực (RTC, `pl031`) thì chưa.

`coninfo` cho biết console device nào thực sự có:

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

Không có `usbkbd` và `vidconsole`, nên đầu vào, đầu ra và thông báo lỗi đều đi qua `serial`.

## Bộ nhớ

[Hình 1.3-4](#fig-map) cho thấy dải địa chỉ của máy `virt`, vẽ theo cùng kiểu với sơ đồ của Allwinner H3
ở [Mục 1.1](/understanding-uboot/vi/intro/what-is-uboot/#fig-addrmap).

<figure class="figure" id="fig-map" data-fig="map"><svg viewBox="0 0 770 476" role="img" aria-label="Dải địa chỉ của máy virt"><defs><marker id="ah-map" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="250" y="10" width="270" height="206" rx="4" class="memry"/><text x="260" y="28" class="ts">RAM, 1 GiB</text><rect x="262" y="32" width="246" height="26" rx="4" class="ub"/><text x="385" y="50" text-anchor="middle" class="ts">U-Boot (bản copy)</text><rect x="262" y="60" width="246" height="26" rx="4" class="ub"/><text x="385" y="78" text-anchor="middle" class="ts">heap</text><rect x="262" y="88" width="246" height="84" rx="4" class="mem"/><text x="385" y="135" text-anchor="middle" class="ts">RAM trống</text><rect x="262" y="176" width="246" height="30" rx="4" class="mem"/><text x="385" y="196" text-anchor="middle" class="ts">device tree của QEMU</text><text x="530" y="18" class="ts mono">0x7fffffff</text><text x="530" y="58" class="ts mono">0x7f6c6000</text><text x="530" y="86" class="ts mono">0x7e686000</text><text x="530" y="142" class="ts mono">0x42000000</text><text x="530" y="214" class="ts mono">0x40000000</text><path d="M262,138 L508,138" class="ln dash"/><text x="385" y="234" text-anchor="middle" class="ts">⋮</text><rect x="250" y="242" width="270" height="142" rx="4" class="ctrl"/><text x="260" y="260" class="ts">thanh ghi thiết bị</text><rect x="262" y="266" width="246" height="21" rx="4" class="mem"/><text x="385" y="281.5" text-anchor="middle" class="ts">PCIe</text><text x="530" y="287" class="ts mono">0x10000000</text><rect x="262" y="289" width="246" height="21" rx="4" class="mem"/><text x="385" y="304.5" text-anchor="middle" class="ts">virtio</text><text x="530" y="310" class="ts mono">0x0a000000</text><rect x="262" y="312" width="246" height="21" rx="4" class="mem"/><text x="385" y="327.5" text-anchor="middle" class="ts">fw-cfg</text><text x="530" y="333" class="ts mono">0x09020000</text><rect x="262" y="335" width="246" height="21" rx="4" class="mem"/><text x="385" y="350.5" text-anchor="middle" class="ts">RTC (pl031)</text><text x="530" y="356" class="ts mono">0x09010000</text><rect x="262" y="358" width="246" height="21" rx="4" class="mem"/><text x="385" y="373.5" text-anchor="middle" class="ts">UART (pl011)</text><text x="530" y="379" class="ts mono">0x09000000</text><text x="385" y="400" text-anchor="middle" class="ts">⋮</text><rect x="250" y="406" width="270" height="32" rx="4" class="memry"/><text x="385" y="427" text-anchor="middle" class="ts">flash bank 2: environment</text><text x="530" y="438" class="ts mono">0x04000000</text><rect x="250" y="440" width="270" height="32" rx="4" class="memry"/><text x="385" y="461" text-anchor="middle" class="ts">flash bank 1: u-boot.bin</text><text x="530" y="472" class="ts mono">0x00000000</text><text x="10" y="134" class="t mono">mw.l 0x42000000</text><text x="10" y="152" class="ts">giá trị được giữ</text><path d="M150,138 L260,138" class="ln" marker-end="url(#ah-map)"/><text x="10" y="452" class="t mono">mw.l 0</text><text x="10" y="470" class="ts">không đổi gì</text><path d="M80,456 L248,456" class="ln" marker-end="url(#ah-map)"/></svg><figcaption><span class="fig-num">Hình 1.3-4.</span> Dải địa chỉ của máy virt.</figcaption></figure>

`md` (memory display) đọc bộ nhớ, còn `mw` (memory write) ghi bộ nhớ. Hậu tố sau dấu chấm chọn độ
rộng mỗi lần đọc hoặc ghi: `.b` là byte, `.w` là 16 bit, `.l` là 32 bit. Bắt đầu ở đầu RAM, nơi QEMU
đặt device tree. Đọc tám byte đầu tiên hai lần, một lần từng byte và một lần thành hai word 32 bit:

```
=> md.b 0x40000000 8
40000000: d0 0d fe ed 00 10 00 00                          ........
=> md.l 0x40000000 2
40000000: edfe0dd0 00001000                    ........
```

`md.b` hiện các byte theo thứ tự chúng nằm trong bộ nhớ. Device tree mở đầu bằng hai số 4 byte,
magic number và kích thước của tree, mỗi số được lưu với byte cao nhất đứng trước (big-endian). Đọc
theo cách đó, `d0 0d fe ed` là `0xd00dfeed`, còn `00 10 00 00` là `0x00100000`, một device tree dài
1 MiB.

`md.l` đọc cùng các byte đó, mỗi lần bốn byte, theo cách CPU đọc. CPU Arm ở đây là little-endian,
tức byte ở địa chỉ thấp nhất là byte thấp nhất của số. Vì vậy `d0` ở `0x40000000` nằm bên phải của
word, còn `ed` ở `0x40000003` nằm bên trái, thành `edfe0dd0`. Hai dòng đọc cùng một vùng nhớ, chỉ có
cách ghép byte thành số là khác nhau. Muốn đọc một số big-endian từ output của `md.l`, đảo ngược thứ
tự bốn byte trong word.

Giờ thử ghi một word, một lần vào RAM và một lần vào flash. Lần ghi vào RAM giống lần ghi ở Hình
1.1-4 trong Mục 1.1:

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

`md.b` cho thấy CPU lưu word này thế nào: `78 56 34 12`, byte thấp nhất đứng trước. Device tree ở
trên là big-endian vì định dạng device tree quy định như vậy và QEMU ghi nó theo quy định đó, không
liên quan tới CPU. Thứ tự byte do bên ghi dữ liệu quyết định. Word do CPU tự ghi là little-endian,
và `md.l` ghép các byte lại thành con số ban đầu.

Giá trị ghi vào RAM vẫn còn, còn flash thì không đổi. Muốn ghi flash phải gửi lệnh cho chip flash,
như `saveenv` đã làm ở trên. Một lần ghi thường không đổi được nội dung của nó. Bốn word ở
`0x00000000` là bốn lệnh đầu tiên CPU chạy sau reset, và Mục 3.2 sẽ đọc chúng.

`flinfo` cho thấy hai bank flash theo từng sector (đã cắt bớt):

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

`RO` đánh dấu sector bị chống ghi. Lúc khởi động, [driver
flash](uboot:drivers/mtd/cfi_flash.c#L2357-L2383) khóa các sector chứa U-Boot ở đầu bank 1 và hai
sector của environment ở đầu bank 2. Vì vậy `saveenv` in `Un-Protected 2 sectors` trước khi xóa hai
sector đó, và `Protected 2 sectors` sau khi ghi xong.

Để thoát, gõ `poweroff` hoặc bấm Ctrl-A rồi X. Cả hai đều dừng QEMU, và environment đã lưu cũng mất
theo.

## Trên board thật

Orange Pi PC ở Mục 1.2 chạy cùng code U-Boot, chỉ khác cấu hình. Đây là log của nó ở mục đó, đã cắt
bớt:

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

Phần lớn log này bạn đã đọc được. Banner, `DRAM:`, `Core:`, các dòng console, `Net:` và phần đếm
ngược có cùng nghĩa như trên `qemu_arm`. Bốn dòng đầu do SPL in ra, như Mục 1.1 đã nói, và Mục 1.2
đã giải thích những dòng chỉ xuất hiện vì QEMU thiếu một phần phần cứng của board. Còn lại vài dòng
mà `qemu_arm` không in:

- Banner kết thúc bằng ` Allwinner Technology`, một đoạn chữ mà cấu hình của các board Allwinner
  thêm vào ([`Kconfig`](uboot:arch/arm/mach-sunxi/Kconfig#L3-L4)).
- `CPU:` cho biết tên SoC. Con số trong ngoặc là ID mà U-Boot đọc từ chip
  ([code của SoC](uboot:arch/arm/mach-sunxi/cpu_info.c#L89-L90)), và QEMU trả về `0000`.
- `Model:` là tên board, lấy từ mục `model` trong device tree
  ([code in thông tin board](uboot:common/board_info.c#L68-L75)).
- `WDT:` là watchdog, một bộ đếm giờ sẽ reset board nếu phần mềm không đều đặn khởi động lại nó.
  U-Boot tìm thấy watchdog nhưng không khởi động nó, vì trên board Allwinner mặc định là không bật
  ([`Kconfig`](uboot:drivers/watchdog/Kconfig#L14-L18)).
- `MMC:` liệt kê controller của thẻ SD, đặt tên theo địa chỉ thanh ghi của nó, kèm số thứ tự 0. Các
  command như `mmc info` ở Mục 1.1 dùng số này.
- `Loading Environment from FAT...` cho biết environment nằm trong một file trên thẻ SD chứ không
  nằm trong flash, còn `starting USB...` là do biến `preboot`. File `.config` của board cho thấy cả
  hai:

```
$ grep -E '^CONFIG_(ENV_IS_IN_FAT|ENV_FAT_FILE|PREBOOT)=' build-orangepi_pc/.config
CONFIG_PREBOOT="usb start"
CONFIG_ENV_IS_IN_FAT=y
CONFIG_ENV_FAT_FILE="uboot.env"
```

U-Boot tìm file `uboot.env` trên một phân vùng FAT của thẻ. `sd.img` chỉ chứa U-Boot, không có phân
vùng nào, nên U-Boot dùng environment mặc định, và `saveenv` không có chỗ để ghi:

```
=> setenv bootdelay 5
=> saveenv
Saving Environment to FAT... Unable to use mmc 0:0...
Failed (1)
```

Lệnh `usb start` trong `preboot` tìm thấy tám USB controller trên Allwinner H3, mỗi controller một
dòng `Bus`, và không có thiết bị lưu trữ USB nào được cắm. Trên `qemu_arm`, code của board đã khởi
động USB từ trước, nên `preboot` ở đó không in gì.

Các board khác cũng in log theo kiểu này, mỗi board thêm bớt vài dòng. Gặp dòng nào lạ, `dm tree`
cho biết device mà dòng đó nhắc tới, `printenv` cho biết biến, còn [Mục 1.4](/understanding-uboot/vi/intro/reading-the-source/) chỉ cách tìm code đã in
ra dòng đó.

:::tip[Điểm chính]
- U-Boot in banner và dung lượng RAM khi còn chạy từ flash. Mọi dòng sau đó do bản copy gần đỉnh RAM
  in ra.
- Khi không ai bấm phím, autoboot chạy `bootcmd`. Ở đây là `bootflow scan -lb`, lệnh này thử lần
  lượt các bootdev trong `boot_targets` và quay về prompt khi không tìm thấy OS nào.
- Các command làm việc trên bản copy của environment trong RAM. `saveenv` ghi bản copy đó vào flash
  bank 2.
- `dm tree` liệt kê các device có trong boot log, còn `md` và `mw` đọc và ghi bất kỳ địa chỉ nào.
  RAM nhận lệnh ghi thường, flash thì không.
- Board thật như Orange Pi PC in ra cùng các loại dòng đó, thêm vài dòng cho SoC, tên board,
  watchdog và thẻ SD.
:::
