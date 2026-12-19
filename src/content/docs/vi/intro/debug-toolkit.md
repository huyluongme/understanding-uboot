---
title: "Bộ công cụ debug: GDB, QEMU và debug UART"
description: Đọc báo cáo crash, tìm dòng code gây lỗi và các hàm đã gọi tới nó, và cách xử lý khi U-Boot crash mà không in gì.
post: "1.5"
uboot_version: v2026.10
sidebar:
  order: 5
---

[Mục 1.4](/understanding-uboot/vi/intro/reading-the-source/) đã tìm code đằng sau những gì U-Boot in ra.
Mục này làm cho U-Boot crash hai lần và tìm dòng code gây lỗi của mỗi lần. Lần đầu U-Boot crash ở
prompt và còn in được báo cáo. Lần sau nó crash rất sớm lúc boot và không in báo cáo nào. Bạn cần bản
build `qemu_arm` và các lệnh GDB từ
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/#gắn-gdb-vào). Mọi lệnh trong mục này đều chạy từ
`u-boot/`.

## Crash ở prompt

Với `-m 1G`, RAM của `qemu_arm` kết thúc ở `0x7fffffff`, và ở địa chỉ kế tiếp, `0x80000000`, không có gì
cả. Chạy `qemu_arm`, dừng ở prompt rồi đọc từ địa chỉ đó:

```
=> md.l 0x80000000 1
data abort
pc : [<7f75b8b4>]	   lr : [<7f75b830>]
reloc pc : [<000958b4>]	   lr : [<00095830>]
sp : 7e564d88  ip : 00000030	 fp : 7e564d90
r10: 00000000  r9 : 7e685e80	 r8 : 80000000
r7 : 00000001  r6 : 00000004	 r5 : 7e564e11  r4 : 00000004
r3 : 7e564e08  r2 : 00000008	 r1 : fffffffe  r0 : 00000009
Flags: nZCv  IRQs off  FIQs off  Mode SVC_32
Code: e59d0000 e28dd050 e8bd8df0 e3560004 (05983000)
Resetting CPU ...

resetting ...


U-Boot 2026.10 (Dec 13 2026 - 21:38:29 +0700)
```

CPU không đọc được địa chỉ này. Nó bỏ dở việc đang làm và nhảy tới hàm xử lý lỗi của U-Boot,
[`do_data_abort()`](uboot:arch/arm/lib/interrupts.c#L198-L206). Hàm này in báo cáo rồi reset board. Với
một bug thật, địa chỉ như vậy phần lớn là do một con trỏ sai.

Hãy bắt đầu từ các phần sau của báo cáo:

- `data abort` là loại lỗi, nghĩa là CPU không đọc hoặc không ghi được một địa chỉ. Một loại
  khác là `prefetch abort`, khi CPU không lấy được lệnh kế tiếp để chạy, ví dụ sau khi gọi hàm qua một con trỏ
  hàm sai.
- `pc` (program counter) là địa chỉ của lệnh gây lỗi.
- `lr` (link register) là địa chỉ trả về của lần gọi hàm gần nhất.
- `reloc pc` và `lr` trên cùng dòng là hai địa chỉ trên trừ đi `reloc off`, khoảng cách giữa U-Boot
  trong flash và bản copy trong RAM. `bdinfo` đã in số này ở Mục 1.2.
- `r0` tới `r10` là các số mà CPU đang dùng. Địa chỉ sai nhiều khi nằm ngay trong một thanh ghi
  này, ở đây là `r8`.

## Từ địa chỉ tới dòng code

[Hình 1.5-1](#fig-lookup) đi từ địa chỉ trong báo cáo tới dòng code gây lỗi.

<figure class="figure" id="fig-lookup" data-fig="lookup"><svg viewBox="0 0 770 76" role="img" aria-label="Từ địa chỉ trong báo cáo tới một dòng code"><defs><marker id="ah-lookup" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="12" width="190" height="52" rx="4" class="mem"/><text x="95" y="34" text-anchor="middle" class="ts mono">0x7f75b8b4</text><text x="95" y="52" text-anchor="middle" class="ts">pc, trong bản copy ở RAM</text><rect x="290" y="12" width="190" height="52" rx="4" class="mem"/><text x="385" y="34" text-anchor="middle" class="ts mono">0x000958b4</text><text x="385" y="52" text-anchor="middle" class="ts">reloc pc, trong file ELF</text><rect x="570" y="12" width="200" height="52" rx="4" class="ub"/><text x="670" y="34" text-anchor="middle" class="ts mono">display_options.c:187</text><text x="670" y="52" text-anchor="middle" class="ts mono">hexdump_line()</text><path d="M190,38 L288,38" class="ln" marker-end="url(#ah-lookup)"/><path d="M480,38 L568,38" class="ln" marker-end="url(#ah-lookup)"/><text x="239" y="30" text-anchor="middle" class="ts">trừ</text><text x="239" y="55" text-anchor="middle" class="ts">reloc off</text><text x="524" y="30" text-anchor="middle" class="ts">addr2line</text></svg><figcaption><span class="fig-num">Hình 1.5-1.</span> Từ địa chỉ trong báo cáo tới một dòng code.</figcaption></figure>

File ELF `build-qemu_arm/u-boot` biết mỗi địa chỉ trong U-Boot đến từ dòng nào của mã nguồn. Địa chỉ
trong file này bắt đầu từ `TEXT_BASE`, ở đây là 0, và `reloc pc` là một địa chỉ như vậy. Tra nó bằng
`addr2line`, chương trình được cài cùng với cross compiler:

```
$ arm-linux-gnueabihf-addr2line -f -e build-qemu_arm/u-boot 0x958b4
hexdump_line
.../u-boot/build-qemu_arm/../lib/display_options.c:187
```

`-f` in thêm tên hàm. Đây là code ở dòng đó
([`display_options.c`](uboot:lib/display_options.c#L184-L187)):

```c showLineNumbers startLineNumber=184
	/* Copy from memory into linebuf and print hex values */
	for (i = 0; i < thislinelen; i++) {
		if (width == 4)
			x = lb.ui[i] = *(volatile uint32_t *)data;
```

`md.l` in các số 32-bit, mỗi số bốn byte. Dòng 187 đọc một số như vậy qua con trỏ `data`, và lần đọc đó
bị lỗi.

Hãy dùng file ELF của cùng lần build với `u-boot.bin` đã crash. Chỉ cần sửa một chỗ trong code là địa
chỉ của phần code phía sau thay đổi, và `addr2line` sẽ in ra một dòng sai mà không cảnh báo gì.

## GDB sau relocation

`hexdump_line()` chỉ in những gì nó nhận được, nên câu hỏi tiếp theo là hàm nào đã gọi nó. GDB trả lời
được, miễn là nó biết U-Boot đang chạy ở đâu. Ở Mục 1.2 GDB không biết, nên breakpoint ở
`board_init_r()` không bao giờ dừng. [Hình 1.5-2](#fig-symbols) cho thấy lý do và cách sửa.

<figure class="figure" id="fig-symbols" data-fig="symbols"><svg viewBox="0 0 770 260" role="img" aria-label="Địa chỉ của board_init_r() trong GDB trước và sau khi nạp lại"><defs><marker id="ah-symbols" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><rect x="0" y="4" width="375" height="250" rx="4" class="note"/><text x="187.5" y="24" text-anchor="middle" class="tb">địa chỉ lấy từ file ELF</text><rect x="12" y="100" width="130" height="74" rx="4" class="mem"/><text x="77" y="120" text-anchor="middle" class="tb">GDB</text><text x="77" y="140" text-anchor="middle" class="ts">breakpoint ở</text><text x="77" y="158" text-anchor="middle" class="ts mono">0x2b150</text><rect x="200" y="38" width="163" height="100" rx="4" class="mem"/><text x="210" y="56" class="ts">RAM, bản copy</text><rect x="210" y="62" width="143" height="66" rx="4" class="run"/><text x="281.5" y="80" text-anchor="middle" class="ts mono">board_init_r()</text><text x="281.5" y="98" text-anchor="middle" class="ts mono">0x7f6f1150</text><text x="281.5" y="117" text-anchor="middle" class="ta">đang chạy</text><rect x="200" y="152" width="163" height="90" rx="4" class="mem"/><text x="210" y="170" class="ts">flash, u-boot.bin</text><rect x="210" y="176" width="143" height="56" rx="4" class="ub"/><text x="281.5" y="198" text-anchor="middle" class="ts mono">board_init_r()</text><text x="281.5" y="217" text-anchor="middle" class="ts mono">0x2b150</text><path d="M142,150 L172,150 L172,204 L208,204" class="ln" marker-end="url(#ah-symbols)"/><text x="77" y="196" text-anchor="middle" class="tb">không bao giờ dừng</text><rect x="395" y="4" width="375" height="250" rx="4" class="note"/><text x="582.5" y="24" text-anchor="middle" class="tb">địa chỉ cộng thêm reloc off</text><rect x="407" y="100" width="130" height="74" rx="4" class="mem"/><text x="472" y="120" text-anchor="middle" class="tb">GDB</text><text x="472" y="140" text-anchor="middle" class="ts">breakpoint ở</text><text x="472" y="158" text-anchor="middle" class="ts mono">0x7f6f1150</text><rect x="595" y="38" width="163" height="100" rx="4" class="mem"/><text x="605" y="56" class="ts">RAM, bản copy</text><rect x="605" y="62" width="143" height="66" rx="4" class="run"/><text x="676.5" y="80" text-anchor="middle" class="ts mono">board_init_r()</text><text x="676.5" y="98" text-anchor="middle" class="ts mono">0x7f6f1150</text><text x="676.5" y="117" text-anchor="middle" class="ta">đang chạy</text><rect x="595" y="152" width="163" height="90" rx="4" class="mem"/><text x="605" y="170" class="ts">flash, u-boot.bin</text><rect x="605" y="176" width="143" height="56" rx="4" class="ub"/><text x="676.5" y="198" text-anchor="middle" class="ts mono">board_init_r()</text><text x="676.5" y="217" text-anchor="middle" class="ts mono">0x2b150</text><path d="M537,124 L567,124 L567,95 L603,95" class="ln" marker-end="url(#ah-symbols)"/><text x="472" y="196" text-anchor="middle" class="tb">dừng</text></svg><figcaption><span class="fig-num">Hình 1.5-2.</span> Địa chỉ của board_init_r() trong GDB trước và sau khi nạp lại.</figcaption></figure>

GDB lấy địa chỉ từ file ELF, và đó là địa chỉ trong flash. Sau relocation, CPU chạy bản copy trong RAM.
Vì vậy hãy bảo GDB quên các địa chỉ trong flash, rồi nạp lại file ELF với `reloc off` cộng vào từng địa
chỉ. Chạy QEMU với `-s -S` và chạy GDB như ở Mục 1.2, rồi gõ:

```
(gdb) target remote :1234
...
(gdb) symbol-file
Discard symbol table from `.../build-qemu_arm/u-boot'? (y or n) y
No symbol file now.
(gdb) add-symbol-file build-qemu_arm/u-boot -o 0x7f6c6000
add symbol table from file "build-qemu_arm/u-boot" with all sections offset by 0x7f6c6000
(y or n) y
...
(gdb) break board_init_r
Breakpoint 1 at 0x7f6f1150: file ../common/board_r.c, line 100.
(gdb) continue

Breakpoint 1, board_init_r (...) at ../common/board_r.c:100
100		gd->flags |= GD_FLG_RELOC | GD_FLG_FULL_MALLOC_INIT;
```

- `symbol-file` không kèm tên file sẽ bỏ hết các địa chỉ mà GDB đang có.
- `add-symbol-file` nạp file ELF, và `-o` (offset) là số cần cộng vào mỗi địa chỉ. Breakpoint giờ nằm ở
  `0x2b150 + 0x7f6c6000 = 0x7f6f1150`, và U-Boot dừng ở đó.

Offset lấy từ dòng `reloc off` của `bdinfo`. Nó phụ thuộc vào dung lượng RAM và kích thước của U-Boot,
nên hãy đọc lại sau khi đổi `-m` hoặc build lại. GDB tắt các breakpoint đã đặt trước khi nạp lại, nên
hãy đặt breakpoint sau bước này.

## Hàm nào đã gọi

`lr` trong báo cáo không cho biết hàm gọi. `0x95830` cũng nằm trong `hexdump_line()`, vì lần gọi hàm gần
nhất của nó là gọi `sprintf()`, vài dòng trước chỗ crash. Các hàm gọi nằm trên stack, và GDB đọc được
stack nếu dừng U-Boot trước lúc reset.

Chạy QEMU với `-s` nhưng không có `-S`, để U-Boot boot tới prompt. Chạy GDB, kết nối, rồi nạp symbol như
trên. Sau đó đặt breakpoint ở [`bad_mode()`](uboot:arch/arm/lib/interrupts.c#L53-L57), hàm chạy sau khi
in xong báo cáo và reset board:

```
(gdb) break bad_mode
Breakpoint 1 at 0x7f6c8418: file ../arch/arm/lib/interrupts.c, line 55.
(gdb) continue
```

Gõ lại `md.l 0x80000000 1` trong terminal của QEMU. Báo cáo hiện ra và GDB dừng lại. Lúc này CPU đang ở
trong code xử lý lỗi, nên hãy đặt `pc`, `lr` và `sp` (stack pointer) về giá trị trong báo cáo, lấy ở
dòng `pc :` và dòng `sp :`. Khi đó `bt` bắt đầu từ đoạn code đã crash (các tham số được lược bớt):

```
(gdb) set $pc = 0x7f75b8b4
(gdb) set $sp = 0x7e564d88
(gdb) set $lr = 0x7f75b830
(gdb) bt
#0  0x7f75b8b4 in hexdump_line (...) at ../lib/display_options.c:187
#1  0x7f75b9f0 in print_buffer (...) at ../lib/display_options.c:228
#2  0x7f6e2058 in do_mem_md (...) at ../cmd/mem.c:107
#3  0x7f6fa5a4 in cmd_call (...) at ../common/command.c:586
...
#11 0x7f6ed770 in main_loop () at ../common/main.c:86
...
#14 board_init_r (...) at ../common/board_r.c:806
#15 0x7f6c7d84 in _main () at ../arch/arm/lib/crt0.S:179
```

Đọc từ dưới lên. `board_init_r()` gọi `main_loop()`, hàm chạy dòng lệnh. Từ đó U-Boot gọi tới
`do_mem_md()`, hàm đằng sau `md` mà Mục 1.4 đã tìm ra. `do_mem_md()` gọi `print_buffer()`, và
`print_buffer()` gọi `hexdump_line()`, nơi U-Boot crash.

U-Boot crash vì con trỏ `data` ở dòng 187 chứa `0x80000000`, địa chỉ không có RAM. Giờ cần tìm xem số
này từ đâu ra. `hexdump_line()` và `print_buffer()` chỉ nhận con trỏ từ hàm gọi chúng, nên hãy xem
`do_mem_md()`, dòng `#2` trong danh sách. `frame 2` chuyển GDB tới hàm này, và `print` in giá trị các
biến của nó:

```
(gdb) frame 2
#2  0x7f6e2058 in do_mem_md (...) at ../cmd/mem.c:107
107		print_buffer(addr, buf, size, length, DISP_LINE_LEN / size);
(gdb) print buf
$1 = (const void *) 0x80000000
(gdb) print argv[1]
$2 = 0x7e6b9c38 "0x80000000"
```

- `buf` là con trỏ mà `do_mem_md()` truyền cho `print_buffer()`. Nó đã là `0x80000000`, nên
  `print_buffer()` và `hexdump_line()` không làm sai giá trị này.
- `argv` chứa các từ của lệnh bạn gõ ở prompt. `argv[0]` là `md.l`, còn `argv[1]` là địa chỉ cần đọc.
  `do_mem_md()` đổi `argv[1]` thành số, và số đó trở thành `buf`
  ([`cmd/mem.c`](uboot:cmd/mem.c#L93-L107)).

Vậy `0x80000000` đến từ lệnh `md.l 0x80000000 1` bạn gõ, và code của U-Boot không có bug. Với một bug
thật, cách tìm cũng như vậy: đi từ hàm bị crash lên từng hàm gọi nó và in con trỏ ra, cho tới khi thấy
giá trị sai bắt đầu từ đâu.

Xem xong, hãy thoát QEMU rồi chạy lại. U-Boot không chạy tiếp được sau khi bạn đã đổi `pc`, `sp` và
`lr`.

Chạy QEMU chỉ với `-s` cũng có ích khi U-Boot bị treo. Kết nối GDB, nạp symbol rồi gõ `bt` để xem U-Boot
kẹt ở đâu. Nếu thử lúc U-Boot đang ở prompt, bạn sẽ thấy `fgetc()` đang chờ phím.

## In thông tin từ code

Nhiều khi thêm một `printf()` nhanh hơn dùng debugger, và cách này dùng được cả trên board không gắn được
debugger.

### Các thông báo có sẵn trong code

Code của U-Boot có rất nhiều lời gọi `debug()`, và bản build bình thường không in gì từ chúng. Dòng
`#define LOG_DEBUG` ở đầu một file, phía trên các dòng `#include`, sẽ bật các lời gọi trong file đó
([`logging.rst`](uboot:doc/develop/logging.rst#L59-L70)). Thêm nó làm dòng 1 của `common/board_f.c`,
file chứa `board_init_f()`, rồi build vào một thư mục mới để `build-qemu_arm/` được giữ nguyên:

```sh
make O=build-debug CROSS_COMPILE=arm-linux-gnueabihf- qemu_arm_defconfig
make O=build-debug CROSS_COMPILE=arm-linux-gnueabihf- -j$(nproc)
qemu-system-arm -machine virt -m 1G -nographic -bios build-debug/u-boot.bin
```

```
U-Boot 2026.10-dirty (Dec 19 2026 - 13:33:48 +0700)

U-Boot code: 00000000 -> 0011B688  BSS: -> 0012A30C
DRAM:  Monitor len: 0012a30c
Ram top: 80000000
...
Reserving 1192k for U-Boot at: 7f6c5000
Reserving 16640k for malloc() at: 7e685000
...
Relocation Offset is: 7f6c5000
...
```

`-dirty` trong số phiên bản nghĩa là mã nguồn có thay đổi chưa commit. Các dòng mới cho thấy U-Boot tính
xem đặt bản copy và heap ở đâu trong RAM. `Relocation Offset` là số mà `add-symbol-file` cần, và ở đây
bạn có nó kể cả khi U-Boot crash trước lúc gõ được `bdinfo`. Nó khác với `0x7f6c6000` ở trên, vì các
thông báo thêm vào làm U-Boot lớn hơn.

### Thông báo của bạn

Bỏ dòng vừa thêm bằng `git checkout common/board_f.c`. Sau đó thêm một `printf()` ở đầu hàm
`board_init_f()`, cũng trong file này:

```diff
 	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
 	gd->boardf = &boardf;
 
+	printf("board_init_f: before the console\n");
+
 	initcall_run_f();
```

Build lại `build-debug` rồi chạy:

```
board_init_f: before the console


U-Boot 2026.10-dirty (Dec 19 2026 - 13:33:09 +0700)
```

Dòng này hiện ra phía trên banner, khi driver serial chưa chạy. Lúc đó `puts()` in như sau
([`console.c`](uboot:common/console.c#L774-L777)):

```c
	if (IS_ENABLED(CONFIG_DEBUG_UART) && !(gd->flags & GD_FLG_SERIAL_READY)) {
		printascii(s);
		return;
	}
```

Khi driver serial chưa sẵn sàng, chữ được gửi tới debug UART. Đó là vài hàm nhỏ ghi ký tự thẳng vào
thanh ghi của UART, không cần cả driver model lẫn device tree. Địa chỉ của các thanh ghi này là một
setting:

```
$ grep -E '^CONFIG_DEBUG_UART(_BASE|_PL011)?=' build-debug/.config
CONFIG_DEBUG_UART_BASE=0x9000000
CONFIG_DEBUG_UART=y
CONFIG_DEBUG_UART_PL011=y
```

`0x9000000` là địa chỉ trong `pl011@9000000`, cổng serial mà `dm tree` liệt kê ở Mục 1.3. Bản build của
Orange Pi PC không bật debug UART. Ở đó, chữ in sớm nằm chờ trong một buffer ở RAM
(`CONFIG_PRE_CONSOLE_BUFFER`) cho tới khi driver serial chạy, và sẽ mất nếu U-Boot crash trước lúc đó.
Phần comment ở đầu [`debug_uart.h`](uboot:include/debug_uart.h#L11-L33) liệt kê các setting để bật debug
UART cho một board.

## Khi không có báo cáo

Giờ hãy làm U-Boot crash trước khi in banner. Thêm một lần đọc từ địa chỉ trống vào sau `printf()` rồi
build lại:

```diff showLineNumbers startLineNumber=1081
+	printf("board_init_f: before the console\n");
+	*(volatile u32 *)0x80000000;
+
 	initcall_run_f();
```

Lần này bạn chỉ thấy dòng của `printf()`. Không có báo cáo, cũng không reset. QEMU có thể ghi lại chuyện
gì đã xảy ra. Với `-d int`, nó ghi lại mọi exception. CPU gọi những sự kiện làm nó phải dừng code đang
chạy, ví dụ data abort, là exception. `-D` đặt tên file log:

```sh
qemu-system-arm -machine virt -m 1G -nographic -bios build-debug/u-boot.bin \
    -d int -D qemu.log
```

Sau khoảng một giây, thoát QEMU bằng Ctrl-A rồi X, vì file log tăng thêm hàng chục megabyte mỗi giây.
Phần đầu của nó:

```
$ head -8 qemu.log
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x9600003f
...with DFSR 0x8 DFAR 0x80000000
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x9600007f
...with DFSR 0x801 DFAR 0xbadc0de
```

`DFAR` (Data Fault Address Register) là địa chỉ mà CPU không truy cập được. Data abort đầu tiên là lần
đọc bạn vừa thêm. Data abort thứ hai, với `0xbadc0de`, lặp lại cho tới khi bạn thoát. Nó đến từ đoạn
code xử lý data abort đầu tiên. Trước khi in báo cáo, đoạn code này lưu hai thanh ghi vào bộ nhớ. Địa
chỉ để lưu được hàm [`interrupt_init()`](uboot:arch/arm/lib/interrupts.c#L32-L42) điền vào khi U-Boot đã
boot gần xong. Trước lúc đó, ở chỗ này chỉ có giá trị tạm
[`0x0badc0de`](uboot:arch/arm/lib/vectors.S#L171-L178), nên việc lưu bị lỗi và gây ra data abort tiếp
theo.

GDB tìm ra được dòng gây lỗi. Lúc này U-Boot chưa relocate, nên địa chỉ trong file ELF vẫn khớp và không
cần nạp lại symbol. Chạy QEMU với `build-debug/u-boot.bin` và `-s -S`, rồi dừng ở `data_abort`, nơi bắt đầu xử lý
một data abort:

```
$ gdb-multiarch build-debug/u-boot
...
(gdb) target remote :1234
...
(gdb) break data_abort
Breakpoint 1 at 0x180: file ../arch/arm/lib/vectors.S, line 312.
(gdb) continue

Breakpoint 1, data_abort () at ../arch/arm/lib/vectors.S:312
312		get_bad_stack
(gdb) info line *($lr - 8)
Line 1082 of "../common/board_f.c" starts at address 0x2ab54 <board_init_f+40> and ends at 0x2ab58 <board_init_f+44>.
```

Khi có data abort, CPU ghi vào `lr` địa chỉ của lệnh gây lỗi cộng 8, nên `$lr - 8` là địa chỉ của lệnh
đó. Dòng 1082 của `common/board_f.c` là lần đọc bạn vừa thêm. Bỏ nó bằng
`git checkout common/board_f.c`.

## Khi nào dùng công cụ nào

[Hình 1.5-3](#fig-when) đặt các công cụ lên quá trình boot của `qemu_arm`, từ lúc reset tới prompt.

<figure class="figure" id="fig-when" data-fig="when"><svg viewBox="0 0 770 300" role="img" aria-label="Công cụ nào dùng được ở thời điểm nào khi boot"><defs><marker id="ah-when" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="118" y="31" class="ts">reset</text><path d="M118,44 L118,290" class="ln dash"/><text x="212" y="16" text-anchor="middle" class="ts">debug UART</text><text x="212" y="31" text-anchor="middle" class="ts">bắt đầu</text><path d="M212,44 L212,290" class="ln dash"/><text x="322" y="16" text-anchor="middle" class="ts">driver serial</text><text x="322" y="31" text-anchor="middle" class="ts">bắt đầu</text><path d="M322,44 L322,290" class="ln dash"/><text x="440" y="31" text-anchor="middle" class="ts">relocation</text><path d="M440,44 L440,290" class="ln dash"/><text x="590" y="31" text-anchor="middle" class="ts">interrupt_init()</text><path d="M590,44 L590,290" class="ln dash"/><text x="716" y="31" text-anchor="middle" class="ts">prompt</text><path d="M716,44 L716,290" class="ln dash"/><path d="M118,44 L768,44" class="ln" marker-end="url(#ah-when)"/><circle cx="118" cy="44" r="4" class="step"/><circle cx="212" cy="44" r="4" class="step"/><circle cx="322" cy="44" r="4" class="step"/><circle cx="440" cy="44" r="4" class="step"/><circle cx="590" cy="44" r="4" class="step"/><circle cx="716" cy="44" r="4" class="step"/><text x="0" y="82" class="t">boot log</text><text x="0" y="129" class="t">printf()</text><text x="0" y="176" class="t">báo cáo crash</text><text x="0" y="223" class="t">GDB</text><text x="0" y="270" class="t">QEMU -d int</text><rect x="322" y="60" width="118" height="34" rx="4" class="cover"/><rect x="322" y="60" width="118" height="34" rx="4" class="mem"/><text x="381" y="81" text-anchor="middle" class="ts">banner, DRAM:</text><rect x="440" y="60" width="150" height="34" rx="4" class="cover"/><rect x="440" y="60" width="150" height="34" rx="4" class="mem"/><text x="515" y="81" text-anchor="middle" class="ts">using memory ... Err:</text><rect x="590" y="60" width="126" height="34" rx="4" class="cover"/><rect x="590" y="60" width="126" height="34" rx="4" class="mem"/><text x="653" y="81" text-anchor="middle" class="ts">No USB, Net:</text><rect x="716" y="60" width="52" height="34" rx="4" class="cover"/><rect x="716" y="60" width="52" height="34" rx="4" class="mem"/><text x="742" y="81" text-anchor="middle" class="ts">=&gt;</text><rect x="212" y="107" width="110" height="34" rx="4" class="cover"/><rect x="212" y="107" width="110" height="34" rx="4" class="ub"/><text x="267" y="128" text-anchor="middle" class="ts">debug UART</text><rect x="322" y="107" width="446" height="34" rx="4" class="cover"/><rect x="322" y="107" width="446" height="34" rx="4" class="ub"/><text x="545" y="128" text-anchor="middle" class="ts">driver serial</text><rect x="118" y="154" width="472" height="34" rx="4" class="cover"/><rect x="118" y="154" width="472" height="34" rx="4" class="note"/><text x="354" y="175" text-anchor="middle" class="ts">không có báo cáo, U-Boot im lặng</text><rect x="590" y="154" width="178" height="34" rx="4" class="cover"/><rect x="590" y="154" width="178" height="34" rx="4" class="ub"/><text x="679" y="175" text-anchor="middle" class="ts">báo cáo trên màn hình</text><rect x="118" y="201" width="322" height="34" rx="4" class="cover"/><rect x="118" y="201" width="322" height="34" rx="4" class="ub"/><text x="279" y="222" text-anchor="middle" class="ts">địa chỉ lấy từ file ELF</text><rect x="440" y="201" width="328" height="34" rx="4" class="cover"/><rect x="440" y="201" width="328" height="34" rx="4" class="ub"/><text x="604" y="222" text-anchor="middle" class="ts">địa chỉ cộng thêm reloc off</text><rect x="118" y="248" width="650" height="34" rx="4" class="cover"/><rect x="118" y="248" width="650" height="34" rx="4" class="ub"/><text x="443" y="269" text-anchor="middle" class="ts">mọi exception</text></svg><figcaption><span class="fig-num">Hình 1.5-3.</span> Công cụ nào dùng được ở thời điểm nào khi boot.</figcaption></figure>

Tìm dòng cuối cùng U-Boot in ra trong hàng `boot log`, rồi nhìn xuống các hàng bên dưới. Nếu U-Boot crash
trước `interrupt_init()` thì không có báo cáo, khi đó hãy dùng `-d int` và breakpoint ở `data_abort`.
Trước relocation, GDB dùng file ELF như bình thường. Sau relocation, nó cần cộng thêm `reloc off`.

Sandbox không cần những bước này. Nó là một chương trình Linux, và
`gdb-multiarch --args ./build-sandbox/u-boot -D` debug nó như mọi chương trình khác.

:::note[Trên board thật]
Một JTAG probe thay chỗ của QEMU. JTAG (Joint Test Action Group) là cổng debug của chip, và một chương
trình trên PC như OpenOCD (Open On-Chip Debugger) nối nó với GDB. Các lệnh GDB vẫn giữ nguyên
([`gdb.rst`](uboot:doc/develop/gdb.rst#L24-L29)). Trên board thật không có `-d int`, nên bạn phải dựa
nhiều hơn vào debug UART.
:::

:::tip[Điểm chính]
- Tra `reloc pc` của báo cáo crash bằng `addr2line`, trong file ELF của cùng lần build.
- Sau relocation, nạp lại symbol bằng `symbol-file` và `add-symbol-file <file ELF> -o <reloc off>`.
- Để biết các hàm đã gọi, dừng ở `bad_mode()`, đặt `pc`, `sp` và `lr` về giá trị trong báo cáo, rồi gõ
  `bt`.
- `#define LOG_DEBUG` ở đầu một file bật các thông báo debug của file đó. Có debug UART thì `printf()`
  in được từ đầu hàm `board_init_f()`.
- Trước `interrupt_init()` không có báo cáo crash. Dùng `-d int` của QEMU và `info line *($lr - 8)` ở
  breakpoint `data_abort`.
:::
