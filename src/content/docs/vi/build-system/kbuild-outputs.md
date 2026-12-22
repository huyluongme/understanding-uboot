---
title: Kbuild, các file đầu ra và binman
description: Cách make tìm ra những file cần biên dịch, link chúng thành U-Boot, rồi biến kết quả thành các file để nạp vào board.
post: "2.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

Mục này đi theo lệnh `make` thứ hai, lệnh biên dịch, để trả lời ba câu hỏi. Một dòng như
`obj-$(CONFIG_PL01X_SERIAL) += serial_pl01x.o` trở thành code trong `u-boot.bin` bằng cách nào? Các file nằm ngay trong
thư mục build là gì, và file nào được nạp vào board? Hai chương trình của Orange Pi PC được ghép thành một file cho thẻ
SD ra sao? Bạn cần bản build `qemu_arm` và Orange Pi PC từ
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/), và các dòng `obj-y` trong
[Mục 2.1](/understanding-uboot/vi/build-system/kconfig/#từ-config-tới-code). Mọi lệnh đều chạy từ `u-boot/`.

## make in ra những gì

Sửa một file rồi build lại. `touch` đổi ngày giờ của file, nên `make` coi như file đã bị sửa:

```sh
touch drivers/serial/serial_pl01x.c
make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
```

```
  CC      common/version.o
  CC      drivers/serial/serial_pl01x.o
  AR      common/built-in.a
  AR      drivers/serial/built-in.a
  AR      drivers/built-in.a
  ...
  LD      u-boot
  OBJCOPY u-boot.srec
  OBJCOPY u-boot-nodtb.bin
  SYM     u-boot.sym
  COPY    u-boot.bin
  ...
```

Mỗi dòng là một lệnh. Nhãn bên trái cho biết đó là loại lệnh gì, còn tên phía sau là file mà lệnh đó ghi ra:

| Nhãn | Lệnh đó làm gì |
|---|---|
| `CC`, `AS` | biên dịch một file C, hoặc dịch một file assembly, thành object file (`.o`) |
| `AR` | gom các object file vào một archive, `built-in.a` |
| `LD` | link các object file thành một chương trình |
| `OBJCOPY` | chép một chương trình sang định dạng khác |
| `COPY`, `CAT` | chép một file, hoặc nối các file liền nhau |
| `SYM` | ghi các symbol của một chương trình ra file văn bản |
| `MKIMAGE` | gắn một header vào đầu file |
| `BINMAN` | ghép nhiều file thành một image |

`make` chỉ biên dịch lại driver bạn vừa `touch`, không đụng tới file nào khác trong `drivers/`. Sau đó nó
tạo lại hai archive phía trên driver này, rồi mọi bước sau chúng. `common/version.o` thì lần build nào cũng được
biên dịch, vì nó chứa ngày giờ mà banner in ra ([`version.c`](uboot:common/version.c#L7-L10)). Do đó `u-boot`
được link lại mỗi lần bạn chạy `make`, kể cả khi bạn không sửa gì. Dấu `...` phía trên dòng `LD` là vài chương trình
test trong `lib/efi_selftest/`, lần build nào cũng được tạo lại.

Những dòng ngắn này giấu đi lệnh thật. `V=1` cho bạn thấy lệnh đầy đủ, và nếu ghi tên một object file thì `make`
chỉ build file đó:

```
$ make O=build-qemu_arm CROSS_COMPILE=arm-linux-gnueabihf- V=1 \
      drivers/serial/serial_pl01x.o
...
arm-linux-gnueabihf-gcc -Wp,-MMD,drivers/serial/.serial_pl01x.o.d
    -nostdinc ... -Os ... -ffunction-sections -fdata-sections ...
    -c -o drivers/serial/serial_pl01x.o ../drivers/serial/serial_pl01x.c
```

Cả dòng dài 1.555 ký tự. Khi một flag của trình biên dịch có vẻ không có tác dụng, đây là chỗ để kiểm tra.

## Kbuild và các danh sách obj-y

Các Makefile của U-Boot theo Kbuild, hệ thống build của Linux kernel. Với Kbuild, mỗi thư mục có một `Makefile`, và
mỗi `Makefile` chỉ liệt kê các file trong thư mục của nó.
[Hình 2.2-1](#fig-descend) đi theo driver serial PL011 của `qemu_arm`, từ gốc cây mã nguồn xuống tới file nguồn của nó,
rồi đưa object file ngược lên tới `u-boot`.

<figure class="figure" id="fig-descend" data-fig="descend"><svg viewBox="0 0 770 352" role="img" aria-label="Từ Makefile ở gốc tới một file, rồi ngược lên u-boot"><defs><marker id="ah-descend" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="0" width="430" height="56" rx="4" class="mem"/><text x="14" y="22" class="tb">Makefile</text><text x="14" y="44" class="code">libs-y += drivers/</text><rect x="0" y="96" width="430" height="56" rx="4" class="mem"/><text x="14" y="118" class="tb">drivers/Makefile</text><text x="14" y="140" class="code">obj-$(CONFIG_$(PHASE_)SERIAL) += serial/</text><rect x="0" y="192" width="430" height="56" rx="4" class="mem"/><text x="14" y="214" class="tb">drivers/serial/Makefile</text><text x="14" y="236" class="code">obj-$(CONFIG_PL01X_SERIAL) += serial_pl01x.o</text><path d="M60,56 L60,94" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="80" class="ts">vào drivers/</text><path d="M60,152 L60,190" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="176" class="ts">vào serial/</text><path d="M60,248 L60,294" class="ln" marker-end="url(#ah-descend)"/><text x="72" y="276" class="ts">chỉ ra file</text><rect x="0" y="296" width="430" height="50" rx="4" class="mem"/><text x="215" y="319" text-anchor="middle" class="t">drivers/serial/serial_pl01x.c</text><text x="215" y="335" text-anchor="middle" class="ts">file nguồn</text><path d="M430,321 L518,321" class="ln" marker-end="url(#ah-descend)"/><text x="475" y="314" text-anchor="middle" class="tb">CC</text><rect x="520" y="296" width="250" height="50" rx="4" class="ub"/><text x="645" y="326" text-anchor="middle" class="t">drivers/serial/serial_pl01x.o</text><rect x="520" y="192" width="250" height="56" rx="4" class="ub"/><text x="645" y="225" text-anchor="middle" class="t">drivers/serial/built-in.a</text><rect x="520" y="96" width="250" height="56" rx="4" class="ub"/><text x="645" y="129" text-anchor="middle" class="t">drivers/built-in.a</text><rect x="520" y="0" width="250" height="56" rx="4" class="ub"/><text x="645" y="26" text-anchor="middle" class="t">u-boot</text><text x="645" y="42" text-anchor="middle" class="ts">cùng các archive khác</text><path d="M645.0,296 L645.0,250" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="277" class="tb">AR</text><path d="M645.0,192 L645.0,154" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="177" class="tb">AR</text><path d="M645.0,96 L645.0,58" class="ln" marker-end="url(#ah-descend)"/><text x="655" y="81" class="tb">LD</text></svg><figcaption><span class="fig-num">Hình 2.2-1.</span> Từ Makefile ở gốc tới một file, rồi ngược lên u-boot.</figcaption></figure>

`Makefile` ở thư mục gốc có một danh sách thư mục, `libs-y` ([`Makefile`](uboot:Makefile#L1090-L1124)). Với mỗi
thư mục trong đó, `make` chạy [`scripts/Makefile.build`](uboot:Makefile#L2212-L2214). Script này đọc `Makefile` của
thư mục đó và đi qua danh sách `obj-y`. Tên nào kết thúc bằng `.o` là một file cần biên dịch. Tên nào kết thúc bằng
`/` là một thư mục con, và `make` đi vào đó, làm y như vậy
([`Makefile.lib`](uboot:scripts/Makefile.lib#L24-L25)).

Vì thế setting phải được bật ở mọi tầng. `CONFIG_SERIAL` cho `make` đi vào `drivers/serial/`
([`drivers/Makefile`](uboot:drivers/Makefile#L37)), còn `CONFIG_PL01X_SERIAL` chọn một file trong đó
([`drivers/serial/Makefile`](uboot:drivers/serial/Makefile#L12)). Muốn thêm một file của bạn vào bản build, bạn
thêm một dòng vào `Makefile` của thư mục chứa nó, cạnh các dòng khác, kèm setting sẽ bật nó. Một thư mục mới thì
cần một dòng kết thúc bằng `/` trong `Makefile` của thư mục cha.

Trên đường đi ngược lên, mỗi thư mục gom các object file của nó vào một archive, `built-in.a`
([`Makefile.build`](uboot:scripts/Makefile.build#L382-L388)):

```
$ ar t build-qemu_arm/cmd/built-in.a | head -3
build-qemu_arm/cmd/boot.o
build-qemu_arm/cmd/bootm.o
build-qemu_arm/cmd/help.o
$ ar t build-qemu_arm/cmd/built-in.a | wc -l
61
```

Cả 61 object file mà `qemu_arm` build trong `cmd/` đều có trong danh sách này. Archive chỉ nặng 9.668 byte, vì
nó ghi tên các object file chứ không chứa nội dung của chúng. `drivers/built-in.a` ghi tên object file của mọi
thư mục con, nên linker nhận một archive cho mỗi thư mục trong `libs-y`.

## Link ra u-boot

Dòng `LD u-boot` chạy linker với archive của tất cả các thư mục ở trên cùng. Lệnh đầy đủ được lưu trong
`build-qemu_arm/.u-boot.cmd`. Rút gọn lại, nó như sau:

```
arm-linux-gnueabihf-ld ... --gc-sections ... -o u-boot -T u-boot.lds
    arch/arm/cpu/armv7/start.o --whole-archive arch/arm/cpu/built-in.a ...
    cmd/built-in.a common/built-in.a drivers/built-in.a ...
    --no-whole-archive ... -Map u-boot.map
```

`start.o`, code khởi động của CPU Armv7, được ghi riêng ra trước các archive
([`arch/arm/Makefile`](uboot:arch/arm/Makefile#L110)), vì linker script đặt code của nó ở gần đầu image.
`-T u-boot.lds` là tên linker script đó, file quyết định mỗi phần của chương trình nằm ở đâu trong bộ nhớ.
Mục 2.3 giải thích linker script, còn Mục 3.3 giải thích code khởi động.

Hai flag `--whole-archive` và `--gc-sections` quyết định những gì được vào U-Boot. [Hình 2.2-2](#fig-gc) cho thấy chúng làm gì
với `cmd/bdinfo.o`, object file của command `bdinfo`.

<figure class="figure" id="fig-gc" data-fig="gc"><svg viewBox="0 0 770 278" role="img" aria-label="Linker làm gì với cmd/bdinfo.o"><defs><marker id="ah-gc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="14" class="tb">cmd/built-in.a</text><rect x="0" y="26" width="140" height="202" rx="4" class="mem"/><rect x="8" y="36" width="124" height="28" rx="4" class="mem"/><text x="70" y="54" text-anchor="middle" class="code">boot.o</text><text x="70" y="90" text-anchor="middle" class="ts">⋮</text><rect x="8" y="113" width="124" height="28" rx="4" class="ub"/><text x="70" y="131" text-anchor="middle" class="code">bdinfo.o</text><text x="70" y="167" text-anchor="middle" class="ts">⋮</text><text x="70" y="212" text-anchor="middle" class="ts">61 object file</text><path d="M140,127 L262,127" class="ln" marker-end="url(#ah-gc)"/><text x="198" y="117" text-anchor="middle" class="code">--whole-archive</text><text x="198" y="145" text-anchor="middle" class="ts">lấy mọi file</text><text x="264" y="14" class="tb">cmd/bdinfo.o</text><rect x="264" y="26" width="190" height="202" rx="4" class="mem"/><rect x="272" y="33" width="174" height="28" rx="4" class="ub"/><text x="359" y="51" text-anchor="middle" class="code">do_bdinfo()</text><rect x="272" y="63" width="174" height="28" rx="4" class="ub"/><text x="359" y="81" text-anchor="middle" class="code">bdinfo_print_num_l()</text><rect x="272" y="93" width="174" height="28" rx="4" class="ub"/><text x="359" y="111" text-anchor="middle" class="code">bdinfo_print_num_ll()</text><rect x="272" y="133" width="174" height="28" rx="4" class="note"/><text x="359" y="151" text-anchor="middle" class="code">bdinfo_print_size()</text><rect x="272" y="163" width="174" height="28" rx="4" class="note"/><text x="359" y="181" text-anchor="middle" class="code">bdinfo_print_str()</text><rect x="272" y="193" width="174" height="28" rx="4" class="note"/><text x="359" y="211" text-anchor="middle" class="code">bdinfo_print_mhz()</text><text x="580" y="14" class="tb">u-boot</text><rect x="580" y="26" width="190" height="102" rx="4" class="mem"/><rect x="588" y="33" width="174" height="28" rx="4" class="ub"/><text x="675" y="51" text-anchor="middle" class="code">do_bdinfo()</text><rect x="588" y="63" width="174" height="28" rx="4" class="ub"/><text x="675" y="81" text-anchor="middle" class="code">bdinfo_print_num_l()</text><rect x="588" y="93" width="174" height="28" rx="4" class="ub"/><text x="675" y="111" text-anchor="middle" class="code">bdinfo_print_num_ll()</text><text x="580" y="164" class="tb">bị bỏ</text><rect x="580" y="174" width="190" height="102" rx="4" class="note"/><rect x="588" y="181" width="174" height="28" rx="4" class="note"/><text x="675" y="199" text-anchor="middle" class="code">bdinfo_print_size()</text><rect x="588" y="211" width="174" height="28" rx="4" class="note"/><text x="675" y="229" text-anchor="middle" class="code">bdinfo_print_str()</text><rect x="588" y="241" width="174" height="28" rx="4" class="note"/><text x="675" y="259" text-anchor="middle" class="code">bdinfo_print_mhz()</text><path d="M454,77 L578,77" class="ln" marker-end="url(#ah-gc)"/><text x="513" y="67" text-anchor="middle" class="code">--gc-sections</text><text x="513" y="95" text-anchor="middle" class="ts">có dùng</text><path d="M454,177 L517.0,177 L517.0,225 L578,225" class="ln dash" marker-end="url(#ah-gc)"/><text x="513" y="169" text-anchor="middle" class="ts">không ai dùng</text></svg><figcaption><span class="fig-num">Hình 2.2-2.</span> Linker làm gì với cmd/bdinfo.o.</figcaption></figure>

Bình thường, linker không lấy hết các object file trong một archive. Nó chỉ lấy những file có hàm hoặc biến mà phần code
đã lấy trước đó cần tới. Với U-Boot, làm vậy sẽ mất gần hết các command. U-Boot tìm command trong một danh sách, và trong
bản build `qemu_arm` không có code nào gọi tên `do_bdinfo()`, hàm chạy command `bdinfo`. Linker sẽ coi như không ai cần
`cmd/bdinfo.o` và để nó lại trong archive. Link theo cách này, `qemu_arm` chỉ còn 13 trong số 115 command.
`--whole-archive` bảo linker lấy mọi object file trong các archive, kể cả những file có vẻ không ai cần.

Lấy hết như vậy thì lại thừa. `cmd/bdinfo.o` có sáu hàm, mà `qemu_arm` chỉ dùng ba. `--gc-sections` bỏ ba hàm còn lại. Nó
bỏ được từng hàm một, vì flag `-ffunction-sections` trong lệnh biên dịch đặt mỗi hàm vào một phần riêng của object file, có
tên là `.text.` cộng với tên hàm ([`arch/arm/config.mk`](uboot:arch/arm/config.mk#L16-L21)). Vì vậy một hàm có thể đã được
biên dịch mà vẫn không có trong `u-boot.bin`.

Vì sao `do_bdinfo()` không bị bỏ, khi không có code nào gọi tên nó? Linker script yêu cầu giữ lại danh sách command, và
danh sách này trỏ tới `do_bdinfo()`. Mục 2.3 giải thích danh sách đó hoạt động ra sao.

Muốn biết một hàm có trong U-Boot hay không, hãy tìm nó trong `u-boot.map`, file map mà linker ghi ra cùng với `u-boot`.
File này dài 33.870 dòng, và có hai phần bạn cần biết:

- Phần bắt đầu bằng dòng `Discarded input sections` liệt kê những gì linker đã bỏ.
- Phần bắt đầu bằng dòng `Linker script and memory map` liệt kê những gì được giữ lại, theo thứ tự địa chỉ.

Lệnh dưới đây tìm hai dòng đó, cùng với hai hàm của `cmd/bdinfo.c`. Nó in kèm số dòng (`-n`) và dòng ngay sau (`-A1`):

```
$ grep -A1 -nE '^Discarded|^Linker|^ .text.(bdinfo_print_size|do_bdinfo)$' \
      build-qemu_arm/u-boot.map
573:Discarded input sections
574-
--
1160: .text.bdinfo_print_size
1161-                0x00000000       0x34 cmd/bdinfo.o
--
3956:Linker script and memory map
3957-
--
5435: .text.do_bdinfo
5436-                0x00014c38      0x390 cmd/bdinfo.o
```

`bdinfo_print_size()` ở dòng 1160, thuộc phần thứ nhất, nên nó đã bị bỏ. Linker không đặt nó vào đâu cả, và ghi địa chỉ là
0. Chỉ có code cho CPU MicroBlaze gọi hàm này. `do_bdinfo()` ở dòng 5435, thuộc phần thứ hai, nên nó có trong U-Boot. Nó
nằm ở địa chỉ `0x14c38` và dài `0x390` byte.

## Các file trong thư mục build

Bước link để lại một file tên là `u-boot`, ở định dạng ELF (Executable and Linkable Format). Nạp thẳng file này vào
board thì board không chạy được. `qemu_arm` bắt đầu bằng lệnh nằm ở byte đầu tiên của flash, mà file ELF lại bắt đầu bằng một header:

```
$ xxd -l 16 build-qemu_arm/u-boot
00000000: 7f45 4c46 0101 0100 0000 0000 0000 0000  .ELF............
```

CPU không biết header là gì, và sẽ chạy các byte này như những lệnh bình thường. Bạn có thể thử chạy QEMU với
`-bios build-qemu_arm/u-boot`. Màn hình sẽ không hiện gì cả.

Code và dữ liệu của U-Boot nằm phía sau header. [Hình 2.2-3](#fig-elf) cho thấy trong file ELF có những gì, và `OBJCOPY` lấy phần
nào.

<figure class="figure" id="fig-elf" data-fig="elf"><svg viewBox="0 0 770 212" role="img" aria-label="File ELF của qemu_arm và phần mà OBJCOPY lấy ra"><defs><marker id="ah-elf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="60" y="14" class="tb">u-boot, 8.582.640 byte</text><rect x="60" y="26" width="66" height="56" rx="4" class="mem"/><text x="93" y="52" text-anchor="middle" class="t">header</text><text x="93" y="68" text-anchor="middle" class="ts">.ELF</text><rect x="126" y="26" width="150" height="56" rx="4" class="ub"/><text x="201" y="52" text-anchor="middle" class="t">code và dữ liệu</text><text x="201" y="68" text-anchor="middle" class="ts">1.303.432 byte</text><rect x="276" y="26" width="384" height="56" rx="4" class="mem"/><text x="468" y="52" text-anchor="middle" class="t">thông tin debug</text><text x="468" y="68" text-anchor="middle" class="ts">6.840.900 byte</text><rect x="660" y="26" width="110" height="56" rx="4" class="mem"/><text x="715" y="52" text-anchor="middle" class="t">symbol</text><text x="715" y="68" text-anchor="middle" class="ts">310.804 byte</text><text x="523" y="102" text-anchor="middle" class="ts">chỉ dành cho công cụ trên PC</text><path d="M201.0,82 L201.0,148" class="ln" marker-end="url(#ah-elf)"/><text x="211" y="121" class="tb">OBJCOPY</text><rect x="126" y="150" width="150" height="56" rx="4" class="ub"/><text x="201" y="176" text-anchor="middle" class="t">code và dữ liệu</text><text x="201" y="192" text-anchor="middle" class="ts">1.303.432 byte</text><text x="290" y="174" class="tb">u-boot-nodtb.bin</text><text x="290" y="192" class="ts">bắt đầu bằng lệnh đầu tiên của U-Boot</text><text x="0" y="59" class="tb">CPU</text><path d="M32,54.0 L58,54.0" class="ln dash" marker-end="url(#ah-elf)"/><text x="66" y="183" class="tb">CPU</text><path d="M98,178.0 L124,178.0" class="ln" marker-end="url(#ah-elf)"/></svg><figcaption><span class="fig-num">Hình 2.2-3.</span> File ELF của qemu_arm và phần mà OBJCOPY lấy ra.</figcaption></figure>

`OBJCOPY` chép riêng phần code và dữ liệu sang `u-boot-nodtb.bin` ([`Makefile`](uboot:Makefile#L1645-L1647)). File mới bắt
đầu bằng lệnh đầu tiên của U-Boot, nên board chạy được nó, và nó chỉ bằng 15% file ELF. Phần lớn file ELF là thông tin
debug, thứ mà GDB cần để biết mỗi địa chỉ ứng với dòng code nào. Board không dùng tới thông tin này.

Bước tiếp theo tùy vào chỗ U-Boot tìm device tree. [Hình 2.2-4](#fig-outputs) cho thấy bước này ở cả hai bản build.

<figure class="figure" id="fig-outputs" data-fig="outputs"><svg viewBox="0 0 770 300" role="img" aria-label="Từ file ELF tới u-boot.bin"><defs><marker id="ah-outputs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="0" y="18" class="tb">qemu_arm</text><rect x="0" y="26" width="196" height="50" rx="4" class="mem"/><text x="98" y="49" text-anchor="middle" class="t">u-boot</text><text x="98" y="65" text-anchor="middle" class="ts">ELF, 8.582.640 byte</text><rect x="287" y="26" width="196" height="50" rx="4" class="ub"/><text x="385" y="49" text-anchor="middle" class="t">u-boot-nodtb.bin</text><text x="385" y="65" text-anchor="middle" class="ts">1.303.432 byte</text><path d="M196,51.0 L285,51.0" class="ln" marker-end="url(#ah-outputs)"/><text x="241.5" y="43" text-anchor="middle" class="ts">OBJCOPY</text><rect x="574" y="26" width="196" height="50" rx="4" class="ub"/><text x="672" y="49" text-anchor="middle" class="t">u-boot.bin</text><text x="672" y="65" text-anchor="middle" class="ts">1.303.432 byte</text><path d="M483,51.0 L572,51.0" class="ln" marker-end="url(#ah-outputs)"/><text x="528.5" y="43" text-anchor="middle" class="ts">COPY</text><text x="672" y="98" text-anchor="middle" class="ts">QEMU đưa device tree</text><text x="0" y="142" class="tb">Orange Pi PC</text><rect x="0" y="150" width="196" height="50" rx="4" class="mem"/><text x="98" y="173" text-anchor="middle" class="t">u-boot</text><text x="98" y="189" text-anchor="middle" class="ts">ELF, 5.701.956 byte</text><rect x="287" y="150" width="196" height="50" rx="4" class="ub"/><text x="385" y="173" text-anchor="middle" class="t">u-boot-nodtb.bin</text><text x="385" y="189" text-anchor="middle" class="ts">509.360 byte</text><path d="M196,175.0 L285,175.0" class="ln" marker-end="url(#ah-outputs)"/><text x="241.5" y="167" text-anchor="middle" class="ts">OBJCOPY</text><rect x="574" y="150" width="196" height="50" rx="4" class="ub"/><text x="672" y="173" text-anchor="middle" class="t">u-boot.bin</text><text x="672" y="189" text-anchor="middle" class="ts">539.664 byte</text><path d="M483,175.0 L572,175.0" class="ln" marker-end="url(#ah-outputs)"/><text x="528.5" y="167" text-anchor="middle" class="ts">CAT, COPY</text><rect x="327" y="230" width="196" height="44" rx="4" class="ub"/><text x="425" y="250" text-anchor="middle" class="t">u-boot.dtb</text><text x="425" y="266" text-anchor="middle" class="ts">30.304 byte</text><path d="M523,252 L528.5,252" class="ln"/><path d="M528.5,252 L528.5,179.0" class="ln" marker-end="url(#ah-outputs)"/><text x="425" y="292" text-anchor="middle" class="ts">device tree của board</text></svg><figcaption><span class="fig-num">Hình 2.2-4.</span> Từ file ELF tới u-boot.bin.</figcaption></figure>

QEMU đưa sẵn cho `qemu_arm` một device tree trong RAM, nên
`u-boot.bin` chỉ là bản chép của `u-boot-nodtb.bin`. Orange Pi PC thì mang device tree theo. `CAT` nối
`u-boot.dtb` vào sau code, và kết quả là `u-boot.bin` ([`Makefile`](uboot:Makefile#L1505-L1521)):

```
$ wc -c build-orangepi_pc/u-boot-nodtb.bin build-orangepi_pc/u-boot.dtb \
      build-orangepi_pc/u-boot.bin
 509360 build-orangepi_pc/u-boot-nodtb.bin
  30304 build-orangepi_pc/u-boot.dtb
 539664 build-orangepi_pc/u-boot.bin
...
```

Cộng hai kích thước đầu lại thì được kích thước thứ ba. Chương 4 giải thích U-Boot tìm device tree nằm sau code
của nó bằng cách nào.

Những file khác nằm ngay trong thư mục build là để người và công cụ đọc:

| File | Là gì |
|---|---|
| `u-boot` | file ELF. GDB, `addr2line` và `objdump` đọc file này |
| `u-boot.map` | file map của linker: mỗi hàm, mỗi biến nằm ở đâu, và cái gì đã bị bỏ |
| `System.map` | các symbol của `u-boot`, xếp theo địa chỉ, mỗi dòng một symbol |
| `u-boot.sym` | bảng symbol của `u-boot` theo cách `objdump -t` in ra |
| `u-boot.srec` | code của `u-boot` dưới dạng văn bản (Motorola S-record), cho những bộ nạp cần định dạng này |
| `u-boot.cfg` | mọi setting của bản build, mỗi setting một dòng `#define CONFIG_...`, gom trong một file |
| `u-boot.lds` | linker script mà bước link đã dùng |

## Lượt build SPL

Orange Pi PC cần thêm một chương trình nữa là SPL. Lượt build của nó bắt đầu từ một rule trong `Makefile` ở thư
mục gốc, rule này chạy [`make obj=spl -f scripts/Makefile.xpl`](uboot:Makefile#L2447-L2448). `Makefile.xpl` đặt
`PHASE_` thành `SPL_` ([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L63-L64)), nhờ vậy mọi `$(PHASE_)` trong các
Makefile đều chọn setting của SPL. Nó cũng có danh sách thư mục trên cùng riêng, ngắn hơn
([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L114-L135)). Còn `Makefile` trong các thư mục thì hai lượt dùng
chung. Mọi file của lượt này đều nằm trong `spl/`:

```
  CC      spl/drivers/serial/serial_ns16550.o
  ...
  AR      spl/drivers/serial/built-in.a
  ...
  LD      spl/u-boot-spl
  OBJCOPY spl/u-boot-spl-nodtb.bin
  SYM     spl/u-boot-spl.sym
  COPY    spl/u-boot-spl.bin
  MKIMAGE spl/sunxi-spl.bin
```

`spl/u-boot-spl.bin` nặng 18.920 byte, so với 539.664 byte của U-Boot proper. Các bước giống như bạn đã
thấy ở `qemu_arm`, chỉ có thêm dòng cuối, `MKIMAGE`.

## Header cho BootROM và cho SPL

`MKIMAGE` chạy `tools/mkimage`, một chương trình được build cho PC của bạn, chuyên gắn header vào đầu file. Bản
build Orange Pi PC dùng nó cho cả hai chương trình, vì code nạp chương trình nào cũng đọc header trước.

BootROM của Allwinner H3 chỉ nạp SPL nếu SPL bắt đầu bằng một header mà nó nhận ra. Hãy xem những byte đầu tiên của
`sunxi-spl.bin`:

```
$ xxd -l 48 build-orangepi_pc/spl/sunxi-spl.bin
00000000: 1600 00ea 6547 4f4e 2e42 5430 441c f503  ....eGON.BT0D...
00000010: 0060 0000 5350 4c02 0000 0000 0000 0000  .`..SPL.........
00000020: 2c00 0000 0000 0000 0000 0000 7375 6e38  ,...........sun8
```

`eGON.BT0` là dấu hiệu BootROM tìm, và header còn chứa checksum và độ dài của SPL. `mkimage` ghi header này rồi
đệm file cho tròn bội số của 8 KiB, nên 18.920 byte thành 24.576 byte
([`Makefile.xpl`](uboot:scripts/Makefile.xpl#L444-L457)).

U-Boot proper cũng có một header, để SPL đọc. `mkimage -l` in nó ra:

```
$ build-orangepi_pc/tools/mkimage -l build-orangepi_pc/u-boot.img
Image Name:   U-Boot 2026.10 for sunxi board
Created:      Mon Dec 21 20:32:04 2026
Image Type:   ARM U-Boot Firmware (uncompressed)
Data Size:    539664 Bytes = 527.02 KiB = 0.51 MiB
Load Address: 4a000000
Entry Point:  4a000000
```

Header dài 64 byte, và `u-boot.img` nặng 539.728 byte, bằng `u-boot.bin` cộng thêm 64 byte đó. SPL đọc
`Load Address` để biết chép U-Boot proper vào đâu trong DRAM, `Data Size` để biết chép bao nhiêu, và `Entry Point`
để biết nhảy tới đâu ([`spl_legacy.c`](uboot:common/spl/spl_legacy.c#L35-L63)). Địa chỉ này là
`CONFIG_TEXT_BASE`, địa chỉ mà U-Boot proper được link để chạy ở đó.

## binman

Gần cuối bản build Orange Pi PC có dòng `BINMAN .binman_stamp`. Binman là một công cụ của U-Boot, viết bằng Python,
dùng để ghép các file của bản build thành image mà bạn ghi vào board. Nó tạo ra `u-boot-sunxi-with-spl.bin`, file
mà [Mục 1.2](/understanding-uboot/vi/intro/lab-setup/#orange-pi-pc-trên-qemu) ghi vào `sd.img`.
[Hình 2.2-5](#fig-pipeline) cho thấy toàn bộ bản build Orange Pi PC, từ hai lượt build tới file này.

<figure class="figure" id="fig-pipeline" data-fig="pipeline"><svg viewBox="0 0 770 392" role="img" aria-label="Bản build Orange Pi PC, từ hai lượt build tới một image"><defs><marker id="ah-pipeline" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="40" y="0" width="320" height="48" rx="4" class="mem"/><text x="200" y="22" text-anchor="middle" class="t">lượt build SPL</text><text x="200" y="38" text-anchor="middle" class="ts">file trong spl/</text><path d="M200.0,48 L200.0,86" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="72" class="ts">LD, OBJCOPY</text><rect x="40" y="88" width="320" height="48" rx="4" class="ub"/><text x="200" y="110" text-anchor="middle" class="t">spl/u-boot-spl.bin</text><text x="200" y="126" text-anchor="middle" class="ts">18.920 byte</text><path d="M200.0,136 L200.0,186" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="156" class="ts">mkimage: header eGON,</text><text x="210" y="172" class="ts">BootROM đọc</text><rect x="40" y="188" width="320" height="48" rx="4" class="ub"/><text x="200" y="210" text-anchor="middle" class="t">spl/sunxi-spl.bin</text><text x="200" y="226" text-anchor="middle" class="ts">24.576 byte</text><rect x="410" y="0" width="320" height="48" rx="4" class="mem"/><text x="570" y="22" text-anchor="middle" class="t">lượt build U-Boot proper</text><text x="570" y="38" text-anchor="middle" class="ts">file ở thư mục gốc</text><path d="M570.0,48 L570.0,86" class="ln" marker-end="url(#ah-pipeline)"/><text x="580" y="72" class="ts">LD, OBJCOPY, CAT</text><rect x="410" y="88" width="320" height="48" rx="4" class="ub"/><text x="570" y="110" text-anchor="middle" class="t">u-boot.bin</text><text x="570" y="126" text-anchor="middle" class="ts">539.664 byte</text><path d="M570.0,136 L570.0,186" class="ln" marker-end="url(#ah-pipeline)"/><text x="580" y="156" class="ts">mkimage: header 64 byte,</text><text x="580" y="172" class="ts">SPL đọc</text><rect x="410" y="188" width="320" height="48" rx="4" class="ub"/><text x="570" y="210" text-anchor="middle" class="t">u-boot.img</text><text x="570" y="226" text-anchor="middle" class="ts">539.728 byte</text><rect x="40" y="300" width="210" height="40" rx="4" class="ub"/><text x="145" y="325" text-anchor="middle" class="t">sunxi-spl.bin</text><rect x="250" y="300" width="80" height="40" rx="4" class="note"/><text x="290" y="325" text-anchor="middle" class="t">0xff</text><rect x="330" y="300" width="400" height="40" rx="4" class="ub"/><text x="530" y="325" text-anchor="middle" class="t">u-boot.img</text><text x="40" y="356" text-anchor="middle" class="ts mono">0</text><text x="250" y="356" text-anchor="middle" class="ts mono">0x6000</text><text x="330" y="356" text-anchor="middle" class="ts mono">0x8000</text><text x="730" y="356" text-anchor="middle" class="ts mono">0x8bc50</text><text x="385" y="382" text-anchor="middle" class="tb">u-boot-sunxi-with-spl.bin, 572.496 byte</text><path d="M200.0,236 L200.0,298" class="ln" marker-end="url(#ah-pipeline)"/><path d="M570.0,236 L570.0,266 L530.0,266" class="ln"/><path d="M530.0,266 L530.0,298" class="ln" marker-end="url(#ah-pipeline)"/><text x="210" y="272" class="tb">binman</text></svg><figcaption><span class="fig-num">Hình 2.2-5.</span> Bản build Orange Pi PC, từ hai lượt build tới một image.</figcaption></figure>

Binman không nhận chỉ dẫn từ Makefile. Nó đọc chỉ dẫn từ device tree của board, nơi có một bản mô tả image. Mọi
board Allwinner dùng chung bản mô tả trong
[`sunxi-u-boot.dtsi`](uboot:arch/arm/dts/sunxi-u-boot.dtsi#L29-L41). Với board 32-bit, bản mô tả này yêu cầu
tạo file tên là `u-boot-sunxi-with-spl.bin`, điền `0xff` vào những chỗ trống, đặt `spl/sunxi-spl.bin` đầu tiên và dành
cho nó ít nhất `0x8000` byte, rồi đặt `u-boot.img` ngay sau. Với mỗi image tạo ra, binman ghi kèm một file map:

```
$ cat build-orangepi_pc/u-boot-sunxi-with-spl.map
ImagePos    Offset      Size  Name
00000000  00000000  0008bc50  u-boot-sunxi-with-spl
00000000   00000000  00008000  blob
00008000   00008000  00083c50  u-boot-img
```

SPL chiếm 32 KiB đầu, tính cả phần đệm, và `u-boot.img` bắt đầu ở `0x8000`. Con số này không do binman chọn. SPL
tìm U-Boot proper ở một sector mà `.config` cho biết:

```
$ grep -E 'RAW_MODE_U_BOOT_(SECTOR|DATA_PART_OFFSET)=' \
      build-orangepi_pc/.config
CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_SECTOR=0x40
CONFIG_SYS_MMCSD_RAW_MODE_U_BOOT_DATA_PART_OFFSET=0x10
```

SPL cộng hai số này lại ([`spl_mmc.c`](uboot:common/spl/spl_mmc.c#L424-L429)) và được sector `0x50`. Mỗi sector
512 byte, vậy là 40 KiB tính từ đầu thẻ. SPL bắt đầu ở 8 KiB, nên U-Boot proper phải nằm sau nó 32 KiB.
Nếu bạn đổi setting này, hãy sửa cả bản mô tả, vì con số `0x8000` được ghi thẳng vào đó.

Không có binman thì mỗi board cần Makefile rule riêng, hoặc một bản hướng dẫn riêng, để ghép image của nó. Binman
tách việc build khỏi việc đóng gói, và mô tả image của mọi board theo cùng một cách
([`binman.rst`](uboot:tools/binman/binman.rst#L54-L74)). Có những image cần cả file mà U-Boot không build, ví dụ
firmware của một dự án khác, và binman lấy các file đó vào giống như file của bản build.

:::note[Khi binman thiếu một file]
Các chip Allwinner 64-bit cần TF-A (Trusted Firmware-A). Bạn build TF-A riêng rồi đưa cho `make` bằng
`BL31=<đường dẫn>/bl31.bin`. Nếu build `orangepi_pc2_defconfig` với `CROSS_COMPILE=aarch64-linux-gnu-` mà không
có `BL31`, binman báo:

```
Image '...' is missing external blobs and is non-functional: atf-bl31
...
Some images are invalid
make[1]: *** [.../Makefile:1410: .binman_stamp] Error 103
```

`make` báo lỗi, nhưng `u-boot-sunxi-with-spl.bin` vẫn được ghi ra, với một file `bl31.bin` giả ở bên trong
([`Makefile`](uboot:Makefile#L1682-L1690)). Image đó không boot được. Một script build chỉ kiểm tra xem file có
tồn tại hay không sẽ không phát hiện ra.
:::

:::tip[Điểm chính]
- Kbuild đi xuống các thư mục theo danh sách `obj-y`. Tên kết thúc bằng `.o` là file cần biên dịch, tên kết thúc bằng
  `/` là thư mục cần đi vào. Mỗi thư mục gom các object file của nó vào `built-in.a`.
- Linker lấy mọi object file rồi bỏ những hàm không ai dùng. Trong `u-boot.map`, hàm bị bỏ nằm ở phần
  `Discarded input sections`, còn hàm được giữ nằm ở phần `Linker script and memory map`, kèm địa chỉ của nó.
- `u-boot` là file ELF cho GDB. `u-boot.bin` là file nạp vào board, có device tree nối ở cuối nếu board mang device
  tree theo.
- Lượt build SPL build cùng cây mã nguồn vào `spl/`. `mkimage` gắn header mà BootROM hoặc SPL đọc, và binman ghép
  các phần lại thành một image, theo mô tả trong device tree.
:::
