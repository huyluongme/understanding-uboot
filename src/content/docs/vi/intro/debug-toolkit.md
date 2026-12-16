---
draft: true
title: "Bộ công cụ debug: GDB, QEMU và debug UART"
description: Đọc báo cáo crash, tìm hàm gọi bằng GDB, chạy từng lệnh trong code khởi động, in ra trước khi có console, và log exception của QEMU.
post: "1.5"
uboot_version: v2026.10
sidebar:
  order: 5
---

Boot `qemu_arm64` như ở [bài 1.2](/understanding-uboot/vi/intro/lab-setup/), dừng ở prompt, rồi đọc
bốn byte ở một địa chỉ không được map gì:

```
=> md.l 0x5000000000 1
"Synchronous Abort" handler, esr 0x96000005, far 0x5000000000
elr: 00000000000a5618 lr : 00000000000a5568 (reloc)
elr: 000000007f534618 lr : 000000007f534568
x0 : 000000000000000b x1 : 0000000000000000
x2 : 00000000fffffffc x3 : 0000000000000020
...
x24: 0000000000000000 x25: 000000007e32dc18
x26: 0000005000000000 x27: 000000007e32dc7b
x28: 0000000000000008 x29: 000000007e32dbb0

Code: 17ffffc9 710012bf 93407f04 54000181 (b9400343) 
Resetting CPU ...

resetting ...


U-Boot 2026.10 (Dec 06 2026 - 16:47:36 +0700)
```

Sau đó U-Boot boot lại từ đầu. Trên arm64, một con trỏ hỏng ở bất kỳ đâu trong U-Boot cũng kết thúc
y như vậy. Bài này đọc báo cáo đó, tìm ra dòng code gây lỗi và các hàm đã gọi tới nó, rồi chuyển
sang trường hợp khó hơn mà [bài 3.2](/understanding-uboot/vi/boot-flow/armv7-primer/) đã nhắc: code chạy
trước khi có console, lúc U-Boot có khi không in nổi một báo cáo nào.

## Đọc báo cáo

Lệnh load thất bại, nên CPU nhận một synchronous exception: exception do chính lệnh đang chạy gây
ra, khác với interrupt. CPU nhảy tới entry dành cho loại exception đó trong bảng vector mà
`VBAR_EL1` trỏ tới (bài 3.2). Entry này
([exceptions.S](uboot:arch/arm/cpu/armv8/exceptions.S#L143-L147)) đẩy `x0`–`x30` và ba thanh ghi
hệ thống lên stack, theo bố cục của một `struct pt_regs`
([`_exception_entry`](uboot:arch/arm/cpu/armv8/exceptions.S#L48-L63) và
[`_save_el_regs`](uboot:arch/arm/cpu/armv8/exceptions.S#L75-L93)), rồi gọi
[`do_sync()`](uboot:arch/arm/lib/interrupts_64.c#L195-L207) với con trỏ tới vùng đó. `do_sync()` in
dòng đầu, [`show_regs()`](uboot:arch/arm/lib/interrupts_64.c#L84-L99) in phần còn lại, và `panic()`
kết thúc mọi thứ. `qemu_arm64` không bật `CONFIG_PANIC_HANG`, nên `panic()` reset board thay vì
treo ([panic.c](uboot:lib/panic.c#L21-L30)).

**`esr 0x96000005`** là `ESR_EL1`, Exception Syndrome Register, nơi CPU ghi lại lý do nó nhận
exception. Bit [31:26] là exception class: `0x96000005 >> 26` ra `0x25`,
[esr.h](uboot:arch/arm/include/asm/esr.h#L43-L48) gọi là `ESR_ELx_EC_DABT_CUR`, tức một data abort
(một lệnh load hoặc store thất bại) xảy ra ngay ở level mà code đang chạy. Với data abort, sáu bit
thấp là mã trạng thái lỗi (fault status code). `0x05` là `ESR_ELx_FSC_FAULT` (`0x04`, translation
fault) cộng với level, ở đây là 1, nằm trong hai bit thấp
([esr.h](uboot:arch/arm/include/asm/esr.h#L106-L115)): bảng dịch địa chỉ của MMU không có mục nào
cho địa chỉ này. Bit 6, bit "ghi chứ không phải đọc" (WnR), bằng 0, nên đây là một lần đọc. Các mã
khác bạn sẽ gặp là `0x0c`–`0x0f` (permission fault), `0x10` (external abort) và `0x21` (alignment
fault); hai trong số đó xuất hiện ở phần sau của bài.

**`far 0x5000000000`** là `FAR_EL1`, địa chỉ mà lần truy cập muốn tới.
[`dump_far()`](uboot:arch/arm/lib/interrupts_64.c#L39-L71) chỉ in nó với những exception class mà
giá trị này có nghĩa, và chỉ khi chạy ở EL1 hoặc EL2.

**`elr`** là `ELR_EL1`, địa chỉ của lệnh gây lỗi, còn **`lr`** là `x30`. Dòng thứ hai là địa chỉ lúc
chạy. Dòng đầu, có đánh dấu `(reloc)`, đã trừ đi `gd->reloc_off`, và `show_regs()` chỉ in dòng này
sau khi U-Boot đã relocate (`GD_FLG_RELOC`). `0x7f534618 - 0x7f48f000` là `0xa5618`, tức địa chỉ
link: địa chỉ mà file ELF và `System.map` dùng, nên đó là địa chỉ cần tra. Crash trước relocation
chỉ in một dòng, và trên `qemu_arm64` các địa chỉ trong đó đã là địa chỉ link sẵn, vì U-Boot được
link ở 0 và chạy ở 0.

**`x0`–`x29`** là các thanh ghi đa dụng tại thời điểm lỗi. `x30` chính là `lr` ở trên, còn `sp`
không được in. `x26` chứa `0x5000000000`, địa chỉ mà `md` đang đọc.

**`Code:`** là năm word lệnh, từ `elr - 16` tới lệnh gây lỗi, lệnh này nằm trong ngoặc
([`dump_instr()`](uboot:arch/arm/lib/interrupts_64.c#L73-L82)). Nhờ nó bạn kiểm tra được file ELF
sắp đem ra tra có đúng là bản build vừa crash không: disassemble cùng địa chỉ đó phải ra đúng những
word này.

## Từ địa chỉ ra dòng code

File ELF trong thư mục build có symbol và bảng số dòng. GDB đọc được chúng mà không cần target:

```
$ gdb-multiarch -q -batch -ex 'info line *0xa5618' -ex 'list *0xa5618' build-qemu_arm64/u-boot
Line 187 of "../lib/display_options.c" starts at address 0xa5618 <hexdump_line+288> and ends at 0xa5624 <hexdump_line+300>.
0xa5618 is in hexdump_line (../lib/display_options.c:187).
182			thislinelen = count;
183	
184		/* Copy from memory into linebuf and print hex values */
185		for (i = 0; i < thislinelen; i++) {
186			if (width == 4)
187				x = lb.ui[i] = *(volatile uint32_t *)data;
188			else if (MEM_SUPPORT_64BIT_DATA && width == 8)
189				x = lb.uq[i] = *(volatile ulong *)data;
190			else if (width == 2)
191				x = lb.us[i] = *(volatile uint16_t *)data;
```

`aarch64-linux-gnu-addr2line -f -e build-qemu_arm64/u-boot 0xa5618` cho ra cùng hàm và cùng dòng;
thêm `-i` thì nó liệt kê luôn các hàm mà đoạn code ở địa chỉ đó đã được inline vào, mà với `-Os` thì
thường không chỉ một. `objdump` cho thấy lệnh:

```
$ aarch64-linux-gnu-objdump -d --start-address=0xa560c --stop-address=0xa561c build-qemu_arm64/u-boot
...
   a560c:	710012bf 	cmp	w21, #0x4
   a5610:	93407f04 	sxtw	x4, w24
   a5614:	54000181 	b.ne	a5644 <hexdump_line+0x14c>  // b.any
   a5618:	b9400343 	ldr	w3, [x26]
```

Bốn word này khớp với phần cuối dòng `Code:`, vậy là đúng file ELF. `ldr w3, [x26]` load 32 bit từ
địa chỉ trong `x26`, mà báo cáo cho thấy là `0x5000000000`. `md.l` in từng word 32-bit, và
[`hexdump_line()`](uboot:lib/display_options.c#L185-L187) đọc lần lượt từng word với
`width == 4`.

## Ai đã gọi nó

`lr` không trả lời được câu này. `0xa5568` cũng nằm trong `hexdump_line()`, ngay sau lời gọi
`sprintf()` ở dòng 178. `x30` giữ địa chỉ trả về của lệnh `bl` gần nhất, mà tới lúc lỗi thì
`hexdump_line()` đã gọi những hàm khác rồi. Địa chỉ nó sẽ quay về nằm trên stack.

Nằm chỗ nào trên stack thì do quy ước. Một hàm do GCC biên dịch mà có gọi hàm khác sẽ mở đầu bằng
`stp x29, x30, [sp, #-N]!` và `mov x29, sp`, như bài 3.2 đã thấy ở `board_init_f()`. Sau hai lệnh
đó, `x29` trỏ tới một frame record 16 byte: `x29` của hàm gọi, rồi tới địa chỉ trả về của chính hàm
này. Mỗi record trỏ về record trước nó, nên các record tạo thành một danh sách liên kết chạy dọc
stack, và báo cáo cho ta đầu danh sách: `x29` là `0x7e32dbb0`.

Lúc bạn đọc được báo cáo thì board đã reset và stack đã mất, nên hãy lần danh sách này trong GDB,
dừng ở `do_sync()` trước khi nó in gì ra. Chạy QEMU với `-s` nhưng không có `-S`, để U-Boot boot tới
prompt, rồi attach GDB và nạp symbol ở offset relocation như
[bài 1.2](/understanding-uboot/vi/intro/lab-setup/#gdb-trên-qemu). Attach sẽ làm CPU dừng; `continue` cho
nó chạy tiếp:

```
(gdb) target remote :1234
(gdb) symbol-file
(gdb) add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
(gdb) break do_sync
(gdb) continue
```

Gõ lệnh `md.l` trong cửa sổ QEMU, GDB sẽ dừng:

```
Breakpoint 1, do_sync (pt_regs=0x7e32daa0) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
(gdb) bt
#0  do_sync (pt_regs=0x7e32daa0) at ../arch/arm/lib/interrupts_64.c:200
#1  0x000000007f491a0c in _restore_regs () at ../arch/arm/cpu/armv8/exceptions.S:146
Backtrace stopped: previous frame identical to this frame (corrupt stack?)
```

GDB dừng ở entry của bảng vector. Entry đó là assembly không có thông tin unwind, và thanh ghi của
đoạn code bị ngắt nằm trong `pt_regs`, chỗ GDB không nhìn tới. (Entry này không có symbol riêng nên
GDB đặt tên theo label gần nhất phía trước, `_restore_regs`; còn dòng 146 thì đúng: đó là lệnh
`bl do_sync`.) Nhưng các frame record vẫn còn trong bộ nhớ. Một vòng lặp ngắn bằng ngôn ngữ lệnh của
GDB lần theo chúng, bắt đầu từ `x29` đã lưu:

```
(gdb) set $f = pt_regs->regs[29]
(gdb) set $n = 0
(gdb) while $f != 0 && $n < 20
 >printf "%#lx: ", *(long *)($f + 8)
 >info symbol *(long *)($f + 8)
 >set $f = *(long *)$f
 >set $n = $n + 1
 >end
0x7f534778: print_buffer + 184 in section .text_rest
0x7f4af2e4: do_mem_md + 100 in section .text_rest
0x7f4ca498: cmd_process + 320 in section .text_rest
0x7f4bf7a4: run_list_real + 1776 in section .text_rest
0x7f4bf92c: parse_stream_outer + 328 in section .text_rest
0x7f4bfe70: parse_file_outer + 52 in section .text_rest
0x7f4c9914: cli_loop + 32 in section .text_rest
0x7f4bcb9c: main_loop + 92 in section .text_rest
0x7f4c0ae4: board_init_r + 892 in section .text_rest
0x7f492320: _main + 104 in section .text_rest
0xd5380000aa1e03fd: No symbol matches *(long *)($f + 8).
Cannot access memory at address 0x94000c71d50041c7
```

(Dùng `$f` chứ không dùng `$fp`, vì GDB đã dùng `$fp` cho frame pointer của frame đang chọn.) Đọc
từ dưới lên, đây là toàn bộ đường đi: `board_init_r()` gọi `main_loop()`, command line phân tích
`md.l`, [`do_mem_md()`](uboot:cmd/mem.c#L107) gọi `print_buffer()`, rồi hàm này gọi
`hexdump_line()`. Lấy bất kỳ địa chỉ nào ở đây trừ đi `0x7f48f000` là tra được như ở phần trước.

Hai dòng cuối cho thấy vì sao không tin được backtrace ở giai đoạn đầu. `_main + 104` là địa chỉ trả
về cũ đã gặp ở bài 1.2: `_main` tới `board_init_r()` bằng `b`, nên record này giữ giá trị `x30` còn
lại từ lệnh `bl` cuối cùng. Record kế tiếp nằm ở `0xf0`, và thứ vòng lặp đọc được ở đó không phải
địa chỉ trả về mà là hai lệnh trong flash, `aa1e03fd` (`mov x29, x30`) và `d5380000`
(`mrs x0, midr_el1`), phần đầu của `apply_core_errata` ở `0xf8`. `0xf0` là giá trị mà
`lowlevel_init` để lại trong `x29`, đúng cái bài 3.2 thấy khi GDB dừng ở `board_init_f()`.
[`_main`](uboot:arch/arm/lib/crt0_64.S#L67-L178) không bao giờ ghi vào `x29`, nên các hàm C đầu
tiên lưu giá trị sót lại đó làm frame của hàm gọi. Danh sách không có dấu kết thúc; thứ gì lần theo
nó cũng phải tự biết dừng, như biến đếm trong vòng lặp trên.

## Chạy từng lệnh trong code khởi động

Trước `_main` chưa có stack, và trong `start.S` GDB có ít thông tin hơn để dựa vào. `stepi` (`si`)
chạy một lệnh, `stepi 5` chạy năm lệnh, còn `display/i $pc` in lệnh kế tiếp mỗi lần dừng. Bắt đầu
từ reset vector, trong một phiên mới:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+display/i $pc
+stepi
57		b	save_boot_params
1: x/i $pc
=> 0x28 <reset>:	b	0x174 <save_boot_params>
+stepi
save_boot_params () at ../arch/arm/cpu/armv8/start.S:390
390		adrp	x9, saved_args
1: x/i $pc
=> 0x174 <save_boot_params>:	adrp	x9, 0x137000 <_u_boot_list_2_ut_lib_2_lib_test_alist_get+8>
```

Cái tên sau `0x137000` không có nghĩa gì. `adrp` cho ra địa chỉ của một trang 4 KiB (bài 3.2), và
GDB gọi tên mọi địa chỉ theo symbol gần nhất bên dưới nó. `x/6i $pc` disassemble trước vài lệnh mà
không chạy gì, còn `layout asm` (hoặc `layout split`, có thêm mã nguồn ở trên) hiện code trong một
cửa sổ chạy theo `pc`.

Có ba thứ ở đây hoạt động khác với khi debug code C.

`bt` bỏ cuộc ngay. Dừng ở `lowlevel_init`:

```
+bt
#0  lowlevel_init () at ../arch/arm/cpu/armv8/start.S:302
Backtrace stopped: not enough registers or memory available to unwind further
```

`start.o` không có thông tin unwind (`readelf -S` không thấy `.eh_frame` trong nó, trong khi
`board_f.o` thì có), và các hàm ở đây giữ địa chỉ trả về trong `x29` chứ không đẩy lên stack.

`nexti` (`ni`) không bước qua lời gọi hàm. Lệnh này lẽ ra chạy hết một `bl` rồi dừng ở lệnh ngay sau
nó. GDB nhận ra lời gọi hàm bằng cách so sánh frame, mà ở đây nó không dựng được frame, nên nó bước
luôn vào trong hàm:

```
Breakpoint 1, pie_fixup_done () at ../arch/arm/cpu/armv8/start.S:165
165		bl	apply_core_errata
+nexti
apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+p/x $x30
$2 = 0xec
+advance *0xec
pie_fixup_done () at ../arch/arm/cpu/armv8/start.S:175
175		bl	lowlevel_init
```

`advance *ADDR` chạy tới `ADDR` rồi dừng ở đó, và `x30` đang giữ đúng địa chỉ cần đưa cho nó.

`x/i` giải mã dữ liệu như thể đó là code. `_TEXT_BASE` là một word 64-bit trong `start.S` chứa
`CONFIG_TEXT_BASE`, ở đây bằng 0:

```
+x/2i &_TEXT_BASE
   0x8 <_TEXT_BASE>:	udf	#0
   0xc <_TEXT_BASE+4>:	udf	#0
+x/gx &_TEXT_BASE
0x8 <_TEXT_BASE>:	0x0000000000000000
```

`objdump` in cùng những byte đó thành `.word 0x00000000`, vì file ELF có mapping symbol đánh dấu chỗ
bắt đầu dữ liệu và chỗ code tiếp tục (`readelf -s` liệt kê `$d` ở `0x8` và `$x` ở `0x28`). `x/i` của
GDB bỏ qua chúng. Gặp một lệnh `udf` giữa một hàm trong GDB thì nhiều khả năng đó là literal pool
hoặc một word dữ liệu, giống những word bài 3.2 đã thấy sau `_main`.

Sang tới code C thì GDB có thông tin unwind và `bt` chạy được, kể cả qua những hàm đã bị `-Os`
inline. Đặt breakpoint ở `initf_dm` trong bản build mặc định:

```
#0  initf_dm () at ../common/board_f.c:861
#1  initcall_run_f () at ../common/board_f.c:945
#2  board_init_f (boot_flags=<optimized out>) at ../common/board_f.c:1081
#3  0x00000000000032e0 in _main () at ../arch/arm/lib/crt0_64.S:98
```

`pc` là `0x31288`, nằm bên trong `board_init_f()`: `initf_dm()` và `initcall_run_f()` đã được inline
vào đó, nên ba frame trên cùng thật ra là cùng một đoạn code, và GDB dựng lại các lời gọi đã inline
từ thông tin debug.

## In ra trước khi có console: debug UART

Driver serial là một device trong Driver Model của U-Boot (`dm tree` ở bài 1.3), được probe trong
`serial_init()`, một trong các init call của `board_init_f()`. Ngay sau nó là `console_init_f()` và
`display_options()`, hàm in banner ([board_f.c](uboot:common/board_f.c#L961-L963)). Trước đó,
`printf()` không có driver nào để in ra.

Thay vào đó nó làm gì thì nằm trong `putc()` và `puts()`
([console.c](uboot:common/console.c#L733-L737)):

```c
	/* if we don't have a console yet, use the debug UART */
	if (IS_ENABLED(CONFIG_DEBUG_UART) && !(gd->flags & GD_FLG_SERIAL_READY)) {
		printch(c);
		return;
	}
```

`serial_init()` bật `GD_FLG_SERIAL_READY` khi đã tìm được device làm console
([serial-uclass.c](uboot:drivers/serial/serial-uclass.c#L203-L205)). Trước lúc đó, mọi thứ in ra đều
đi qua debug UART: một nhóm hàm khai báo trong
[`include/debug_uart.h`](uboot:include/debug_uart.h#L51-L112) (`debug_uart_init()`, `printch()`,
`printascii()`, `printhex2()` tới `printhex8()`, `printdec()`), ghi thẳng vào thanh ghi của UART ở
một địa chỉ cố định đặt trong Kconfig. Không Driver Model, không device tree, không `malloc()`. Driver
serial nào hỗ trợ thì định nghĩa hai hàm, `_debug_uart_init()` và `_debug_uart_putc()`, phần còn lại
do macro `DEBUG_UART_FUNCS` dựng lên từ hai hàm đó. Với PL011, tất cả chỉ khoảng ba mươi dòng
([serial_pl01x.c](uboot:drivers/serial/serial_pl01x.c#L434-L463)).

`qemu_arm64_defconfig` bật tính năng này, trỏ vào con PL011 mà bài 1.4 tìm thấy trong device tree ở
`0x9000000` ([defconfig](uboot:configs/qemu_arm64_defconfig#L11-L16) và
[dòng 66-67](uboot:configs/qemu_arm64_defconfig#L66-L67)). (Tài liệu của board,
[`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L274-L282), ghi `PL010`; defconfig dùng
`PL011`.) `_main` gọi `debug_uart_init()` ngay khi có `gd`, trước `board_init_f()`
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L93-L95)), nên trên board này một `printf()` bình thường
đã chạy được từ dòng đầu tiên của `board_init_f()`.

Để thấy tận mắt, tạo thêm một thư mục build với một option nữa, `CONFIG_DEBUG_UART_ANNOUNCE`, option
này in một dấu hiệu khi debug UART bắt đầu chạy ([debug_uart.h](uboot:include/debug_uart.h#L114-L118)).
`scripts/config` sửa file `.config` từ command line; bản thân Kconfig là chủ đề của bài 2.1. Từ
`u-boot/`:

```sh
make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- qemu_arm64_defconfig
scripts/config --file build-dbg/.config -e DEBUG_UART_ANNOUNCE
make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
```

Rồi thêm một dòng vào `board_init_f()` trong `common/board_f.c`:

```diff
 	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
 	gd->boardf = &boardf;
 
+	printf("board_init_f: gd at %p\n", gd);
+
 	initcall_run_f();
```

Build bằng `make O=build-dbg CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc)` và chạy QEMU với
`-bios build-dbg/u-boot.bin`:

```

<debug_uart>
board_init_f: gd at 00000000401fddf0


U-Boot 2026.10-dirty (Dec 06 2026 - 22:21:49 +0700)

DRAM:  1 GiB
```

Cả hai dòng đều ra trước banner. (`-dirty` nghĩa là cây mã nguồn có thay đổi chưa commit.)

Giờ tắt debug UART đi (`scripts/config --file build-dbg/.config -d DEBUG_UART`, rồi `olddefconfig`
và build lại). Dòng `printf()` vẫn hiện, ở đúng chỗ cũ. Đó là cơ chế thứ hai: `qemu_arm64` còn có một
pre-console buffer, vì `ARCH_QEMU` imply `PRE_CONSOLE_BUFFER`
([arch/arm/Kconfig](uboot:arch/arm/Kconfig#L1114)). Khi không có debug UART, `putc()` cất các ký tự
vào RAM ở `CONFIG_PRE_CON_BUF_ADDR`, trên board này là `0x40100000`
([Kconfig](uboot:board/emulation/qemu-arm/Kconfig#L17-L19)), và `console_init_f()` in chúng ra khi
driver serial đã chạy ([console.c](uboot:common/console.c#L1034-L1043)).

Khác biệt lộ ra khi U-Boot không đi được tới đó. Thêm một lần đọc từ địa chỉ không được map ngay sau
`printf()`:

```diff
 	printf("board_init_f: gd at %p\n", gd);
+	(void)*(volatile u32 *)0x5000000000UL;
```

Có debug UART, output là dấu `<debug_uart>` và dòng `printf()`, rồi không còn gì nữa. Không có debug
UART thì chẳng có output nào: dòng đó vẫn nằm trong buffer lúc U-Boot dừng.

Trong cả hai trường hợp, báo cáo "Synchronous Abort" đều không xuất hiện. Exception handler vẫn là
đoạn code đã chạy ở prompt, và `printf()` dùng được từ sớm như vậy, dòng ngay trước đó đã chứng minh.
Có chuyện khác đang xảy ra, và U-Boot không nói được là chuyện gì.

## Khi không in ra được gì: góc nhìn của QEMU

QEMU thấy mọi exception mà nó đưa vào CPU, và `-d int` ghi log chúng. Thêm `-D` để ghi log ra file
thay vì ra terminal:

```sh
qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic \
    -bios build-qemu_arm64/u-boot.bin -d int -D qemu.log
```

Với lần crash ở prompt, log kể lại đúng câu chuyện trong báo cáo của U-Boot, theo cách nói của
QEMU:

```
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000005
...with FAR 0x5000000000
...with SPSR 0x600002c5
...with ELR 0x7f534618
...to EL1 PC 0x7f491a00 PSTATE 0x3c5
Taking exception 11 [Hypervisor Call] on CPU 0
...from EL1 to EL2
...with ESR 0x16/0x5a000000
...handled as PSCI call
```

Class (`0x25`), `ESR`, `FAR` và `ELR` là các giá trị trong báo cáo. `PC 0x7f491a00` là nơi CPU nhảy
tới: bảng vector đã relocate ở `0x7f491800` cộng `0x200`, entry dành cho synchronous exception ở
level hiện tại. Các lệnh `hvc` theo sau là U-Boot reset máy trên đường ra khỏi `panic()`: chúng gọi
PSCI, interface của firmware lo việc nguồn và reset, mà trên máy này QEMU tự xử lý.

Chạy bản build crash sớm với `-d int`. Log dài thêm hơn một triệu dòng mỗi giây, và mở đầu như sau:

```
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000010
...with FAR 0x5000000000
...with SPSR 0x2c5
...with ELR 0x311b8
...to EL1 PC 0x2a00 PSTATE 0x3c5
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
...with ESR 0x25/0x96000021
...with FAR 0x443
...with SPSR 0x200003c5
...with ELR 0x37594
...to EL1 PC 0x2a00 PSTATE 0x3c5
Taking exception 4 [Data Abort] on CPU 0
...from EL1 to EL1
```

Exception đầu tiên là của chúng ta. `ELR 0x311b8` là dòng mới thêm trong `board_init_f()`, và mã
trạng thái lỗi là `0x10`, một external abort (`ESR_ELx_FSC_EXTABT`), không phải translation fault:
trước relocation MMU còn tắt (`SCTLR_EL1` ở bài 3.2), nên không có gì dịch địa chỉ cả, lần đọc đi
thẳng ra bus, và ở đó không có gì trả lời. CPU nhảy tới bảng vector trong flash, `0x2800 + 0x200`.

Exception thứ hai, và mọi exception sau đó, là handler tự hỏng. Mã `0x21` là alignment fault, ở địa
chỉ `0x443`, từ `ELR 0x37594`. GDB với `build-dbg/u-boot` cho thấy đó là chỗ nào và vì sao:

```
+break do_sync
Breakpoint 1 at 0x375c: file ../arch/arm/lib/interrupts_64.c, line 200.
+continue

Breakpoint 1, do_sync (pt_regs=0x401fdc90) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
+p/x pt_regs->esr
$1 = 0x96000010
+info line *pt_regs->elr
Line 1082 of "../common/board_f.c" starts at address 0x311b8 <board_init_f+56> and ends at 0x311bc <board_init_f+60>.
+p efi_gd
$2 = (gd_t *) 0x403 <fdt_next_region+1027>
+p/x $x18
$3 = 0x401fddf0
+next
201		printf("\"Synchronous Abort\" handler, esr 0x%08lx", pt_regs->esr);
+p/x $x18
$4 = 0x403
+continue

Breakpoint 1, do_sync (pt_regs=0x401fd650) at ../arch/arm/lib/interrupts_64.c:200
200		efi_restore_gd();
+p/x pt_regs->esr
$5 = 0x96000021
+info line *pt_regs->elr
Line 110 of "../common/console.c" starts at address 0x37594 <puts+20> and ends at 0x3759c <puts+28>.
+x/i pt_regs->elr
   0x37594 <puts+20>:	ldr	x1, [x18, #64]
```

Việc đầu tiên `do_sync()` làm là gọi
[`efi_restore_gd()`](uboot:lib/efi_loader/efi_boottime.c#L159-L167). Phần hỗ trợ UEFI của U-Boot
giữ một bản sao con trỏ `gd` trong biến static `efi_gd`, vì một chương trình UEFI do U-Boot
chạy có thể dùng `x18` cho việc riêng của nó; nếu `efi_gd` khác NULL, hàm này đặt nó trở lại vào
`x18`. Ở đây nó chứa `0x403`, nên `gd` thành `0x403`. Lệnh `printf()` ở dòng kế tiếp đi tới `puts()`,
hàm này đọc `gd->flags` ở `x18 + 64` (offset đã gặp ở bài 3.2), tức là từ `0x443`. Đó là một lần
load 8 byte từ một địa chỉ không chia hết cho 8. Khi MMU tắt, CPU coi mọi truy cập dữ liệu là truy
cập device memory, và truy cập không căn chỉnh (unaligned) vào device memory luôn bị lỗi. Lỗi đó lại
đi vào `do_sync()`, hàm lại đặt `x18` thành `0x403`, cứ thế mãi, mỗi lần lại lún sâu thêm xuống
stack: `pt_regs` thứ hai nằm dưới cái đầu tiên `0x640` byte.

Lúc này `efi_gd` lẽ ra phải là NULL.
[`efi_save_gd()`](uboot:lib/efi_loader/efi_boottime.c#L136-L150) chỉ gán nó sau relocation, và
comment của hàm cũng nói vậy. Nhưng trước relocation, BSS, nơi chứa các biến static được khởi tạo
bằng 0 như `efi_gd`, còn chưa được xóa (`_main` xóa nó ngay trước `board_init_r()`, chính vòng lặp
bài 3.2 đã đọc). Trên bản build này, địa chỉ của BSS còn trùng với `.rela.dyn`, bảng các chỗ cần sửa
mà relocation áp lên image (bài 2.3 và 3.6): trong `build-dbg/System.map`, `__bss_start` và
`__rel_dyn_start` đều là `0x140680`, còn `efi_gd` ở `0x14b4e8`. Tám byte ở địa chỉ đó trong
`u-boot.bin` thuộc về một mục trong bảng, và giá trị của chúng là `0x403`, tức 1027, mã loại của các
mục `R_AARCH64_RELATIVE`, đúng con số mà `start.S` đem ra so sánh
([start.S](uboot:arch/arm/cpu/armv8/start.S#L95)). Trên bản build này, exception handler của U-Boot
không thể báo cáo một lỗi xảy ra trước relocation.

Monitor của QEMU cho thêm một góc nhìn thứ ba, không cần GDB. Với `-nographic`, Ctrl-A C chuyển
terminal qua lại giữa serial console và monitor. `info registers` trong lúc vòng lặp đang chạy cho
thấy `PC` ở `0x2a00`, `X18` bằng `0x403`, và `SP` ở `0x40000000`: các exception lồng nhau đã đẩy
stack xuống gần 2 MiB so với lúc đầu, tới tận đáy RAM. `info mtree -f` liệt kê thứ gì nằm ở địa chỉ
nào, và trả lời luôn câu hỏi đằng sau exception đầu tiên:

```
  0000000000000000-0000000003ffffff (prio 0, romd): virt.flash0
  0000000004000000-0000000007ffffff (prio 0, romd): virt.flash1
...
  0000000009000000-0000000009000fff (prio 0, i/o): pl011
...
  0000000040000000-000000007fffffff (prio 0, ram): mach-virt.ram
  0000004010000000-000000401fffffff (prio 0, i/o): pcie-mmcfg-mmio
  0000008000000000-000000ffffffffff (prio 0, i/o): gpex_mmio_window @0000008000000000
```

Ở `0x5000000000` không có gì cả.

`-d` còn nhận những mục khác; `qemu-system-aarch64 -d help` liệt kê hết. `in_asm` ghi log mỗi khối
code của guest vào lần đầu QEMU dịch nó, `exec` và `cpu` theo dõi từng khối khi nó chạy (thêm
`nochain` để có trace đầy đủ, và `-dfilter` để giới hạn trong một khoảng địa chỉ, vì log rất nhanh
phình to). `guest_errors` báo những việc guest làm mà phần cứng sẽ không chấp nhận, như truy cập một
thanh ghi không tồn tại, còn `unimp` báo những tính năng QEMU chưa hiện thực.

Xóa hai dòng đã thêm trong `board_f.c` trước khi đi tiếp (`git checkout common/board_f.c`). Dù vậy
cũng nên nhớ dòng `printf()` trong `board_init_f()`: trên một board mà đường serial im lặng hoàn
toàn, debug UART thường là thứ đầu tiên cần làm cho chạy được.

Muốn biết thêm về GDB với U-Boot, kể cả debug qua JTAG (cổng debug phần cứng của
chip, tên lấy từ Joint Test Action Group) trên phần cứng thật bằng OpenOCD (Open On-Chip Debugger), xem
[`doc/develop/gdb.rst`](uboot:doc/develop/gdb.rst). Bài 1.6 có hai bài tập dùng bài này và các bài
trước; sau đó Phần 2 bắt đầu với build system, mở đầu bằng Kconfig và những option đã dùng ở đây.
