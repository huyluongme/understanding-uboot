---
draft: true
title: Tìm đường trong mã nguồn
description: Cây mã nguồn U-Boot được sắp xếp thế nào, một bản build cho một board dùng những phần nào, và cách tìm ra code đứng sau một dòng log, một command hay một thiết bị.
post: "1.4"
uboot_version: v2026.10
sidebar:
  order: 4
---

[Bài 1.3](/understanding-uboot/vi/intro/first-boot/) link tới khoảng hai chục file chỉ trong lúc đọc
một boot log: `common/board_r.c`, `board/emulation/qemu-arm/qemu-arm.c`,
`drivers/usb/host/usb-uclass.c`, `env/common.c`, `cmd/mem.c` và nhiều file khác. Bài này giải thích
vì sao chúng nằm ở những chỗ đó, một board thực sự dùng phần nào của cây mã nguồn, và làm sao đi từ
một thứ bạn thấy ở prompt tới đoạn code tạo ra nó. Mọi command trong bài chạy từ thư mục `u-boot/`
đã dựng ở [bài 1.2](/understanding-uboot/vi/intro/lab-setup/).

## Cấp trên cùng

Cây mã nguồn có sẵn một trang mô tả từng thư mục cấp trên cùng
([`doc/develop/directories.rst`](uboot:doc/develop/directories.rst#L1-L76)). Gom theo công dụng:

| Thư mục | Chứa gì | Gặp ở bài 1.3 |
|---|---|---|
| `arch/` | Code cho một kiến trúc CPU: assembly lúc khởi động, cache, MMU (memory management unit), linker script | |
| `board/` | Code cho một board hoặc một họ board | `qemu-arm.c`, `qemu-arm.env` |
| `configs/` | Mỗi board một file `*_defconfig`: cấu hình dùng để build board đó | `qemu_arm64_defconfig` |
| `common/` | Code dùng chung: các chuỗi khởi tạo, console, autoboot, `malloc` | `board_r.c`, `autoboot.c`, `dlmalloc.c` |
| `boot/` | Boot hệ điều hành: các định dạng image, standard boot | `BOOTCOMMAND` trong `boot/Kconfig` |
| `cmd/` | Các command bạn gõ ở prompt | `mem.c` (`md`, `mw`) |
| `drivers/` | Driver thiết bị, mỗi loại thiết bị một thư mục con | `usb-uclass.c`, `cfi_flash.c` |
| `env/` | Environment và nơi lưu nó | `common.c` |
| `fs/`, `disk/`, `net/` | Filesystem, bảng phân vùng, network stack | |
| `lib/` | Thư viện: xử lý chuỗi, nén, hash, hàm hỗ trợ device tree | |
| `include/` | Header file | |
| `dts/` | Quy tắc build device tree, và các device tree của Linux trong `dts/upstream/` | |
| `doc/` | Tài liệu viết bằng reStructuredText | `doc/usage/`, `doc/develop/` |
| `test/`, `tools/`, `scripts/` | Test, các tool chạy trên host như `mkimage` và `binman`, script build | |

Phần lớn cây mã nguồn là code chung: `common/`, `boot/`, `cmd/`, `drivers/`, `env/`, `fs/` và các
thư mục còn lại được mọi board dùng chung. Những gì khiến board này khác board kia chỉ nằm ở vài
chỗ, và bản build chọn đúng một thứ ở mỗi chỗ.

## Một board dùng những gì

Một bản build ghép code chung với một kiến trúc, một họ CPU, đôi khi một họ SoC, và một thư mục
board. Chọn cái nào là do một vài option Kconfig quyết định, và
[`config.mk`](uboot:config.mk#L22-L59) đổi chúng thành đường dẫn. Đây là hai board Arm trong lab,
với giá trị lấy từ file `.config` của từng bản build:

| Option | `qemu_arm64` | `orangepi_pc` |
|---|---|---|
| `CONFIG_SYS_ARCH` | `arm` → `arch/arm/` | `arm` → `arch/arm/` |
| `CONFIG_SYS_CPU` | `armv8` → `arch/arm/cpu/armv8/` | `armv7` → `arch/arm/cpu/armv7/` |
| `CONFIG_SYS_SOC` | không đặt | `sunxi` → `arch/arm/mach-sunxi/` |
| `CONFIG_SYS_VENDOR`, `CONFIG_SYS_BOARD` | `emulation`, `qemu-arm` → `board/emulation/qemu-arm/` | (không có), `sunxi` → `board/sunxi/` |
| `CONFIG_SYS_CONFIG_NAME` | `qemu-arm` → `include/configs/qemu-arm.h` | `sun8i` → `include/configs/sun8i.h` |
| `CONFIG_DEFAULT_DEVICE_TREE` | `qemu-arm64` → `arch/arm/dts/qemu-arm64.dts` | `sun8i-h3-orangepi-pc` → `arch/arm/dts/sun8i-h3-orangepi-pc.dts` |

Thư mục `mach-sunxi/` được Makefile của Arm thêm vào khi `CONFIG_ARCH_SUNXI` được bật
([arch/arm/Makefile](uboot:arch/arm/Makefile#L89)); nó chứa code dùng chung cho mọi SoC Allwinner,
chẳng hạn clock và driver cho DRAM controller. `arch/arm/mach-qemu/` cũng có, nhưng chỉ chứa một file
`Kconfig`: đó là nơi `qemu_arm64` lấy tên vendor và tên board
([mach-qemu/Kconfig](uboot:arch/arm/mach-qemu/Kconfig#L3-L37)).

Không option nào ở trên nằm trong defconfig. Defconfig chọn nền tảng, Kconfig điền phần còn lại:
[`orangepi_pc_defconfig`](uboot:configs/orangepi_pc_defconfig) chỉ có 16 dòng, và mấy dòng đầu là

```
CONFIG_ARM=y
CONFIG_ARCH_SUNXI=y
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
CONFIG_DRAM_CLK=624
CONFIG_SPL=y
CONFIG_MACH_SUN8I_H3=y
```

`ARCH_SUNXI` làm `SYS_BOARD` và `SYS_SOC` mặc định là `sunxi`
([mach-sunxi/Kconfig](uboot:arch/arm/mach-sunxi/Kconfig#L887-L891)). Vậy `board/sunxi/` không phải
thư mục riêng của Orange Pi PC: mọi board Allwinner dùng chung nó, trong cây này là 178 defconfig.
Thứ tách Orange Pi PC khỏi các board kia là defconfig và device tree của nó. Đây là chuyện thường
gặp. Port một board phần lớn là cấu hình và device tree; code board chỉ viết cho những gì hai thứ đó
không diễn tả được. Phần 2 giải thích Kconfig và hệ thống build biến một defconfig thành binary thế
nào, còn Phần 9 nói về port board.

## Device tree

Bài 1.3 đã giới thiệu device tree: bản mô tả phần cứng mà U-Boot (và Linux) đọc lúc chạy. File nguồn
của nó nằm ở hai chỗ
([`doc/develop/devicetree/control.rst`](uboot:doc/develop/devicetree/control.rst#L71-L80)).
`arch/<arch>/dts/` chứa các bản copy lấy từ Linux qua nhiều năm, mỗi board một file `.dts`, cộng với
các file `.dtsi` dùng chung cho từng SoC. `dts/upstream/` là bản copy device tree của Linux được đồng
bộ tự động, và các board mới dùng chỗ này.

Hai board trong lab nằm ở hai thái cực. `qemu-arm64.dts` chỉ để giữ chỗ
([qemu-arm64.dts](uboot:arch/arm/dts/qemu-arm64.dts#L1-L15)): comment của nó ghi "Empty device tree
for qemu_arm64", và U-Boot dùng device tree do QEMU tạo ra, như bài 1.3 đã thấy.
`sun8i-h3-orangepi-pc.dts` là bản mô tả một board thật. Nó include `sun8i-h3.dtsi` của SoC H3, đặt
tên board, và chỉ ra UART nào là console
([sun8i-h3-orangepi-pc.dts](uboot:arch/arm/dts/sun8i-h3-orangepi-pc.dts#L44-L60)):

```
#include "sun8i-h3.dtsi"
...
	model = "Xunlong Orange Pi PC";
	compatible = "xunlong,orangepi-pc", "allwinner,sun8i-h3";
	aliases {
		serial0 = &uart0;
...
	chosen {
		stdout-path = "serial0:115200n8";
```

Đôi khi U-Boot cần những thuộc tính mà file của Linux không có. U-Boot để chúng riêng, trong các file
`*-u-boot.dtsi` mà hệ thống build tự thêm vào. Nó tìm file cho board trước, rồi tới SoC, CPU và
vendor ([control.rst](uboot:doc/develop/devicetree/control.rst#L205-L216)). Orange Pi PC không có
file riêng, nên nhận `sunxi-u-boot.dtsi`, file của họ SoC.

## Tìm code đứng sau những gì bạn thấy

Ba thứ bạn gặp ở prompt, và cách đi từ mỗi thứ tới mã nguồn của nó.

**Một dòng log.** Tìm phần cố định của message bằng `git grep`. Lệnh này chỉ tìm trong các file của
repository nên chạy nhanh:

```
$ git grep -n "No USB controllers found"
drivers/usb/host/usb-uclass.c:467:		printf("No USB controllers found\n");
```

Bỏ những gì trông như số hay tên ra khỏi chuỗi tìm, vì chúng đến từ format string như `%d` hay `%s`.

**Một command.** Các command nằm trong `cmd/`, và mỗi command được khai báo bằng macro `U_BOOT_CMD`.
Tham số đầu tiên là cái tên bạn gõ, nên tìm `md` rất dễ
([cmd/mem.c](uboot:cmd/mem.c#L1315-L1319)):

```
U_BOOT_CMD(
	md,	3,	1,	do_mem_md,
	"memory display",
	"[.b, .w, .l" HELP_Q "] address [# of objects]"
);
```

`do_mem_md` là hàm được chạy. Hai chuỗi cuối là phần help mà `help md` đã in ra ở bài 1.3. Bài 5.2
giải thích vì sao `U_BOOT_CMD` làm command xuất hiện được mà không cần liệt kê ở đâu cả.

**Một thiết bị.** Cột Driver của `dm tree` cho biết tên driver; driver được khai báo bằng
`U_BOOT_DRIVER`, theo sau là tên đó trong ngoặc. Với serial console:

```
$ git grep -n "U_BOOT_DRIVER(serial_pl01x)"
drivers/serial/serial_pl01x.c:416:U_BOOT_DRIVER(serial_pl01x) = {
```

Làm sao U-Boot biết driver này dành cho thiết bị `pl011@9000000`? Node đó trong device tree của QEMU
có thuộc tính `compatible`, và driver liệt kê các chuỗi `compatible` mà nó xử lý
([serial_pl01x.c](uboot:drivers/serial/serial_pl01x.c#L372)):

```
=> fdt print /pl011@9000000
pl011@9000000 {
	...
	reg = <0x00000000 0x09000000 0x00000000 0x00001000>;
	compatible = "arm,pl011", "arm,primecell";
};
```

```c
	{.compatible = "arm,pl011", .data = TYPE_PL011},
```

Hai chuỗi khớp nhau, nên driver được bind vào node. `reg` cho địa chỉ các thanh ghi của UART,
`0x9000000`, cũng chính là phần `@9000000` trong tên node. Phần 4 nói kỹ việc so khớp này chạy thế
nào.

## Bản nào là của bạn

Mỗi lần tìm ở trên chỉ ra một kết quả. Nhiều cái tên cho ra nhiều hơn hẳn. `int dram_init(void)`,
hàm đã in ra `DRAM:  1 GiB`, được định nghĩa trong 330 file: 242 file trong `board/`, 85 file trong
`arch/`. Mỗi board có bản riêng, và binary của bạn chỉ chứa một bản. Driver cũng vậy:
`drivers/serial/` có 55 file `.c`, và bản build `qemu_arm64` chỉ compile hai file.

Thư mục build biết code nào đã được dùng. Cách kiểm tra nhanh nhất là nhìn object file: một file `.c`
đã được build nếu file `.o` của nó có trong thư mục build.

```
$ ls build-qemu_arm64/drivers/serial/
built-in.a
serial-uclass.o
serial-uclass.su
serial_pl01x.o
serial_pl01x.su
```

(File `.su` là báo cáo stack usage; hệ thống build yêu cầu GCC tạo ra chúng nếu GCC hỗ trợ,
[Makefile](uboot:Makefile#L1003-L1010).)

Với một hàm, file map của linker cho biết nó đến từ object file nào:

```
$ grep -A1 '\.text\.dram_init$' build-qemu_arm64/u-boot.map
 .text.dram_init
                0x0000000000003a38       0x20 board/emulation/qemu-arm/qemu-arm.o
$ grep -A1 '\.text\.dram_init$' build-orangepi_pc/u-boot.map
 .text.dram_init
                0x4a002818       0x36 board/sunxi/board.o
```

Cùng một tên hàm, hai board, hai file khác nhau. Phần 2 giải thích file map.

Khi đọc code hằng ngày, hãy để editor làm việc này. `make tags` và `make cscope` đánh index cả thư
mục như `drivers/`, nên chúng gợi ý cả code mà board của bạn không hề build. Compilation database thì
chỉ liệt kê những gì đã được compile. U-Boot tạo nó từ một bản build đã xong bằng
[`scripts/gen_compile_commands.py`](uboot:doc/build/gen_compile_commands.rst#L25-L34), và editor nào
dùng clangd cũng đọc được:

```sh
python3 scripts/gen_compile_commands.py -d build-qemu_arm64
```

Với bản build `qemu_arm64`, nó có 544 mục (529 file C và 15 file assembly) trên tổng số 6851 file C
trong cây. Có nó rồi, "go to definition" trên `dram_init` sẽ nhảy vào `qemu-arm.c` chứ không đi đâu
khác. Nhớ tạo lại khi chuyển sang thư mục build của board khác.

## Tài liệu trong cây mã nguồn

`doc/` là nguồn của tài liệu chính thức tại
[docs.u-boot-project.org](https://docs.u-boot-project.org/en/latest/), và nó cùng phiên bản với
code, nên đây là chỗ nên xem đầu tiên:

- `doc/usage/` dành cho người dùng: mỗi command một trang trong `doc/usage/cmd/` (`md.rst`,
  `dm.rst`, `bootflow.rst`, ...), environment, command line.
- `doc/develop/` dành cho developer: Driver Model, device tree, chuỗi khởi tạo, test.
- `doc/board/<vendor>/` có ghi chú cho từng board, chẳng hạn `doc/board/allwinner/sunxi.rst`.
- `doc/build/` nói về việc build, gồm cả các package trên host ở bài 1.2.

Khi tài liệu và code nói khác nhau thì tin code; chẳng hạn `doc/develop/memory.rst` mở đầu bằng một
ghi chú rằng nó đã lỗi thời. Handbook này link tới cả hai, và link trong mỗi bài đều trỏ tới đúng bản
phát hành này.
