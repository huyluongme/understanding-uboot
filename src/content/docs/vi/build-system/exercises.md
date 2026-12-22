---
title: Bài tập
description: Năm bài tập trên lab của Chương 2, kèm đáp án.
post: "2.4"
uboot_version: v2026.10
draft: true
sidebar:
  order: 4
---

Các bài tập này cần những bản build từ [Mục 1.2](/understanding-uboot/vi/intro/lab-setup/), và mọi lệnh đều chạy từ
`u-boot/`. Bốn bài trong số này có sửa mã nguồn. Chúng build vào một thư mục riêng để `build-qemu_arm` giữ nguyên như
cũ. Bạn chỉ cần tạo thư mục này một lần:

```sh
make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
```

Từ đây trở xuống, "build `build-ex`" là chạy lệnh thứ hai. Cuối mỗi bài, hãy hoàn lại các thay đổi rồi mới sang bài
sau. Hãy viết ra câu trả lời của bạn trước khi mở đáp án trên trang.

## Một setting của riêng bạn

Bạn muốn `qemu_arm` in một lời chào khi khởi động, và muốn tắt được nó khi không cần. Để làm việc này, bạn cần một entry
trong file Kconfig, một file C, một dòng trong Makefile và một lời gọi hàm. Tất cả đều nằm trong
`board/emulation/qemu-arm/`.

Trong `Kconfig`, phía trên `config PRE_CON_BUF_ADDR`:

```
config BOARD_HELLO
	bool "Print a greeting at start-up"
```

Một file mới, `hello.c`:

```c
#include <stdio.h>

void board_hello(void)
{
	printf("Hello from hello.c\n");
}
```

Ở cuối `Makefile`:

```
obj-$(CONFIG_BOARD_HELLO) += hello.o
```

Trong `qemu-arm.c`, lời gọi hàm ở đầu [`board_late_init()`](uboot:board/emulation/qemu-arm/qemu-arm.c#L105):

```c
void board_hello(void);

int board_late_init(void)
{
	if (IS_ENABLED(CONFIG_BOARD_HELLO))
		board_hello();
```

1. Build `build-ex`. `make` dừng lại và hỏi bạn một câu. Nó muốn biết điều gì, và nếu chỉ bấm Enter thì bạn được gì?
2. Bản build này có biên dịch `hello.c` không? `qemu-arm.c` có gọi `board_hello()`, vậy vì sao bước link không báo lỗi?
3. Bật setting này mà không dùng menu, rồi build và chạy U-Boot. `make` biên dịch lại những file nào trong thư mục này?
   Lời chào được in ra khi U-Boot chạy trong flash hay trong RAM?

<details>
<summary>Đáp án</summary>

**1.** Nó muốn có giá trị cho setting mới, vì `.config` chưa có:

```
Print a greeting at start-up (BOARD_HELLO) [N/y/?] (NEW)
```

Chữ `N` viết hoa là giá trị bạn nhận được khi bấm Enter. Entry này không có `default`, nên setting ở trạng thái tắt, và
`.config` có thêm dòng `# CONFIG_BOARD_HELLO is not set`.

**2.** Không, trong những gì `make` in ra không có dòng `CC` nào cho `hello.o`. Bước link không báo lỗi vì lời gọi hàm
cũng không còn. `IS_ENABLED(CONFIG_BOARD_HELLO)` bằng 0, nên trình biên dịch bỏ lời gọi đó khỏi `qemu-arm.o`. Nếu không có
`if`, bạn sẽ gặp lỗi này:

```
...-ld.bfd: .../qemu-arm.o: in function `board_late_init':
.../qemu-arm.c:109:(...): undefined reference to `board_hello'
```

`undefined reference` nghĩa là có code gọi một hàm không có trong bản build. Hãy tìm file chứa hàm đó, rồi tìm dòng của nó
trong Makefile và setting ghi trên dòng này.

**3.** Cả hai file:

```
$ scripts/config --file build-ex/.config -e BOARD_HELLO
$ make O=build-ex CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
...
  CC      board/emulation/qemu-arm/qemu-arm.o
  CC      board/emulation/qemu-arm/hello.o
...
```

Lần này bạn không đụng tới `qemu-arm.c`. Nhưng file đó có hỏi `CONFIG_BOARD_HELLO`, và `make` ghi nhớ mỗi file dùng những
setting nào. Vì vậy sau khi đổi `.config`, bạn không cần chạy `make clean`.

Lời chào được in ra khi U-Boot chạy trong RAM, cũng như mọi dòng sau `DRAM:`:

```
Err:   serial,vidconsole
Hello from hello.c
No USB controllers found
```

Để hoàn lại, chạy `git checkout board/emulation/qemu-arm` rồi xóa `hello.c`.

</details>

## Tự ghép image cho thẻ SD

`make` dùng binman để ghép ra `u-boot-sunxi-with-spl.bin`. Bạn có tạo được file giống như vậy bằng `cp`, `cat` và vài công
cụ khác trên PC không? Nếu được, bạn biết chắc trên thẻ có những gì.

1. Image này gồm hai file nào của `build-orangepi_pc/`, và mỗi file bắt đầu ở offset nào?
2. Giữa hai file có bao nhiêu byte, và các byte đó chứa gì?
3. Hãy tạo file đó. Nó có giống file của binman không?
4. Nếu bỏ các byte nằm giữa hai file thì board sẽ thế nào?

`cmp` so sánh hai file. Với câu cuối, hãy ghi image của bạn vào `sd.img` bằng lệnh `dd` trong
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/#orange-pi-pc-trên-qemu), và nhớ ghi lại image đúng sau khi thử xong.

<details>
<summary>Đáp án</summary>

**1.** `spl/sunxi-spl.bin` bắt đầu ở 0, còn `u-boot.img` bắt đầu ở `0x8000`. File map mà binman ghi cho image,
`u-boot-sunxi-with-spl.map`, có cả hai offset này.

**2.** 8.192 byte, tất cả đều là `0xff`. `sunxi-spl.bin` dài 24.576 byte, còn `0x8000` là 32.768.

**3.** Có. `/dev/zero` cho ra các số 0, và `tr` đổi chúng thành `0xff`, viết ở hệ 8 là 377:

```
$ cp build-orangepi_pc/spl/sunxi-spl.bin my.bin
$ head -c 8192 /dev/zero | tr '\0' '\377' >> my.bin
$ cat build-orangepi_pc/u-boot.img >> my.bin
$ cmp my.bin build-orangepi_pc/u-boot-sunxi-with-spl.bin
$
```

`cmp` không in gì, nghĩa là hai file giống nhau.

**4.** SPL chạy, nhưng U-Boot proper thì không:

```
U-Boot SPL 2026.10 (Dec 13 2026 - 21:38:50 +0700)
DRAM: 1024 MiB
Failed to set core voltage! Can't set CPU frequency
Trying to boot from MMC1
```

BootROM tìm thấy SPL, vì SPL vẫn ở chỗ cũ. Sau đó SPL tìm `u-boot.img` ở vị trí 40 KiB tính từ đầu thẻ. Lúc này file đó bắt
đầu sớm hơn 8 KiB, nên SPL đọc phải một đoạn ở giữa file. Khi một board dừng lại sau dòng này, hãy so offset trong image
với sector trong `.config`.

</details>

## 64 KiB toàn số 0

Một mảng lớn có làm U-Boot to ra không? Thêm một mảng vào `cmd/version.c`, phía trên `do_version()`:

```c
static char scratch[64 * 1024];
```

Rồi in địa chỉ của nó trong `do_version()`, sau dòng `printf()` đầu tiên. Nếu không có gì dùng tới mảng này, trình biên
dịch sẽ bỏ nó đi:

```c
	printf("scratch at %p\n", scratch);
```

1. Build `build-ex` rồi so `u-boot.bin` của nó với file trong `build-qemu_arm`. Nó lớn hơn bao nhiêu?
2. Cho mảng một giá trị ban đầu, `static char scratch[64 * 1024] = { 1 };`, rồi build lại. Lần này nó lớn hơn bao nhiêu,
   và vì sao?
3. Trong hai cách, cách nào cần nhiều RAM hơn?

U-Boot chuyển lên gần đỉnh RAM, nên `relocaddr` trong `bdinfo` cho biết nó chiếm bao nhiêu RAM.

<details>
<summary>Đáp án</summary>

**1.** Lớn hơn 48 byte, 1.303.480 so với 1.303.432. Phần thêm này là của dòng `printf()`. Mảng không có giá trị ban đầu
nên nằm trong `.bss`. File map dành cho nó `0x10000` byte, nhưng `.bss` không có trong image:

```
$ grep '\.bss\.scratch' build-ex/u-boot.map
 .bss.scratch   0x0011b324    0x10000 cmd/version.o
```

**2.** Lớn hơn 65.584 byte, gồm 65.536 byte của mảng và 48 byte như trên. Bây giờ mảng có một phần tử khác 0, nên nó nằm
trong `.data`. Mọi thứ trong `.data` đều được lưu đầy đủ, kể cả các số 0:

```
$ grep '\.data\.scratch' build-ex/u-boot.map
 .data.scratch  0x001117d8    0x10000 cmd/version.o
```

**3.** Như nhau. Cả hai lần `relocaddr` đều là `0x7f6b6000`, thấp hơn 64 KiB so với `0x7f6c6000` của bản build bình thường.
Trong RAM, mảng vẫn chiếm 64 KiB dù nằm ở section nào. Chỉ có flash là khác. Nếu U-Boot không còn vừa trong flash của board,
hãy tìm những mảng lớn trong `.data`.

Để hoàn lại, chạy `git checkout cmd/version.c`.

</details>

## Bộ đếm bắt đầu từ 33

U-Boot gọi `dram_init()` mấy lần? Bạn đếm bằng một biến `static`, đặt ở đầu hàm này trong
[`qemu-arm.c`](uboot:board/emulation/qemu-arm/qemu-arm.c#L120):

```c
	static int calls;

	calls++;
	printf("dram_init: call %d\n", calls);
```

Build `build-ex` rồi chạy. Log chỉ có một dòng của `printf()` này, vậy hàm được gọi một lần. Nhưng con số lại sai:

```
DRAM:  dram_init: call 33
```

1. `calls` nằm trong section nào, và vì sao ở đây nó không bắt đầu bằng 0?
2. Số 33 từ đâu ra?
3. Viết `static int calls = 0;` thì có đỡ hơn không?
4. Trên Orange Pi PC, mấy dòng này đặt trong `dram_init()` của `board/sunxi/board.c` in ra `call 24`. Board này chạy từ
   DRAM, nên ở đây `calls++` có thay đổi bộ nhớ. Nó đã thay đổi cái gì? Board vẫn khởi động và vẫn ra tới prompt. Vậy mọi
   thứ có ổn không?

Với câu thứ hai, hãy tìm địa chỉ của `calls` trong `build-ex/u-boot.map`. Sau đó
`xxd -s <địa chỉ> -l 8 -e build-ex/u-boot.bin` cho bạn xem tám byte của image ở chỗ đó.

<details>
<summary>Đáp án</summary>

**1.** Nó nằm trong `.bss`. `dram_init()` chạy trước relocation, và lúc đó `.bss` chưa được xóa về 0. Địa chỉ của `calls`
nằm trong flash, ở chỗ của `.rel.dyn`.

**2.** Từ entry đầu tiên của `.rel.dyn`:

```
$ grep '\.bss\.calls' build-ex/u-boot.map
 .bss.calls.0   0x0011b270        0x4 board/emulation/qemu-arm/qemu-arm.o
$ xxd -s 0x11b270 -l 8 -e build-ex/u-boot.bin
0011b270: 00000020 00000017                     .......
```

Mỗi entry gồm hai số, một vị trí trong image và một loại. `calls` trùng với số đầu, `0x20`, bằng 32. `calls++` làm nó thành
33. Nếu bạn dùng trình biên dịch khác, `calls` có thể trùng với một entry khác, và bạn sẽ thấy một số khác.

**3.** Không. Biến được gán giá trị 0 cũng bắt đầu bằng 0, nên trình biên dịch vẫn đặt nó vào `.bss`. Kết quả vẫn là 33.

**4.** Nó đã thay đổi `.rel.dyn`. Trên board này, `calls` trùng với loại của entry đầu tiên. `0x17` nghĩa là ở vị trí đó có
một địa chỉ cần sửa. Sau `calls++` nó thành `0x18`, bằng 24. Code khởi động bỏ qua các entry thuộc loại khác
([`relocate.S`](uboot:arch/arm/lib/relocate.S#L111-L133)), như trong [Hình 2.4-1](#fig-relhit).

<figure class="figure" id="fig-relhit" data-fig="relhit"><svg viewBox="0 0 770 196" role="img" aria-label="Một entry của .rel.dyn bị sai loại"><defs><marker id="ah-relhit" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="40" y="30" class="tb">.rel.dyn</text><text x="480" y="30" class="tb">bản chép trong RAM</text><text x="235" y="14" text-anchor="middle" class="code">calls++</text><path d="M235.0,20 L235.0,42" class="ln" marker-end="url(#ah-relhit)"/><rect x="40" y="44" width="130" height="34" rx="0" class="mem"/><rect x="170" y="44" width="130" height="34" rx="0" class="run"/><text x="105" y="65" text-anchor="middle" class="code">0x4a000020</text><text x="235" y="65" text-anchor="middle" class="code">0x17 + 1</text><rect x="480" y="44" width="150" height="34" rx="0" class="note"/><text x="555" y="65" text-anchor="middle" class="code">0x4a000060</text><text x="640" y="65" class="ts mono">0x7df88020</text><path d="M304,61.0 L478,61.0" class="ln dash" marker-end="url(#ah-relhit)"/><text x="390" y="55" text-anchor="middle" class="ts">bị bỏ qua</text><rect x="40" y="78" width="130" height="34" rx="0" class="mem"/><rect x="170" y="78" width="130" height="34" rx="0" class="mem"/><text x="105" y="99" text-anchor="middle" class="code">0x4a000024</text><text x="235" y="99" text-anchor="middle" class="code">0x17</text><rect x="480" y="78" width="150" height="34" rx="0" class="ub"/><text x="555" y="99" text-anchor="middle" class="code">0x7df880c0</text><text x="640" y="99" class="ts mono">0x7df88024</text><path d="M304,95.0 L478,95.0" class="ln" marker-end="url(#ah-relhit)"/><text x="390" y="89" text-anchor="middle" class="ts">+ reloc off</text><rect x="40" y="112" width="130" height="34" rx="0" class="mem"/><rect x="170" y="112" width="130" height="34" rx="0" class="mem"/><text x="105" y="133" text-anchor="middle" class="code">0x4a000028</text><text x="235" y="133" text-anchor="middle" class="code">0x17</text><rect x="480" y="112" width="150" height="34" rx="0" class="ub"/><text x="555" y="133" text-anchor="middle" class="code">0x7df88120</text><text x="640" y="133" class="ts mono">0x7df88028</text><path d="M304,129.0 L478,129.0" class="ln" marker-end="url(#ah-relhit)"/><text x="390" y="123" text-anchor="middle" class="ts">+ reloc off</text><text x="105" y="164" text-anchor="middle" class="ts">⋮</text><text x="235" y="164" text-anchor="middle" class="ts">⋮</text><text x="555" y="164" text-anchor="middle" class="ts">⋮</text><text x="105" y="188" text-anchor="middle" class="ts">vị trí</text><text x="235" y="188" text-anchor="middle" class="ts">loại</text></svg><figcaption><span class="fig-num">Hình 2.4-1.</span> Một entry của .rel.dyn bị sai loại.</figcaption></figure>

Bạn thấy được điều này ở prompt, tại đoạn đầu của bản chép. Dưới đây là bản build bình thường, sau đó là bản có bộ đếm:

```
=> md.l 0x7df88020 4
7df88020: 7df88060 7df880c0 7df88120 7df88180  `..}...} ..}...}
```

```
=> md.l 0x7df88020 4
7df88020: 4a000060 7df880c0 7df88120 7df88180  `..J...} ..}...}
```

Vậy là không ổn. Số đầu tiên vẫn trỏ về chỗ cũ. Đó là địa chỉ của hàm xử lý undefined instruction (lệnh mà CPU không hiểu),
và U-Boot chỉ dùng tới nó khi CPU gặp một lệnh như thế. Cho tới lúc đó, không ai nhận ra lỗi này.

Muốn giữ một con số trước relocation, hãy dùng `gd`. Trên board chạy từ RAM, bạn cũng có thể tự đặt biến vào `.data` bằng
`static int calls __section(".data");`. Khi đó log in ra `call 1`.

Để hoàn lại, chạy `git checkout board/`.

</details>

## U-Boot khi thiếu KEEP

`KEEP` trong linker script trông như một chi tiết nhỏ. Hãy bỏ nó đi để xem có bao nhiêu thứ phụ thuộc vào nó. Trong
[`arch/arm/cpu/u-boot.lds`](uboot:arch/arm/cpu/u-boot.lds#L145-L147), sửa dòng nằm trong `__u_boot_list` thành:

```
		*(SORT(__u_boot_list*));
```

1. Build `build-ex`. Có lỗi nào không? `u-boot.bin` bây giờ lớn bao nhiêu?
2. Danh sách còn lại bao nhiêu command? Những command khác đi đâu?
3. Cả section `__u_boot_list` chỉ có 13.768 byte. Vậy vì sao image lại nhỏ đi gần một triệu byte?
4. Chạy thử. Thứ gì hỏng đầu tiên, và vì sao?

<details>
<summary>Đáp án</summary>

**1.** Không có lỗi, cũng không có cảnh báo. `u-boot.bin` chỉ còn 317.616 byte, so với 1.303.432 byte trước đó.

**2.** Không còn command nào:

```
$ arm-linux-gnueabihf-nm build-ex/u-boot | grep -c _u_boot_list_2_cmd_2_
0
```

Cả 115 command đều nằm ở phần đầu của `u-boot.map`, dưới dòng `Discarded input sections`.

**3.** Chỉ có entry của một command dẫn tới hàm của nó. Khi entry của `md` bị bỏ, không còn ai dùng `do_mem_md()`, nên linker
bỏ luôn hàm này, rồi tới những hàm chỉ có `do_mem_md()` gọi, và cứ thế tiếp tục. Với driver cũng vậy. Ba phần tư U-Boot có
mặt trong image chỉ nhờ các danh sách này.

**4.** Driver model hỏng trước tiên, trước cả banner:

```
initcall_run_f(): initcall initf_dm() failed
### ERROR ### Please RESET the board ###
```

Nó tìm driver đầu tiên của mình trong danh sách `driver`, mà danh sách này rỗng
([`dm_init()`](uboot:drivers/core/root.c#L114-L118)). Nếu một hàm bạn viết không có trong U-Boot dù file của nó đã được biên
dịch, hãy xem dưới dòng `Discarded input sections` trước tiên.

Để hoàn lại, chạy `git checkout arch/arm/cpu/u-boot.lds`.

</details>
