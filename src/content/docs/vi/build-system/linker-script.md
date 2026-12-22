---
title: Linker script, section và linker list
description: Điều gì quyết định địa chỉ của mỗi hàm và mỗi biến trong U-Boot, và U-Boot tìm ra một command mà không code nào gọi tên bằng cách nào.
post: "2.3"
uboot_version: v2026.10
draft: true
sidebar:
  order: 3
---

`md` nhớ chỗ nó vừa dừng. Ở dấu nhắc tiếp theo, bạn không gõ gì mà chỉ bấm Enter thì nó in tiếp các địa chỉ sau đó.
Vậy nó phải giữ một địa chỉ trong một biến, và lần nào chạy nó cũng ghi vào biến này. Với `qemu_arm` thì chuyện này
hơi lạ, vì image của U-Boot nằm trong flash, gồm cả các biến, mà flash thì không ghi được như RAM. Mục này đi tìm biến
đó. Trong lúc tìm, bạn cũng sẽ thấy địa chỉ của mỗi hàm và mỗi biến từ đâu mà có, vì sao có những biến không chiếm chỗ
trong `u-boot.bin`, và U-Boot tìm ra hàm của `md` bằng cách nào khi không có code nào trong bản build gọi tên hàm đó. Bạn cần bản
build `qemu_arm` và Orange Pi PC từ [Mục 1.2](/understanding-uboot/vi/intro/lab-setup/). Mọi lệnh đều chạy từ
`u-boot/`.

## Các section trong object file

Code của `md` nằm trong `cmd/mem.c`, và các biến của nó cũng vậy ([`mem.c`](uboot:cmd/mem.c#L49-L50)):

```c
static ulong	dp_last_addr, dp_last_size;
static ulong	dp_last_length = 0x40;
```

`dp_last_addr` là địa chỉ mà lệnh `md` tiếp theo sẽ đọc. `dp_last_length` cho biết in ra bao nhiêu khi bạn không ghi
độ dài.

Trình biên dịch biến file này thành `cmd/mem.o`. Nó không biết những thứ trong đó sẽ nằm ở đâu trong bộ nhớ, nên nó
chia kết quả thành nhiều phần có tên, gọi là section, và bỏ trống địa chỉ. `size -A` liệt kê các section này. Những
section của `md` là:

```
$ arm-linux-gnueabihf-size -A build-qemu_arm/cmd/mem.o \
      | grep -E 'section|mem_md|dp_last|2_md'
section                          size   addr
.text.do_mem_md                   220      0
__u_boot_list_2_cmd_2_md           28      0
.data.dp_last_length                4      0
.bss.dp_last_size                   4      0
.bss.dp_last_addr                   4      0
```

Địa chỉ nào cũng là 0, vì chưa ai chọn địa chỉ cho chúng. Tên của một section bắt đầu bằng loại của nó, phần còn lại là
tên hàm hoặc tên biến nằm bên trong. Chương trình C nào cũng có bốn loại sau:

| Loại | Chứa gì | Của `md` |
|---|---|---|
| `.text` | code | `do_mem_md()`, hàm chạy command này |
| `.rodata` | hằng số và chuỗi | `"memory display"`, dòng help |
| `.data` | biến có giá trị ban đầu | `dp_last_length` |
| `.bss` | biến bắt đầu bằng 0 | `dp_last_addr`, `dp_last_size` |

Vì sao biến lại chia làm hai loại? Số `0x40` của `dp_last_length` phải được lưu trong image, nếu không U-Boot không
thể biết nó. Còn `dp_last_addr` không có giá trị trong mã nguồn, và theo quy định của C, một biến như vậy bắt đầu bằng 0.
Lưu toàn số 0 thì phí flash. Object file chỉ ghi lại rằng `.bss.dp_last_addr` cần bốn byte, còn code khởi động sẽ
điền số 0 vào vùng nhớ của `.bss` sau.

`__u_boot_list_2_cmd_2_md` thuộc một loại mà chỉ U-Boot mới có. Phần [Linker list](#linker-list) ở dưới giải thích nó.

## Linker script

Bản build `qemu_arm` ghép khoảng 470 object file, file nào cũng gồm nhiều phần như trên. Linker script quy định những
phần nào được gom lại với nhau và xếp theo thứ tự nào. Linker script cho Arm 32-bit là
[`arch/arm/cpu/u-boot.lds`](uboot:arch/arm/cpu/u-boot.lds). Trong đó có các dòng `#ifdef` như ở file C, nên `make` xử
lý những dòng này trước rồi ghi kết quả vào thư mục build. Kết quả cho `qemu_arm`, lược bớt những phần chưa cần tới,
như sau:

```
$ cat build-qemu_arm/u-boot.lds
...
SECTIONS
{
 . = 0x00000000;
 ...
 .text :
 {
  *(.vectors)
  arch/arm/cpu/armv7/start.o (.text*)
 }
 ...
 .text_rest :
 {
  *(.text*)
 }
 ...
 .data : {
  *(.data*)
 }
 ...
 __u_boot_list : {
  KEEP(*(SORT(__u_boot_list*)));
 }
 ...
 __image_copy_end = .;
 ...
}
```

Linker đọc từ trên xuống và xếp các section của chương trình nối tiếp nhau. Chỉ cần biết ba cách viết là bạn đọc được
gần hết file này:

- `.text_rest : { *(.text*) }` tạo ra section `.text_rest` của chương trình. Nó gom mọi phần có tên bắt đầu bằng
  `.text`. Dấu `*` đầu tiên nghĩa là lấy từ object file nào cũng được.
- `.` là địa chỉ mà linker đang xếp tới. Nó tăng lên sau mỗi phần.
- `__image_copy_end = .;` đặt tên cho địa chỉ hiện tại, để code dùng được.

[Hình 2.3-1](#fig-layout) đi theo các phần của ba object file vào chương trình. Các phần cùng loại được gom về một chỗ, dù
đến từ file nào.

<figure class="figure" id="fig-layout" data-fig="layout"><svg viewBox="0 0 770 392" role="img" aria-label="Từ ba object file tới một chương trình"><defs><marker id="ah-layout" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="192" y="0" width="180" height="72" rx="4" class="mem"/><text x="204" y="18" class="tb">vectors.o</text><rect x="0" y="88" width="180" height="274" rx="4" class="mem"/><text x="12" y="108" class="tb">serial_pl01x.o</text><rect x="192" y="88" width="180" height="274" rx="4" class="mem"/><text x="204" y="108" class="tb">cmd/mem.o</text><path d="M360,46 L608,46" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="29" width="156" height="34" rx="4" class="ub"/><text x="282" y="50" text-anchor="middle" class="code">_start</text><text x="491" y="38" text-anchor="middle" class="code">*(.vectors)</text><path d="M168,135 L204,135" class="ln"/><path d="M360,135 L608,135" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="118" width="156" height="34" rx="4" class="ub"/><text x="90" y="139" text-anchor="middle" class="code">pl01x_putc()</text><rect x="204" y="118" width="156" height="34" rx="4" class="ub"/><text x="282" y="139" text-anchor="middle" class="code">do_mem_md()</text><text x="491" y="127" text-anchor="middle" class="code">*(.text*)</text><path d="M168,185 L204,185" class="ln"/><path d="M360,185 L608,185" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="168" width="156" height="34" rx="4" class="ub"/><text x="90" y="189" text-anchor="middle" class="code">pl01x_serial_id</text><rect x="204" y="168" width="156" height="34" rx="4" class="ub"/><text x="282" y="189" text-anchor="middle" class="code">"memory display"</text><text x="491" y="177" text-anchor="middle" class="code">*(.rodata*)</text><path d="M360,235 L608,235" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="218" width="156" height="34" rx="4" class="ub"/><text x="282" y="239" text-anchor="middle" class="code">dp_last_length</text><text x="491" y="227" text-anchor="middle" class="code">*(.data*)</text><path d="M168,285 L204,285" class="ln"/><path d="M360,285 L608,285" class="ln" marker-end="url(#ah-layout)"/><rect x="12" y="268" width="156" height="34" rx="4" class="ub"/><text x="90" y="289" text-anchor="middle" class="code">U_BOOT_DRIVER()</text><rect x="204" y="268" width="156" height="34" rx="4" class="ub"/><text x="282" y="289" text-anchor="middle" class="code">U_BOOT_CMD()</text><text x="491" y="277" text-anchor="middle" class="code">KEEP(*(SORT(__u_boot_list*)))</text><path d="M360,335 L608,335" class="ln" marker-end="url(#ah-layout)"/><rect x="204" y="318" width="156" height="34" rx="4" class="ub"/><text x="282" y="339" text-anchor="middle" class="code">dp_last_addr</text><text x="491" y="327" text-anchor="middle" class="code">*(.bss*)</text><text x="690" y="13" text-anchor="middle" class="tb">u-boot</text><rect x="610" y="20" width="160" height="70" rx="0" class="ub"/><text x="690" y="44" text-anchor="middle" class="code">.text</text><text x="690" y="61" text-anchor="middle" class="ts mono">0x0</text><rect x="610" y="90" width="160" height="70" rx="0" class="ub"/><text x="690" y="133" text-anchor="middle" class="code">.text_rest</text><text x="690" y="150" text-anchor="middle" class="ts mono">0x1780</text><rect x="610" y="160" width="160" height="50" rx="0" class="ub"/><text x="690" y="183" text-anchor="middle" class="code">.rodata</text><text x="690" y="200" text-anchor="middle" class="ts mono">0xcda30</text><rect x="610" y="210" width="160" height="50" rx="0" class="ub"/><text x="690" y="233" text-anchor="middle" class="code">.data</text><text x="690" y="250" text-anchor="middle" class="ts mono">0x111578</text><rect x="610" y="260" width="160" height="50" rx="0" class="ub"/><text x="690" y="283" text-anchor="middle" class="code">__u_boot_list</text><text x="690" y="300" text-anchor="middle" class="ts mono">0x117b60</text><rect x="610" y="310" width="160" height="50" rx="0" class="note"/><text x="690" y="333" text-anchor="middle" class="code">.bss</text><text x="690" y="350" text-anchor="middle" class="ts mono">0x11b240</text><text x="690" y="380" text-anchor="middle" class="ts">không có trong u-boot.bin</text></svg><figcaption><span class="fig-num">Hình 2.3-1.</span> Từ ba object file tới một chương trình.</figcaption></figure>

Chỉ đoạn đầu của chương trình có thứ tự cố định. Khi `qemu_arm` khởi động, CPU chạy lệnh ở địa chỉ 0, byte đầu tiên của
image. Vì vậy script bắt đầu bằng `.vectors`, nơi có `_start`, lệnh đầu tiên của U-Boot
([`vectors.S`](uboot:arch/arm/lib/vectors.S#L85-L89)). Ngay sau đó là code khởi động trong `start.o`. Linker chỉ lấy mỗi
phần một lần, nên dòng `*(.text*)` ở dưới gom hết phần code còn lại.

Muốn tìm một hàm hoặc một biến, bạn không cần đọc script. `u-boot.map` cho biết mỗi phần nằm ở đâu:

```
$ grep -A1 -E '^ .(text.do_mem_md|data.dp_last_length|bss.dp_last_addr)$' \
      build-qemu_arm/u-boot.map
 .text.do_mem_md
                0x0001bffc       0xdc cmd/mem.o
--
 .data.dp_last_length
                0x00111b6c        0x4 cmd/mem.o
--
 .bss.dp_last_addr
                0x0011b78c        0x4 cmd/mem.o
```

## Địa chỉ bắt đầu từ đâu

Script trong bản build Orange Pi PC cũng ghi `. = 0x00000000;`. Thế nhưng ở đó `do_mem_md()` lại nằm tại `0x4a00eb90`.
Địa chỉ bắt đầu được lấy từ lệnh link:

```
$ grep -o -e '-Ttext [^ ]*' build-qemu_arm/.u-boot.cmd \
      build-orangepi_pc/.u-boot.cmd
build-qemu_arm/.u-boot.cmd:-Ttext 0x00000000
build-orangepi_pc/.u-boot.cmd:-Ttext 0x4a000000
```

`-Ttext` đặt địa chỉ cho `.text`, và mọi thứ sau `.text` nối tiếp theo đó. Con số này là `CONFIG_TEXT_BASE` trong
`.config` ([`Makefile`](uboot:Makefile#L1319)).

`CONFIG_TEXT_BASE` phải là nơi U-Boot nằm khi nó bắt đầu chạy. `qemu_arm` bắt đầu trong flash, ở địa chỉ 0. Với Orange
Pi PC, SPL nạp U-Boot vào `0x4a000000`. Nhiều chỗ trong image chứa địa chỉ của một hàm hoặc một biến, ví dụ một bảng
các hàm. Linker ghi những địa chỉ này, và tất cả đều tính từ con số trên. Nếu nó sai, code sẽ đọc và nhảy tới sai chỗ.
Build `qemu_arm` với `CONFIG_TEXT_BASE=0x10000` thì ngay cả banner cũng không hiện ra.

Các địa chỉ này chỉ đúng cho tới khi U-Boot chuyển chỗ. Sau khi U-Boot tự chép mình lên gần đỉnh RAM, các địa chỉ
bên trong bản chép vẫn trỏ về chỗ cũ. Để xử lý việc này, linker thêm một section nữa là `.rel.dyn`. Section này là danh
sách mọi chỗ trong image có chứa địa chỉ như vậy, với `qemu_arm` là 17.961 chỗ. Code khởi động đi hết danh sách và cộng
`reloc off` vào từng địa chỉ. Mục 3.6 đọc đoạn code đó.

## Các biến lúc U-Boot chạy

Giờ quay lại biến ở đầu mục. Có thể dùng `md` để xem các biến của nó. Hãy chạy `qemu_arm` với `-m 1G` và bắt
đầu bằng `dp_last_length`, ở địa chỉ mà file map cho biết. Nếu file map của bạn ghi địa chỉ khác, hãy dùng địa chỉ đó:

```
=> md.l 0x111b6c 1
00111b6c: 00000040                             @...
```

Địa chỉ này nằm trong flash. Nó chứa `0x40`, giá trị trong mã nguồn. Bản U-Boot ở RAM cũng có biến này, nằm cao hơn một
khoảng `reloc off`, ở đây là `0x7f6c6000`:

```
=> md.l 0x7f7d7b6c 1
7f7d7b6c: 00000001                             ....
```

Lần này là 1, vì lệnh `md` trước đó in một số. Đây là biến mà U-Boot đang dùng lúc chạy. Bản trong flash chỉ để lấy
giá trị ban đầu.

Vậy `dp_last_addr` phải nằm ở `0x11b78c + 0x7f6c6000`, là `0x7f7e178c`. Hãy in một đoạn bộ nhớ bất kỳ trước, rồi xem
ở đó có gì:

```
=> md.l 0x40000000 4
40000000: edfe0dd0 00001000 40000000 841b0000  ...........@....
=> md.l 0x7f7e178c 1
7f7e178c: 40000010                             ...@
```

Nó đây rồi. `0x40000010` là địa chỉ ngay sau 16 byte vừa in, chỗ mà lệnh `md` tiếp theo sẽ đọc. Còn trong flash, ở địa
chỉ của biến này có gì?

```
=> md.l 0x11b78c 1
0011b78c: 00000017                             ....
```

Không phải 0, cũng không phải một địa chỉ mà `md` đã in. Biến trong `.bss` không có trong image, nên các byte này thuộc
về thứ khác, đó là danh sách `.rel.dyn`. Hai section này có cùng địa chỉ `0x11b240`, và đây là chủ ý của người viết
script. Phần dành cho `.bss` nằm gần cuối script:

```
$ grep -A5 OVERLAY build-qemu_arm/u-boot.lds
 .bss ADDR(.rel.dyn) (OVERLAY): {
  __bss_start = .;
  *(.bss*)
  . = ALIGN(4);
  __bss_end = .;
 }
```

`ADDR(.rel.dyn)` là địa chỉ của `.rel.dyn`, nên `.bss` bắt đầu ở cùng một chỗ với nó. [Hình 2.3-2](#fig-run) cho thấy
vì sao hai section không vướng nhau.

<figure class="figure" id="fig-run" data-fig="run"><svg viewBox="0 0 770 330" role="img" aria-label="Từ image trong flash tới U-Boot đang chạy"><defs><marker id="ah-run" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="190" y="14" text-anchor="middle" class="tb">flash</text><text x="560" y="14" text-anchor="middle" class="tb">RAM</text><rect x="90" y="24" width="200" height="72" rx="0" class="ub"/><rect x="90" y="96" width="200" height="62" rx="0" class="ub"/><rect x="90" y="158" width="200" height="46" rx="0" class="ub"/><text x="190" y="57" text-anchor="middle" class="code">.text, .rodata</text><text x="190" y="74" text-anchor="middle" class="ts">code, hằng số</text><text x="190" y="122" text-anchor="middle" class="code">.data</text><text x="190" y="185" text-anchor="middle" class="code">__u_boot_list</text><text x="82" y="28" text-anchor="end" class="ts mono">0x0</text><text x="82" y="100" text-anchor="end" class="ts mono">0x111578</text><text x="82" y="162" text-anchor="end" class="ts mono">0x117b60</text><text x="82" y="208" text-anchor="end" class="ts mono">0x11b240</text><text x="82" y="304" text-anchor="end" class="ts mono">0x13e388</text><rect x="460" y="24" width="200" height="72" rx="0" class="ub"/><rect x="460" y="96" width="200" height="62" rx="0" class="ub"/><rect x="460" y="158" width="200" height="46" rx="0" class="ub"/><text x="560" y="57" text-anchor="middle" class="code">.text, .rodata</text><text x="560" y="74" text-anchor="middle" class="ts">code, hằng số</text><text x="560" y="122" text-anchor="middle" class="code">.data</text><text x="560" y="185" text-anchor="middle" class="code">__u_boot_list</text><text x="668" y="28" class="ts mono">0x7f6c6000</text><text x="668" y="100" class="ts mono">0x7f7d7578</text><text x="668" y="162" class="ts mono">0x7f7ddb60</text><text x="668" y="208" class="ts mono">0x7f7e1240</text><text x="668" y="266" class="ts mono">0x7f7eff0c</text><text x="190" y="142" text-anchor="middle" class="ts mono">dp_last_length = 0x40</text><text x="560" y="142" text-anchor="middle" class="ts mono">dp_last_length = 1</text><rect x="90" y="204" width="200" height="96" rx="0" class="mem"/><text x="190" y="256" text-anchor="middle" class="code">.rel.dyn</text><rect x="460" y="204" width="200" height="58" rx="0" class="mem"/><text x="560" y="228" text-anchor="middle" class="code">.bss</text><text x="560" y="248" text-anchor="middle" class="ts mono">dp_last_addr = 0x40000010</text><text x="560" y="280" text-anchor="middle" class="ts">ban đầu toàn số 0</text><path d="M290,90 L458,90" class="ln" marker-end="url(#ah-run)"/><circle cx="375" cy="90" r="9" class="step"/><text x="375" y="94" text-anchor="middle" class="stept">1</text><path d="M290,252 L335.0,252 L335.0,172 L458,172" class="ln" marker-end="url(#ah-run)"/><circle cx="395" cy="172" r="9" class="step"/><text x="395" y="176" text-anchor="middle" class="stept">2</text><circle cx="478" cy="224" r="9" class="step"/><text x="478" y="228" text-anchor="middle" class="stept">3</text></svg><figcaption><span class="fig-num">Hình 2.3-2.</span> Từ image trong flash tới U-Boot đang chạy.<ol><li>Chép mọi thứ nằm trước .rel.dyn sang RAM.</li><li>Sửa các địa chỉ trong bản chép, theo danh sách ở .rel.dyn.</li><li>Xóa .bss, nằm ngay sau bản chép.</li></ol></figcaption></figure>

U-Boot chỉ cần `.rel.dyn` một lần, để sửa bản chép, còn danh sách thì ở lại trong flash. Do đó trong RAM, chỗ ngay sau
bản chép còn trống, và `.bss` dùng chỗ này. Code khởi động xóa `.bss` về 0 ngay trước khi gọi `board_init_r()`
([`crt0.S`](uboot:arch/arm/lib/crt0.S#L178-L199)).

Code chạy trước thời điểm này, ví dụ `dram_init()`, không được dùng các biến đó. Nếu đọc một biến `.bss`, nó nhận được
một mẩu của `.rel.dyn`. Nếu ghi vào, nó có thể làm hỏng danh sách. Biến `.data` thì có sẵn giá trị, nhưng trên board chạy
từ flash, code không đổi được giá trị đó. Tài liệu về [`board_init_f()`](uboot:doc/develop/init.rst#L40-L48), hàm chạy
mọi việc trước relocation, có quy tắc cho chuyện này là chỉ dùng biến cục bộ và `gd`, một struct mà Mục 3.4 giải thích.

## Đặt tên cho địa chỉ

Code khởi động biết `.bss` bắt đầu và kết thúc ở đâu nhờ các tên trong linker script. Dòng dưới đây tính lượng RAM mà
U-Boot cần cho code và biến của nó, từ byte đầu tiên tới hết `.bss` ([`board_f.c`](uboot:common/board_f.c#L265-L270)):

```c
	gd->mon_len = (ulong)__bss_end - (ulong)_start;
```

Bạn sẽ không tìm thấy `__bss_end` trong file C nào. Nó đến từ dòng `__bss_end = .;` trong đoạn script ở trên. Nó chỉ là một địa chỉ,
`0x129f0c` với `qemu_arm`, và ở địa chỉ đó không có biến nào. Vì vậy U-Boot khai báo nó như một mảng,
`extern char __bss_end[];` ([`sections.h`](uboot:include/asm-generic/sections.h#L90-L98)). Trong C, tên của một mảng
đại diện cho địa chỉ của nó. Nếu khai báo là `extern ulong __bss_end;` thì cùng dòng code trên sẽ đọc bốn byte ở
`0x129f0c` rồi dùng bất cứ thứ gì đang nằm ở đó.

## Linker list

Còn một câu hỏi nữa. Từ chữ `md` bạn gõ, U-Boot tới được `do_mem_md()` bằng cách nào? U-Boot có một bảng gồm mọi command,
với `qemu_arm` là 115 command, và nó so chữ bạn gõ với từng tên trong bảng
([`find_cmd()`](uboot:common/command.c#L94-L134)). Có thể viết tay một bảng như vậy trong một file, với `#ifdef` quanh
mỗi command có thể tắt. Nhưng khi đó, ai thêm một command cũng phải sửa cả file này. U-Boot không có file nào như thế.
Bảng này do linker dựng lên.

`U_BOOT_CMD()` tạo ra một entry của bảng. Với `md`, macro này trở thành đoạn dưới đây, có rút gọn một chút. Muốn xem bản
gốc, hãy bảo `make` build `cmd/mem.i`, là `mem.c` ở dạng mà trình biên dịch nhận được:

```c
struct cmd_tbl _u_boot_list_2_cmd_2_md
	__attribute__((__aligned__(4)))
	__attribute__((__section__("__u_boot_list_2_cmd_2_md"))) = {
	"md", 3, cmd_always_repeatable, do_mem_md, "memory display", ...
};
```

Đây là một biến bình thường, một struct gồm tên command, hàm cần gọi và dòng help. Chỉ dòng cuối trước dấu `{` là
đặc biệt. Nó đưa biến ra khỏi `.data` và đặt vào một section riêng, có tên ghép từ tên danh sách là `cmd` và tên command
là `md`.

Script có một dòng cho tất cả các section này, `KEEP(*(SORT(__u_boot_list*)))`. `SORT` xếp chúng theo thứ tự của tên.
Tên của mọi command đều có phần đầu giống nhau, nên các entry của chúng nằm liền nhau, mỗi entry dài 28 byte. Nhiều
struct cùng kích thước nằm sát nhau như vậy là một mảng. [Hình 2.3-3](#fig-list) cho thấy mảng này hình thành ra sao.

<figure class="figure" id="fig-list" data-fig="list"><svg viewBox="0 0 770 372" role="img" aria-label="Linker dựng bảng command như thế nào"><defs><marker id="ah-list" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="415" y="14" text-anchor="middle" class="code">__u_boot_list_2_...</text><rect x="330" y="26" width="170" height="28" rx="0" class="note"/><text x="415" y="44" text-anchor="middle" class="code">cmd_1</text><text x="510" y="44" class="ts mono">0x117bc0</text><text x="318" y="44" text-anchor="end" class="ts">rỗng, chỗ bắt đầu</text><rect x="330" y="54" width="170" height="28" rx="0" class="ub"/><text x="415" y="72" text-anchor="middle" class="code">cmd_2_base</text><text x="510" y="72" class="ts mono">0x117bc0</text><rect x="330" y="82" width="170" height="28" rx="0" class="ub"/><text x="415" y="100" text-anchor="middle" class="code">cmd_2_bdinfo</text><text x="510" y="100" class="ts mono">0x117bdc</text><rect x="330" y="110" width="170" height="28" rx="0" class="mem"/><text x="415" y="129" text-anchor="middle" class="ts">⋮</text><rect x="330" y="138" width="170" height="28" rx="0" class="ub"/><text x="415" y="156" text-anchor="middle" class="code">cmd_2_md</text><text x="510" y="156" class="ts mono">0x1182dc</text><rect x="330" y="166" width="170" height="28" rx="0" class="mem"/><text x="415" y="185" text-anchor="middle" class="ts">⋮</text><rect x="330" y="194" width="170" height="28" rx="0" class="ub"/><text x="415" y="212" text-anchor="middle" class="code">cmd_2_mw</text><text x="510" y="212" class="ts mono">0x1183a0</text><rect x="330" y="222" width="170" height="28" rx="0" class="mem"/><text x="415" y="241" text-anchor="middle" class="ts">⋮</text><rect x="330" y="250" width="170" height="28" rx="0" class="ub"/><text x="415" y="268" text-anchor="middle" class="code">cmd_2_version</text><text x="510" y="268" class="ts mono">0x1187e4</text><rect x="330" y="278" width="170" height="28" rx="0" class="mem"/><text x="415" y="297" text-anchor="middle" class="ts">⋮</text><rect x="330" y="306" width="170" height="28" rx="0" class="ub"/><text x="415" y="324" text-anchor="middle" class="code">cmd_2_wget</text><text x="510" y="324" class="ts mono">0x118838</text><rect x="330" y="334" width="170" height="28" rx="0" class="note"/><text x="415" y="352" text-anchor="middle" class="code">cmd_3</text><text x="510" y="352" class="ts mono">0x118854</text><text x="318" y="352" text-anchor="end" class="ts">rỗng, chỗ kết thúc</text><rect x="0" y="64" width="214" height="46" rx="4" class="mem"/><text x="12" y="81" class="tb">cmd/bdinfo.c</text><text x="12" y="100" class="code">U_BOOT_CMD(bdinfo, ...)</text><path d="M214,96.0 L328,96.0" class="ln" marker-end="url(#ah-list)"/><rect x="0" y="120" width="214" height="102" rx="4" class="mem"/><text x="12" y="137" class="tb">cmd/mem.c</text><text x="12" y="156" class="code">U_BOOT_CMD(md, ...)</text><path d="M214,152.0 L328,152.0" class="ln" marker-end="url(#ah-list)"/><text x="12" y="212" class="code">U_BOOT_CMD(mw, ...)</text><path d="M214,208.0 L328,208.0" class="ln" marker-end="url(#ah-list)"/><rect x="0" y="232" width="214" height="46" rx="4" class="mem"/><text x="12" y="249" class="tb">cmd/version.c</text><text x="12" y="268" class="code">U_BOOT_CMD(version, ...)</text><path d="M214,264.0 L328,264.0" class="ln" marker-end="url(#ah-list)"/><path d="M600,68.0 L600,152.0" class="ln"/><path d="M600,140.0 L600,152.0" class="ln" marker-end="url(#ah-list)"/><text x="614" y="72" class="code">find_cmd()</text><text x="614" y="92" class="ts">so từng tên</text><text x="614" y="109" class="ts">từ trên</text><text x="614" y="126" class="ts">xuống</text></svg><figcaption><span class="fig-num">Hình 2.3-3.</span> Linker dựng bảng command như thế nào.</figcaption></figure>

Hình này cũng cho biết `_2_` trong các tên để làm gì. `cmd_1` và `cmd_3` là hai section rỗng. Khi xếp theo tên, chúng
đứng trước entry đầu tiên và sau entry cuối cùng, nên địa chỉ của chúng là hai đầu của mảng. Code C lấy hai địa chỉ này
bằng `ll_entry_start()` và `ll_entry_end()` ([`linker_lists.h`](uboot:include/linker_lists.h#L123-L172)).

`KEEP` có mặt ở đây vì `--gc-sections`, flag bỏ đi những gì không ai dùng. Không có code nào nhắc tới
`_u_boot_list_2_cmd_2_md`, nên nếu thiếu `KEEP`, linker sẽ bỏ entry này, và bỏ luôn `do_mem_md()`.

Bạn cũng xem được entry của `md`, trong flash và trong RAM:

```
=> md.l 0x1182dc 7
001182dc: 0010e54c 00000003 00034448 0001bffc  L.......HD......
001182ec: 000eb5f7 000eb606 00000000           ............
=> md.l 0x7f7de2dc 7
7f7de2dc: 7f7d454c 00000003 7f6fa448 7f6e1ffc  LE}.....H.o...n.
7f7de2ec: 7f7b15f7 7f7b1606 00000000           ..{...{.....
```

Số thứ tư là hàm cần gọi. Trong flash nó là `0x1bffc`, địa chỉ của `do_mem_md()` trong file map. Trong RAM nó là
`0x7f6e1ffc`, cũng hàm đó nhưng ở bản chép. Còn số `3` là số từ tối đa mà `md` nhận. Nó không phải địa chỉ, nên không có
trong `.rel.dyn` và vẫn giữ nguyên.

Driver cũng được tìm theo cách này. `U_BOOT_DRIVER()` đưa một entry vào danh sách `driver`, với `qemu_arm` có 52 entry.
Nhờ vậy, một command mới hoặc một driver mới chỉ cần file của nó và một dòng trong Makefile.

:::note[Trên board thật]
SPL có linker script riêng. Với Orange Pi PC, đó là
[`u-boot-spl.lds`](uboot:arch/arm/cpu/armv7/sunxi/u-boot-spl.lds#L16-L19), và script này còn ghi rõ có bao nhiêu bộ nhớ.
SPL được dùng 24.480 byte SRAM cho code và dữ liệu (`CONFIG_SPL_MAX_SIZE`), và một vùng DRAM cho `.bss`. SPL bạn đã
build chiếm 18.920 byte. Nếu bạn cho nó đọc được filesystem FAT (`CONFIG_SPL_FS_FAT`) và tối ưu code theo tốc độ
(`CONFIG_CC_OPTIMIZE_FOR_SPEED`), nó không còn vừa nữa:

```
...-ld.bfd: u-boot-spl section `.rodata' will not fit in region `.sram'
...-ld.bfd: region `.sram' overflowed by 2552 bytes
```

Bản build dừng ở đây. Đó là lý do script ghi rõ kích thước. Nếu không có nó, bạn chỉ phát hiện ra khi board không in gì
cả.
:::

:::tip[Điểm chính]
- Trình biên dịch chia code, hằng số và biến vào các section. Linker script gom các section cùng loại lại với nhau, theo
  thứ tự nó liệt kê, và `u-boot.map` cho biết mỗi section nằm ở đâu.
- `CONFIG_TEXT_BASE` là địa chỉ byte đầu tiên của U-Boot. Nó phải là nơi U-Boot nằm khi bắt đầu chạy.
- Các biến bắt đầu bằng 0 nằm trong `.bss`. Chúng không chiếm chỗ trong `u-boot.bin` và chỉ tồn tại sau relocation. Code
  chạy trước relocation không được dùng chúng.
- `U_BOOT_CMD()` và `U_BOOT_DRIVER()` đặt mỗi entry vào một section riêng. Linker xếp các section này theo tên, và các
  entry của một danh sách trở thành một mảng.
:::
