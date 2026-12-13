---
draft: true
title: "Boot lần đầu: đọc log và thử vài command"
description: Từng dòng trong boot log của qemu_arm64 nghĩa là gì, autoboot thử những gì, và một phiên làm việc đầu tiên ở prompt của U-Boot.
post: "1.3"
uboot_version: v2026.10
sidebar:
  order: 3
---

[Bài 1.2](/understanding-uboot/vi/intro/lab-setup/) dừng ở chỗ ba target trong lab boot được. Bài này
chỉ làm với một target, `qemu_arm64`: đọc từng dòng nó in ra, rồi dùng command line để nhìn lại
chính những thứ đó từ bên trong. Mỗi dòng log giới thiệu một thứ mà các phần sau của handbook sẽ
quay lại; mục đích ở đây là biết nó là gì và được nói kỹ ở đâu, chưa cần biết nó chạy ra sao.

Khởi động giống như ở bài 1.2, từ thư mục `u-boot/`:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin
```

## Boot log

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

**`U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)`** là banner: phiên bản và thời điểm binary của
bạn được build. Mọi thứ chạy trước dòng này đều chưa có console. Trên các board có SPL (như Orange Pi
PC ở bài 1.2) bạn sẽ thấy hai banner, mỗi stage một cái.

**`DRAM:  1 GiB`** là lượng RAM U-Boot tìm thấy. Trên board thật, dòng này chỉ xuất hiện sau khi một
driver đã khởi tạo xong DRAM controller. Trên `qemu_arm64` thì không có gì phải khởi tạo: code của
board đọc kích thước RAM từ device tree
([`dram_init()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L120-L138)). **Device tree** là một cấu
trúc dữ liệu mô tả phần cứng: có bao nhiêu bộ nhớ và nằm ở địa chỉ nào, có những thiết bị nào, thanh
ghi của chúng ở đâu. Linux cũng dùng đúng định dạng này. QEMU tự tạo một device tree cho máy `virt`
rồi đặt nó ở đầu RAM, và code của board bảo U-Boot dùng nó
([`board_fdt_blob_setup()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L147-L153)). Phần 4 mở đầu
bằng device tree.

**`using memory 0x7e44f000-0x7f48f000 for malloc()`** là heap: 16 MiB cộng thêm 256 KiB cho
environment, nằm gần đỉnh của 1 GiB RAM. Nó nằm trên đó vì trước khi dòng này được in ra, U-Boot đã
tự copy mình lên đỉnh RAM; bước dời chỗ đó, relocation, là trọng tâm của Phần 3. Dòng này cũng xuất
hiện do tình cờ của cấu hình. Nó là một message [`debug()`](uboot:common/dlmalloc.c#L611-L612),
bình thường bị loại khỏi bản build, nhưng [`dlmalloc.c`](uboot:common/dlmalloc.c#L11-L13) bật debug
lên khi có `CONFIG_UNIT_TEST`, và
[`qemu_arm64_defconfig`](uboot:configs/qemu_arm64_defconfig#L81) lại bật option đó. Log của Orange
Pi PC không có dòng này. Boot log in ra gì phụ thuộc vào cấu hình chẳng kém gì vào board.

**`Core:  51 devices, 14 uclasses, devicetree: board`** đến từ **Driver Model**, framework quản lý
mọi phần cứng mà U-Boot biết tới. Mỗi phần cứng là một *device*, và các device được gom thành
*uclass* theo chức năng: các cổng serial vào một uclass, các Ethernet controller vào một uclass
khác, và cứ thế ([`dm_announce()`](uboot:common/board_r.c#L545-L561)). `devicetree: board` cho biết
device tree lấy từ đâu: từ code của board, mà ở đây nghĩa là từ QEMU. Orange Pi PC thì in
`devicetree: separate`, vì device tree của nó được build cùng U-Boot và nối vào cuối image. Phần 4
nói về Driver Model.

**`Flash: 64 MiB`** là NOR flash, gồm hai bank 32 MiB. Bank thứ nhất, ở địa chỉ 0, là chỗ `-bios`
đặt U-Boot vào và là nơi CPU bắt đầu chạy.

**`Loading Environment from Flash...*** Warning - bad CRC, using default environment`** nói về
**environment**: một tập biến dạng text có tên, chứa các thiết lập của U-Boot như thời gian chờ
trước khi boot, lệnh boot, hay địa chỉ để nạp kernel
([`doc/usage/environment.rst`](uboot:doc/usage/environment.rst#L6-L16)). U-Boot lưu environment
xuống bộ nhớ lưu trữ kèm một mã CRC; trên board này là ở bank flash thứ hai, tại
`CONFIG_ENV_ADDR=0x4000000` ([defconfig](uboot:configs/qemu_arm64_defconfig#L14)). Mỗi lần QEMU
khởi động mới, vùng đó không chứa gì hợp lệ, kiểm tra CRC thất bại, và U-Boot quay về environment
mặc định được build sẵn trong binary ([`env_set_default()`](uboot:env/common.c#L388-L396)). Trên một
board mới, cảnh báo này là bình thường, và nó biến mất khi environment được lưu lại, việc bạn sẽ làm ở
dưới. Bài 7.4 nói về environment.

**`In:`, `Out:`, `Err:`** là các thiết bị console cho đầu vào, đầu ra và lỗi. `serial` là UART mà
QEMU nối vào terminal của bạn; `usbkbd` và `vidconsole` là bàn phím USB và màn hình. Các danh sách
này lấy từ các biến `stdin`, `stdout` và `stderr` trong environment mặc định của board
([`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L7)). Với `-nographic` và không
có USB controller, thực tế chỉ có `serial` là dùng được. Bài 5.3 nói về console.

**`No USB controllers found`** là output của `usb start`, lệnh này chạy vì biến `preboot` trong
environment được đặt bằng nó (lấy từ `CONFIG_PREBOOT`). Dòng lệnh QEMU ở trên không thêm USB
controller nào, nên USB subsystem không tìm thấy gì
([usb-uclass.c](uboot:drivers/usb/host/usb-uclass.c#L465-L467)).

**`Net:   eth0: virtio-net#32`** là thiết bị mạng: một card mạng virtio mà QEMU mặc định gắn vào máy
`virt`, nối với mạng user-mode có sẵn trong QEMU.

**`Hit any key to stop autoboot: 2`** đếm ngược `bootdelay` giây
([autoboot.c](uboot:common/autoboot.c#L371-L390)). Bấm một phím thì bạn vào prompt. Không bấm thì
U-Boot chạy lệnh được lưu trong biến `bootcmd`.

## Autoboot thử những gì

Hãy để đếm ngược chạy hết một lần. Trong bản build này `bootcmd` là `bootflow scan -lb`, giá trị mặc
định cho các board dùng standard boot ([`BOOTCOMMAND`](uboot:boot/Kconfig#L2011-L2014)). Nghĩa của
nó là "quét mọi chỗ có thể chứa OS, liệt kê những gì tìm được, và boot những gì tìm được"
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

Standard boot chia việc tìm kiếm làm hai. **Bootdev** là nơi OS có thể nằm: một ổ đĩa, một cổng
mạng, giao diện firmware của QEMU (`fw-cfg`). **Bootmeth** là cách boot từ nơi đó: một file
`extlinux.conf`, một boot script, một ứng dụng EFI. Biến `boot_targets` quy định thứ tự các bootdev
([`doc/develop/bootstd/overview.rst`](uboot:doc/develop/bootstd/overview.rst#L149-L159)); ở đây nó
là `qfw usb scsi virtio nvme dhcp`, và log đi đúng theo thứ tự đó. EFI boot manager không có gì để
boot. `fw-cfg` của QEMU không có kernel vì ta không truyền `-kernel`. Quét SCSI (Small Computer System Interface) không
thấy ổ đĩa
nào. Cuối cùng là mạng: mạng user-mode của QEMU cấp địa chỉ qua DHCP (Dynamic Host
Configuration Protocol), nhưng yêu cầu TFTP (Trivial File Transfer Protocol) để lấy file
boot bị từ chối. Không còn gì để thử, U-Boot quay về prompt. Bài 7.5 nói về standard boot và sẽ làm
cho lần quét này tìm được kernel.

## Command line

`=>` là prompt của U-Boot. Shell là `hush`, gần giống Bourne shell: có biến, `if`, `for` và `while`
([`doc/usage/cmdline.rst`](uboot:doc/usage/cmdline.rst#L29-L43)). Bản build này còn có chỉnh sửa
dòng lệnh, lịch sử lệnh và Tab để tự hoàn thành. Ctrl-C ngắt một lệnh đang chạy. Có hai thói quen
giúp tiết kiệm thời gian ngay từ đầu:

- `help` liệt kê mọi command trong bản build (ở đây là 124 mục, tính cả alias), còn
  `help <command>` in ra cách dùng của command đó.
- Số mặc định là hệ hex, có hay không có `0x` cũng vậy: `md 1000` đọc địa chỉ `0x1000`
  ([`doc/usage/cmdline.rst`](uboot:doc/usage/cmdline.rst#L64-L75)). Một vài command, như
  `i2c speed`, nhận số thập phân; help của chúng có ghi rõ.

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

`bdinfo`, đã có trong bài 1.2, in ra cách U-Boot sắp xếp bộ nhớ. Các mục dưới đây xem ba thứ khác mà
boot log đã nhắc tới: environment, các device và bộ nhớ.

### Environment

`printenv` in ra mọi biến. Phần lớn đến từ file
[`qemu-arm.env`](uboot:board/emulation/qemu-arm/qemu-arm.env#L5-L13) của board; một số, như
`bootcmd`, `bootdelay` và `preboot`, đến từ các option Kconfig:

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

`setenv` đổi giá trị một biến, `$tên` đọc một biến, còn `saveenv` ghi toàn bộ environment xuống nơi
lưu trữ của nó. Trước khi `saveenv`, mọi thay đổi chỉ nằm trong RAM. Đổi thời gian chờ boot, lưu lại
rồi reset:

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

Cảnh báo ở lần boot đầu đã biến mất và đếm ngược bắt đầu từ 5. Bản đã lưu tồn tại cho tới khi tắt
QEMU; lần chạy QEMU sau cảnh báo lại xuất hiện, vì lab này không gắn file nào cho bank flash thứ
hai.

### Các device

`dm tree` in ra mọi device mà Driver Model biết, dưới dạng một cây phần lớn đi theo device tree (ở
đây đã cắt bớt; output đầy đủ có 32 mục `virtio_mmio`):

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

Mỗi dòng là một device: uclass của nó, driver được bind vào nó, và tên. Những cái tên đã gặp đều có
ở đây: `pl011@9000000` là console serial, `virtio-net#32` là card mạng ở dòng `Net:`, `flash@0` là
flash ở dòng `Flash:`, cùng các bootdev và bootmeth mà autoboot vừa đi qua. `[ + ]` ở cột Probed
nghĩa là device đang hoạt động
([`doc/usage/cmd/dm.rst`](uboot:doc/usage/cmd/dm.rst#L110-L125)). Phần lớn các dòng thì không:
U-Boot chỉ khởi động một device khi có thứ gì đó cần đến nó
([thiết kế của Driver Model](uboot:doc/develop/driver-model/design.rst#L703-L706)). Cổng serial,
card mạng và flash đã được dùng trong lúc boot; còn đồng hồ thời gian thực (RTC) thì chưa bao giờ.

Bản thân device tree cũng đọc được. Biến `fdtcontroladdr` giữ địa chỉ của device tree mà U-Boot
đang dùng, và command `fdt` đọc nó:

```
=> fdt addr $fdtcontroladdr
Working FDT set to 7e34ed80
=> fdt print / compatible
compatible = "linux,dummy-virt"
```

`linux,dummy-virt` là tên QEMU đặt cho máy `virt`. Phần 4 giải thích `compatible` dùng để làm gì.

### Bộ nhớ

`md` hiển thị bộ nhớ, `mw` ghi vào bộ nhớ; hậu tố quy định độ rộng (`.b`, `.w`, `.l` cho 32 bit,
`.q` cho 64 bit). Bắt đầu từ đầu RAM, nơi QEMU đặt device tree của nó:

```
=> md.l 0x40000000 2
40000000: edfe0dd0 00001000                    ........
```

Một device tree blob bắt đầu bằng magic number `0xd00dfeed`, lưu theo big-endian. `md.l` đọc từng
word 32 bit theo thứ tự little-endian của CPU, nên các byte `d0 0d fe ed` hiện ra thành `edfe0dd0`.
Word thứ hai là kích thước của device tree, `0x00100000` (1 MiB), cũng bị đảo byte theo cách đó.

Giờ thử ghi, một lần vào RAM và một lần vào địa chỉ `0x100`, nằm trong flash:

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

Ghi vào RAM thì giữ được, ghi vào flash thì không: flash được lập trình bằng cách gửi lệnh cho nó,
đúng như `saveenv` đã làm ở trên, chứ không phải bằng lệnh store thông thường. Các byte ở `0x100`
chính là lệnh máy của U-Boot. `flinfo` cho thấy bố cục của cả hai bank và đánh dấu một số sector là
`RO`:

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

Lúc khởi động, driver flash bảo vệ hai vùng
([cfi_flash.c](uboot:drivers/mtd/cfi_flash.c#L2368-L2383)): các sector chứa chính U-Boot, ở đầu bank
1, và các sector của environment, ở `0x4000000` trong bank 2. Đó là lý do `saveenv` in
"Un-Protected 2 sectors" trước khi xóa và "Protected 2 sectors" sau khi ghi.

## Thoát

`poweroff` tắt QEMU, Ctrl-A X cũng vậy. `reset` khởi động lại U-Boot trong cùng một QEMU, nên giữ
được những gì đã lưu xuống flash.

Mỗi dòng trong boot log đều đến từ một file nào đó trong cây U-Boot, và phần lớn đã được link ở
trên. Bài 1.4 bắt đầu từ chính những file đó và cho thấy cây mã nguồn được tổ chức thế nào, để bạn
tự tìm được code đứng sau bất kỳ dòng log hay command nào.
