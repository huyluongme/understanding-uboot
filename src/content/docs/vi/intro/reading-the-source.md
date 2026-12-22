---
title: Tìm đường trong mã nguồn
description: Cây mã nguồn U-Boot được sắp xếp thế nào, bản build của một board dùng phần nào, và cách tìm code đằng sau một dòng log, một command hoặc một device.
post: "1.4"
uboot_version: v2026.10
sidebar:
  order: 4
---

[Mục 1.3](/understanding-uboot/vi/intro/first-boot/) đã đọc boot log và dẫn link tới code đằng sau một số dòng trong đó. Mục này cho thấy cây
mã nguồn được sắp xếp thế nào, bản build của một board dùng những phần nào, và cách tự tìm code
đằng sau một dòng log, một command hoặc một device. Bạn cần thư mục `u-boot/` và các bản build từ
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/). Mọi lệnh trong mục này đều chạy từ `u-boot/`.

## Cấp trên cùng

[Hình 1.4-1](#fig-top) chia các thư mục ở cấp trên cùng của `u-boot/` thành nhóm, theo việc board nào
dùng chúng.

<figure class="figure" id="fig-top" data-fig="top"><svg viewBox="0 0 770 418" role="img" aria-label="Cấp trên cùng của cây mã nguồn"><defs><marker id="ah-top" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="10" width="240" height="190" rx="4" class="mem"/><text x="20" y="28" class="ts">mỗi board lấy một mục</text><rect x="22" y="40" width="216" height="44" rx="4" class="ub"/><text x="130" y="60" text-anchor="middle" class="t mono">arch/</text><text x="130" y="76" text-anchor="middle" class="ts">12 kiến trúc CPU</text><rect x="22" y="92" width="216" height="44" rx="4" class="ub"/><text x="130" y="112" text-anchor="middle" class="t mono">board/</text><text x="130" y="128" text-anchor="middle" class="ts">code của board hoặc họ board</text><rect x="22" y="144" width="216" height="44" rx="4" class="ub"/><text x="130" y="164" text-anchor="middle" class="t mono">configs/</text><text x="130" y="180" text-anchor="middle" class="ts">1534 defconfig</text><rect x="265" y="10" width="495" height="294" rx="4" class="mem"/><text x="275" y="28" class="ts">mọi board dùng chung</text><rect x="277" y="40" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="60" text-anchor="middle" class="t mono">common/</text><text x="391.5" y="76" text-anchor="middle" class="ts">khởi động, console, autoboot</text><rect x="277" y="92" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="112" text-anchor="middle" class="t mono">boot/</text><text x="391.5" y="128" text-anchor="middle" class="ts">boot OS</text><rect x="277" y="144" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="164" text-anchor="middle" class="t mono">cmd/</text><text x="391.5" y="180" text-anchor="middle" class="ts">các command</text><rect x="277" y="196" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="216" text-anchor="middle" class="t mono">env/</text><text x="391.5" y="232" text-anchor="middle" class="ts">environment</text><rect x="277" y="248" width="229" height="44" rx="4" class="ub"/><text x="391.5" y="268" text-anchor="middle" class="t mono">drivers/</text><text x="391.5" y="284" text-anchor="middle" class="ts">driver thiết bị</text><rect x="518" y="40" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="60" text-anchor="middle" class="t mono">fs/, disk/</text><text x="632.5" y="76" text-anchor="middle" class="ts">filesystem, phân vùng</text><rect x="518" y="92" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="112" text-anchor="middle" class="t mono">net/</text><text x="632.5" y="128" text-anchor="middle" class="ts">network stack</text><rect x="518" y="144" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="164" text-anchor="middle" class="t mono">lib/</text><text x="632.5" y="180" text-anchor="middle" class="ts">code thư viện</text><rect x="518" y="196" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="216" text-anchor="middle" class="t mono">include/</text><text x="632.5" y="232" text-anchor="middle" class="ts">file header</text><rect x="518" y="248" width="229" height="44" rx="4" class="ub"/><text x="632.5" y="268" text-anchor="middle" class="t mono">dts/</text><text x="632.5" y="284" text-anchor="middle" class="ts">build device tree, dts/upstream/</text><rect x="10" y="320" width="750" height="86" rx="4" class="note"/><text x="20" y="338" class="ts">không nằm trong u-boot.bin</text><rect x="22" y="350" width="172" height="44" rx="4" class="mem"/><text x="108" y="370" text-anchor="middle" class="t mono">doc/</text><text x="108" y="386" text-anchor="middle" class="ts">tài liệu</text><rect x="206" y="350" width="172" height="44" rx="4" class="mem"/><text x="292" y="370" text-anchor="middle" class="t mono">test/</text><text x="292" y="386" text-anchor="middle" class="ts">test</text><rect x="390" y="350" width="172" height="44" rx="4" class="mem"/><text x="476" y="370" text-anchor="middle" class="t mono">tools/</text><text x="476" y="386" text-anchor="middle" class="ts">chương trình cho host</text><rect x="574" y="350" width="172" height="44" rx="4" class="mem"/><text x="660" y="370" text-anchor="middle" class="t mono">scripts/</text><text x="660" y="386" text-anchor="middle" class="ts">script build</text></svg><figcaption><span class="fig-num">Hình 1.4-1.</span> Cấp trên cùng của cây mã nguồn.</figcaption></figure>

Phần lớn cây mã nguồn là của chung, board nào cũng dùng. Code đằng sau gần như mọi thứ bạn thấy
trong boot log và ở prompt nằm ở đây. Các bước khởi động và phần đếm
ngược nằm trong `common/`, `bootflow` và phần còn lại của standard boot nằm trong `boot/`, `md` và
`printenv` nằm trong `cmd/`, còn environment nằm trong `env/`. `drivers/` có một thư mục con cho
mỗi loại thiết bị, ví dụ `drivers/serial/` và `drivers/usb/`.

Ba thư mục bên trái chứa nhiều lựa chọn, và mỗi bản build lấy một mục từ mỗi thư mục: một kiến
trúc CPU trong `arch/`, một thư mục trong `board/` và một defconfig trong `configs/`. Nhóm cuối cùng
không bao giờ vào `u-boot.bin`. `tools/` chứa các chương trình chạy trên PC của bạn, ví dụ
`mkimage`, chương trình đóng gói file thành image để U-Boot boot. `test/` chứa các bài test, nhiều
bài trong số đó chạy trên sandbox. Cây mã nguồn có sẵn một dòng mô tả cho mỗi thư mục trong
[`doc/develop/directories.rst`](uboot:doc/develop/directories.rst#L4-L76).

## Một board dùng những gì

[Hình 1.4-2](#fig-board) đi theo hai bản build Arm, từ defconfig tới các thư mục mà chúng lấy code.

<figure class="figure" id="fig-board" data-fig="board"><svg viewBox="0 0 770 486" role="img" aria-label="Hai bản build Arm lấy gì từ cây mã nguồn"><defs><marker id="ah-board" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="195" y="18" text-anchor="middle" class="tb">qemu_arm</text><rect x="35" y="28" width="320" height="46" rx="4" class="mem"/><text x="195" y="49" text-anchor="middle" class="ts mono">configs/qemu_arm_defconfig</text><text x="195" y="65" text-anchor="middle" class="ts">72 dòng</text><path d="M195.0,74 L195.0,108" class="ln" marker-end="url(#ah-board)"/><text x="203" y="95" class="ts">Kconfig điền phần còn lại</text><rect x="35" y="110" width="320" height="46" rx="4" class="mem"/><text x="195" y="131" text-anchor="middle" class="ts mono">build-qemu_arm/.config</text><text x="195" y="147" text-anchor="middle" class="ts">529 setting</text><path d="M195.0,156 L195.0,190" class="ln" marker-end="url(#ah-board)"/><text x="203" y="177" class="ts">chỉ ra các thư mục</text><rect x="10" y="192" width="370" height="204" rx="4" class="mem"/><text x="20" y="210" class="ts">thư mục riêng của board này</text><rect x="22" y="222" width="346" height="28" rx="4" class="ub"/><text x="195" y="240" text-anchor="middle" class="ts mono">arch/arm/</text><rect x="22" y="256" width="346" height="28" rx="4" class="ub"/><text x="195" y="274" text-anchor="middle" class="ts mono">arch/arm/cpu/armv7/</text><rect x="22" y="290" width="346" height="28" rx="4" class="note"/><text x="195" y="308" text-anchor="middle" class="ts">không có thư mục SoC</text><rect x="22" y="324" width="346" height="28" rx="4" class="ub"/><text x="195" y="342" text-anchor="middle" class="ts mono">board/emulation/qemu-arm/</text><rect x="22" y="358" width="346" height="28" rx="4" class="ub"/><text x="195" y="376" text-anchor="middle" class="ts mono">arch/arm/dts/qemu-arm.dts (rỗng)</text><path d="M195.0,396 L195.0,426" class="ln" marker-end="url(#ah-board)"/><text x="575" y="18" text-anchor="middle" class="tb">orangepi_pc</text><rect x="415" y="28" width="320" height="46" rx="4" class="mem"/><text x="575" y="49" text-anchor="middle" class="ts mono">configs/orangepi_pc_defconfig</text><text x="575" y="65" text-anchor="middle" class="ts">16 dòng</text><path d="M575.0,74 L575.0,108" class="ln" marker-end="url(#ah-board)"/><text x="583" y="95" class="ts">Kconfig điền phần còn lại</text><rect x="415" y="110" width="320" height="46" rx="4" class="mem"/><text x="575" y="131" text-anchor="middle" class="ts mono">build-orangepi_pc/.config</text><text x="575" y="147" text-anchor="middle" class="ts">563 setting</text><path d="M575.0,156 L575.0,190" class="ln" marker-end="url(#ah-board)"/><text x="583" y="177" class="ts">chỉ ra các thư mục</text><rect x="390" y="192" width="370" height="204" rx="4" class="mem"/><text x="400" y="210" class="ts">thư mục riêng của board này</text><rect x="402" y="222" width="346" height="28" rx="4" class="ub"/><text x="575" y="240" text-anchor="middle" class="ts mono">arch/arm/</text><rect x="402" y="256" width="346" height="28" rx="4" class="ub"/><text x="575" y="274" text-anchor="middle" class="ts mono">arch/arm/cpu/armv7/</text><rect x="402" y="290" width="346" height="28" rx="4" class="ub"/><text x="575" y="308" text-anchor="middle" class="ts mono">arch/arm/mach-sunxi/</text><rect x="402" y="324" width="346" height="28" rx="4" class="ub"/><text x="575" y="342" text-anchor="middle" class="ts mono">board/sunxi/</text><rect x="402" y="358" width="346" height="28" rx="4" class="ub"/><text x="575" y="376" text-anchor="middle" class="ts mono">arch/arm/dts/sun8i-h3-orangepi-pc.dts</text><path d="M575.0,396 L575.0,426" class="ln" marker-end="url(#ah-board)"/><rect x="10" y="428" width="750" height="50" rx="4" class="ub"/><text x="385" y="449" text-anchor="middle" class="t">code dùng chung, hai board dùng cùng các thư mục này</text><text x="385" y="468" text-anchor="middle" class="ts mono">common/  boot/  cmd/  env/  drivers/  lib/  ...</text></svg><figcaption><span class="fig-num">Hình 1.4-2.</span> Hai bản build Arm lấy gì từ cây mã nguồn.</figcaption></figure>

Defconfig chỉ ghi những setting khác với giá trị mặc định, nên nó ngắn. Đây là phần đầu defconfig
của Orange Pi PC:

```
$ cat configs/orangepi_pc_defconfig
CONFIG_ARM=y
CONFIG_ARCH_SUNXI=y
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
CONFIG_DRAM_CLK=624
CONFIG_SPL=y
CONFIG_MACH_SUN8I_H3=y
...
```

`make orangepi_pc_defconfig` đưa các dòng này cho Kconfig, hệ thống cấu hình của U-Boot. Kconfig
điền mọi setting mà defconfig bỏ trống, lấy giá trị mặc định từ các file tên `Kconfig` nằm khắp
cây mã nguồn, rồi ghi kết quả vào `.config`. 16 dòng của defconfig thành 563 setting. Vài setting
trong số đó chỉ ra các thư mục mà bản build dùng:

```
$ grep -E '^CONFIG_(SYS_ARCH|SYS_CPU|SYS_SOC|SYS_VENDOR|SYS_BOARD|DEFAULT_DEVICE_TREE)=' \
      build-orangepi_pc/.config
CONFIG_SYS_ARCH="arm"
CONFIG_SYS_CPU="armv7"
CONFIG_SYS_SOC="sunxi"
CONFIG_SYS_BOARD="sunxi"
CONFIG_DEFAULT_DEVICE_TREE="sun8i-h3-orangepi-pc"
```

- `SYS_ARCH` và `SYS_CPU` chọn `arch/arm/` và `arch/arm/cpu/armv7/`, code cho mọi CPU Armv7. Những
  lệnh đầu tiên U-Boot chạy nằm trong `arch/arm/cpu/armv7/start.S`, file mà Mục 3.2 sẽ đọc.
- `SYS_SOC` là `sunxi`, tên U-Boot dùng cho các chip Allwinner. Đi kèm với nó là
  `arch/arm/mach-sunxi/`, code chung cho mọi SoC Allwinner, ví dụ phần clock và DRAM controller
  ([`arch/arm/Makefile`](uboot:arch/arm/Makefile#L89)).
- `SYS_VENDOR` và `SYS_BOARD` cho ra thư mục của board, `board/<vendor>/<board>/`, hoặc
  `board/<board>/` nếu không có vendor.
- `DEFAULT_DEVICE_TREE` là tên file mã nguồn device tree, `arch/arm/dts/<name>.dts`.

[`config.mk`](uboot:config.mk#L22-L59) đổi các giá trị này thành đường dẫn, và
[`Makefile`](uboot:Makefile#L1124) ở cấp trên cùng thêm thư mục của board vào bản build. Chạy cùng
lệnh `grep` đó trên `build-qemu_arm/.config`, bạn lại thấy `armv7`, cùng với vendor `emulation`,
board `qemu-arm`, và không có `SYS_SOC`. Máy `virt` của QEMU không có SoC nào với clock hoặc DRAM
controller cần thiết lập.

Orange Pi PC không có vendor, và `board/sunxi/` không phải thư mục riêng của nó. `ARCH_SUNXI` đặt
`sunxi` làm tên board mặc định
([`mach-sunxi/Kconfig`](uboot:arch/arm/mach-sunxi/Kconfig#L887-L891)), nên cả 178 defconfig
Allwinner trong cây mã nguồn dùng chung `board/sunxi/`. Thứ phân biệt Orange Pi PC với 177 board
kia là defconfig và device tree của nó. Nhiều board được port theo cách này: một defconfig, một
device tree, và board code chỉ cho những gì hai thứ kia không mô tả được. [Mục 2.1](/understanding-uboot/vi/build-system/kconfig/) giải thích
Kconfig, còn Mục 9.1 nói một bản port board gồm những gì.

`sun8i-h3-orangepi-pc.dts` là bản copy device tree mà Linux dùng cho board này. Các board mới hơn
lấy device tree từ `dts/upstream/`, một bản copy toàn bộ device tree của Linux mà U-Boot giữ cho
khớp với Linux ([`control.rst`](uboot:doc/develop/devicetree/control.rst#L71-L80)). `qemu_arm`
cũng ghi tên một device tree, nhưng [`qemu-arm.dts`](uboot:arch/arm/dts/qemu-arm.dts) rỗng. Device
tree thật do QEMU đưa cho U-Boot lúc chạy, và đó là ý nghĩa của `devicetree: board` trong boot log
của `qemu_arm`. Chương 4 sẽ đọc file device tree.

## Tìm code đằng sau thứ bạn thấy

[Hình 1.4-3](#fig-find) đưa ra một lối vào cho mỗi loại thứ bạn gặp ở prompt: một dòng log, một command
và một device.

<figure class="figure" id="fig-find" data-fig="find"><svg viewBox="0 0 770 262" role="img" aria-label="Từ thứ bạn thấy đến code đằng sau nó"><defs><marker id="ah-find" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="105" y="16" text-anchor="middle" class="ts">thứ bạn thấy</text><text x="365" y="16" text-anchor="middle" class="ts">thứ bạn tìm</text><text x="645" y="16" text-anchor="middle" class="ts">kết quả</text><rect x="0" y="28" width="210" height="56" rx="4" class="mem"/><text x="105" y="52" text-anchor="middle" class="ts mono">*** Warning - bad CRC,</text><text x="105" y="69" text-anchor="middle" class="ts">một dòng của boot log</text><rect x="250" y="28" width="230" height="56" rx="4" class="mem"/><text x="365" y="52" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="69" text-anchor="middle" class="ts mono">"using default environment"</text><path d="M210,56 L248,56" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="28" width="250" height="56" rx="4" class="ub"/><text x="645" y="52" text-anchor="middle" class="ts mono">env/common.c:393</text><text x="645" y="69" text-anchor="middle" class="ts mono">env_set_default()</text><path d="M480,56 L518,56" class="ln" marker-end="url(#ah-find)"/><rect x="0" y="106" width="210" height="56" rx="4" class="mem"/><text x="105" y="130" text-anchor="middle" class="ts mono">md - memory display</text><text x="105" y="147" text-anchor="middle" class="ts">output của help md</text><rect x="250" y="106" width="230" height="56" rx="4" class="mem"/><text x="365" y="130" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="147" text-anchor="middle" class="ts mono">'"memory display"'</text><path d="M210,134 L248,134" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="106" width="250" height="56" rx="4" class="ub"/><text x="645" y="130" text-anchor="middle" class="ts mono">cmd/mem.c:1317</text><text x="645" y="147" text-anchor="middle" class="ts mono">U_BOOT_CMD(md, ...)</text><path d="M480,134 L518,134" class="ln" marker-end="url(#ah-find)"/><rect x="0" y="184" width="210" height="56" rx="4" class="mem"/><text x="105" y="208" text-anchor="middle" class="ts mono">serial_pl01x</text><text x="105" y="225" text-anchor="middle" class="ts">cột Driver của dm tree</text><rect x="250" y="184" width="230" height="56" rx="4" class="mem"/><text x="365" y="208" text-anchor="middle" class="ts mono">git grep -n</text><text x="365" y="225" text-anchor="middle" class="ts mono">"U_BOOT_DRIVER(serial_pl01x)"</text><path d="M210,212 L248,212" class="ln" marker-end="url(#ah-find)"/><rect x="520" y="184" width="250" height="56" rx="4" class="ub"/><text x="645" y="208" text-anchor="middle" class="ts mono">drivers/serial/serial_pl01x.c:416</text><text x="645" y="225" text-anchor="middle" class="ts mono">U_BOOT_DRIVER(serial_pl01x)</text><path d="M480,212 L518,212" class="ln" marker-end="url(#ah-find)"/></svg><figcaption><span class="fig-num">Hình 1.4-3.</span> Từ thứ bạn thấy đến code đằng sau nó.</figcaption></figure>

Cả ba cách đều dùng `git grep`, lệnh chỉ tìm trong các file mà git quản lý. Nó bỏ qua các thư mục
build và nhanh hơn nhiều so với `grep -r`. `-n` in kèm số dòng, còn `-- '*.c'` ở cuối giới hạn việc
tìm trong các file C.

### Một dòng log

Lấy dòng cảnh báo về environment trong log của `qemu_arm`. Cả dòng không có trong file C nào:

```
$ git grep -n "Warning - bad CRC" -- '*.c'
$ git grep -n "using default environment" -- '*.c'
env/common.c:393:				"using default environment\n\n", s);
tools/env/fw_env.c:1442:				"Warning: Bad CRC, using default environment\n");
tools/env/fw_env.c:1515:				"Warning: Bad CRC, using default environment\n");
```

Lần tìm thứ hai, chỉ với phần cuối của dòng, thì ra kết quả. `tools/env/` là một chương trình cho
Linux để đọc environment của U-Boot, nó không nằm trong `u-boot.bin`, nên chỉ còn lại
[`env/common.c`](uboot:env/common.c#L388-L393):

```c
void env_set_default(const char *s, int flags)
{
	if (s) {
		if ((flags & H_INTERACTIVE) == 0) {
			printf("*** Warning - %s, "
				"using default environment\n\n", s);
```

`printf()` dựng dòng log từ một format string. `%s` được thay bằng chuỗi trong `s`, do hàm gọi
truyền vào, ở đây là `"bad CRC"`. Chuỗi này còn bị tách làm hai, nên cả dòng không xuất hiện ở đâu
trong mã nguồn. Khi tìm không ra, hãy bỏ những gì có thể đến từ `%s`, `%d` hoặc `%x` (tên, số, địa
chỉ) và tìm một đoạn cố định ngắn hơn. Nếu không có `-- '*.c'`, lệnh tìm này còn liệt kê cả README
của các board và các trang tài liệu có trích dòng log đó.

### Một command

`help md` in ra `md - memory display`. Dòng help ngắn này là một chuỗi trong mã nguồn, nên hãy tìm
nó cùng với dấu ngoặc kép:

```
$ git grep -n '"memory display"'
cmd/mem.c:1317:	"memory display",
```

Chuỗi đó nằm trong phần khai báo command ([`cmd/mem.c`](uboot:cmd/mem.c#L1315-L1319)):

```c
U_BOOT_CMD(
	md,	3,	1,	do_mem_md,
	"memory display",
	"[.b, .w, .l" HELP_Q "] address [# of objects]"
);
```

`U_BOOT_CMD` khai báo một command ([`commands.rst`](uboot:doc/develop/commands.rst#L12-L35)). Các
tham số của nó, theo thứ tự:

- `md`: tên command, chữ bạn gõ ở prompt.
- `3`: số từ tối đa trên dòng lệnh, tính cả tên command. `md.l 0x40000000 4` có ba từ.
- `1`: cho phép command lặp lại khi bạn bấm Enter mà không gõ gì. `0` là không cho phép.
- `do_mem_md`: hàm C chạy command.
- `"memory display"`: dòng help ngắn mà bạn vừa tìm.
- `"[.b, .w, .l" HELP_Q "] address [# of objects]"`: cách dùng command, `help md` in ra ở phần
  `Usage:`. `HELP_Q` thêm `.q` khi U-Boot được build cho CPU 64-bit, và không thêm gì trên `qemu_arm`.

Dưới đây là `md` lặp lại. Ở dấu nhắc thứ hai chỉ bấm Enter, và `md` đọc tiếp từ chỗ nó vừa dừng:

```
=> md.l 0x40000000 4
40000000: edfe0dd0 00001000 40000000 841b0000  ...........@....
=>
40000010: 30000000 11000000 10000000 00000000  ...0............
```

Command nào trong `cmd/` cũng được khai báo theo cách này. Mục 5.2 cho thấy U-Boot tìm command bạn
gõ thế nào, còn Mục 6.1 thêm một command mới.

### Một device

`dm tree` liệt kê cổng serial thành một dòng:

```
 Class     Seq    Probed  Driver                Name
 serial        0  [ + ]   serial_pl01x          |-- pl011@9000000
```

Cột Driver là tên mà driver được khai báo, nằm trong `U_BOOT_DRIVER()`:

```
$ git grep -n "U_BOOT_DRIVER(serial_pl01x)"
drivers/serial/serial_pl01x.c:416:U_BOOT_DRIVER(serial_pl01x) = {
```

Mấy dòng đầu của phần khai báo ([`serial_pl01x.c`](uboot:drivers/serial/serial_pl01x.c#L416-L420))
cho biết driver thuộc về đâu và chạy phần cứng nào:

```c
U_BOOT_DRIVER(serial_pl01x) = {
	.name	= "serial_pl01x",
	.id	= UCLASS_SERIAL,
	...
	.of_match = of_match_ptr(pl01x_serial_id),
```

`.id` xếp driver vào uclass serial, chữ `serial` ở cột Class. `.of_match` trỏ tới danh sách các
chip mà driver này chạy được ([`serial_pl01x.c`](uboot:drivers/serial/serial_pl01x.c#L371-L375)):

```c
static const struct udevice_id pl01x_serial_id[] ={
	{.compatible = "arm,pl011", .data = TYPE_PL011},
	{.compatible = "arm,pl010", .data = TYPE_PL010},
	{}
};
```

Device tree mà QEMU đưa cho U-Boot mô tả một UART ở `0x9000000` và ghi loại của nó là `arm,pl011`.
Khi đọc tới mục đó, driver model tìm driver nào có cùng chuỗi trong danh sách của mình, và tìm ra
`serial_pl01x`. Chương 4 nói về device tree và cách ghép này.

## Bản nào được build

Mỗi lần tìm ở trên chỉ ra một chỗ trong code. Nhiều tên khác cho ra nhiều kết quả hơn hẳn. Dung
lượng trong dòng `DRAM:  1 GiB` của boot log đến từ board code đọc kích thước RAM, một hàm tên
`dram_init()`. Rất nhiều board định nghĩa hàm này:

```
$ git grep "^int dram_init(void)" -- '*.c' | wc -l
330
```

246 định nghĩa nằm dưới `board/` và 83 nằm dưới `arch/`. Board nào cũng mang theo bản của mình, và
chỉ một bản vào `u-boot.bin` của bạn. Driver cũng vậy: `drivers/serial/` có 55 file C.
[Hình 1.4-4](#fig-which) cho thấy hai bản build Arm biên dịch những file nào trong số đó.

<figure class="figure" id="fig-which" data-fig="which"><svg viewBox="0 0 770 318" role="img" aria-label="Mỗi bản build biên dịch những driver serial nào"><defs><marker id="ah-which" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="10" y="10" width="250" height="298" rx="4" class="mem"/><text x="20" y="28" class="ts">u-boot/drivers/serial/</text><rect x="22" y="40" width="226" height="32" rx="4" class="ub"/><text x="135" y="61" text-anchor="middle" class="ts mono">serial_pl01x.c</text><rect x="22" y="125" width="226" height="32" rx="4" class="ub"/><text x="135" y="146" text-anchor="middle" class="ts mono">serial-uclass.c</text><rect x="22" y="210" width="226" height="32" rx="4" class="ub"/><text x="135" y="231" text-anchor="middle" class="ts mono">ns16550.c</text><rect x="22" y="254" width="226" height="44" rx="4" class="note"/><text x="135" y="273" text-anchor="middle" class="ts">52 file .c khác</text><text x="135" y="289" text-anchor="middle" class="ts">không board nào build</text><rect x="470" y="10" width="290" height="110" rx="4" class="mem"/><text x="480" y="28" class="ts">build-qemu_arm/drivers/serial/</text><rect x="470" y="140" width="290" height="110" rx="4" class="mem"/><text x="480" y="158" class="ts">build-orangepi_pc/drivers/serial/</text><rect x="482" y="40" width="266" height="32" rx="4" class="ub"/><text x="615" y="61" text-anchor="middle" class="ts mono">serial_pl01x.o</text><rect x="482" y="80" width="266" height="32" rx="4" class="ub"/><text x="615" y="101" text-anchor="middle" class="ts mono">serial-uclass.o</text><rect x="482" y="170" width="266" height="32" rx="4" class="ub"/><text x="615" y="191" text-anchor="middle" class="ts mono">serial-uclass.o</text><rect x="482" y="210" width="266" height="32" rx="4" class="ub"/><text x="615" y="231" text-anchor="middle" class="ts mono">ns16550.o</text><path d="M248,56 L480,56" class="ln" marker-end="url(#ah-which)"/><path d="M248,141 L480,96" class="ln" marker-end="url(#ah-which)"/><path d="M248,141 L480,186" class="ln" marker-end="url(#ah-which)"/><path d="M248,226 L480,226" class="ln" marker-end="url(#ah-which)"/><text x="364" y="30" text-anchor="middle" class="ts">biên dịch thành</text></svg><figcaption><span class="fig-num">Hình 1.4-4.</span> Mỗi bản build biên dịch những driver serial nào.</figcaption></figure>

Thư mục build có cùng cấu trúc với cây mã nguồn, và file `.o` chỉ có mặt ở đó khi file nguồn tương
ứng được biên dịch:

```
$ ls build-qemu_arm/drivers/serial/
built-in.a  serial-uclass.o  serial-uclass.su  serial_pl01x.o  serial_pl01x.su
$ ls build-orangepi_pc/drivers/serial/
built-in.a  ns16550.o  ns16550.su  serial-uclass.o  serial-uclass.su
```

`serial-uclass.c` là phần code mà mọi driver serial dùng chung, và mỗi board thêm driver cho UART
của riêng nó. Các file `.su` là báo cáo về stack mà GCC ghi cạnh mỗi object
([`Makefile`](uboot:Makefile#L1004-L1009)), bạn có thể bỏ qua chúng.

Với một hàm, link map cho biết hàm đó đến từ file object nào. Linker ghi `u-boot.map` vào mỗi thư
mục build, với một mục cho mỗi hàm:

```
$ grep -A1 '\.text\.dram_init$' build-qemu_arm/u-boot.map
 .text.dram_init
                0x00002ad8       0x20 board/emulation/qemu-arm/qemu-arm.o
$ grep -A1 '\.text\.dram_init$' build-orangepi_pc/u-boot.map
 .text.dram_init
                0x4a002818       0x36 board/sunxi/board.o
```

Một tên, hai board, hai file. Số đầu là địa chỉ của hàm trong image lúc link, số sau là kích thước
tính bằng byte. Địa chỉ của Orange Pi PC bắt đầu từ `0x4a000000` trong DRAM, nơi SPL nạp U-Boot,
còn địa chỉ của `qemu_arm` bắt đầu từ 0, trong flash.
[Mục 2.2](/understanding-uboot/vi/build-system/kbuild-outputs/#link-ra-u-boot) giải thích file map, còn
Mục 5.1 giải thích vì sao code khởi động dùng chung lại gọi được `dram_init()` của board bạn.

## Đọc code trong editor

Phần này dành cho bạn nào đọc code bằng một editor như VS Code. Nếu chỉ dùng `git grep`, bạn có thể bỏ
qua.

Nhiều editor có lệnh "Go to Definition", bấm vào tên một hàm là nhảy tới chỗ hàm đó được định nghĩa.
Với `dram_init()`, cây mã nguồn có 330 định nghĩa, và editor không biết bạn build cho board nào. Bạn có
thể cho nó biết bằng một file liệt kê những file mà bản build đã biên dịch. U-Boot có sẵn script tạo
file này ([`gen_compile_commands.rst`](uboot:doc/build/gen_compile_commands.rst#L6-L34)). Build xong
`qemu_arm` rồi chạy:

```sh
python3 scripts/gen_compile_commands.py -d build-qemu_arm
```

Kết quả là file `u-boot/compile_commands.json`. Với `qemu_arm`, nó liệt kê 520 file, và chỉ một trong
số đó định nghĩa `dram_init()`. Đó là `board/emulation/qemu-arm/qemu-arm.c`, cùng file mà `u-boot.map`
chỉ ra ở trên. [Tài liệu của script](uboot:doc/build/gen_compile_commands.rst#L44-L73) cho biết cách để
VS Code, CLion, Vim và vài editor khác dùng file này. Khi chuyển sang board khác, hãy chạy lại script
với thư mục build của board đó.

## Tài liệu trong cây mã nguồn

`doc/` là mã nguồn của tài liệu chính thức ở
[docs.u-boot-project.org](https://docs.u-boot-project.org/en/latest/). Bản trong cây mã nguồn của
bạn khớp với code bạn build, nên đây là chỗ đầu tiên nên tra:

- `doc/usage/` dành cho người dùng: dòng lệnh, environment, và mỗi command một trang trong
  `doc/usage/cmd/` (`md.rst`, `dm.rst`, `bootflow.rst` và 118 trang khác).
- `doc/develop/` dành cho lập trình viên: driver model, device tree, command, test.
- `doc/board/<vendor>/` có ghi chú cho từng board, ví dụ
  [`doc/board/emulation/qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst) và
  [`doc/board/allwinner/sunxi.rst`](uboot:doc/board/allwinner/sunxi.rst).
- `doc/build/` nói về việc build, kể cả danh sách package cần cài.

Khi tài liệu và code nói khác nhau, hãy tin code. Vài trang tự ghi là đã cũ, ví dụ
[`doc/develop/memory.rst`](uboot:doc/develop/memory.rst#L6-L8). Các link trong sách này trỏ tới code
và tài liệu của v2026.10.

:::tip[Điểm chính]
- Phần lớn cây mã nguồn là của chung. Mỗi bản build thêm một kiến trúc từ `arch/`, một thư mục từ
  `board/` và một defconfig từ `configs/`.
- Các setting `CONFIG_SYS_*` trong `.config` chỉ ra các thư mục mà bản build dùng, còn
  `CONFIG_DEFAULT_DEVICE_TREE` chỉ ra device tree của nó.
- `git grep` tìm ra code đằng sau một dòng log (tìm một đoạn cố định của dòng), một command (dòng
  help của nó) hoặc một device (`U_BOOT_DRIVER` với tên lấy từ `dm tree`).
- Khi một tên có nhiều định nghĩa, các file `.o` trong thư mục build và `u-boot.map` cho biết bản
  build của bạn dùng bản nào.
:::
